"""Draw screenshots and a motion study from the actual exported Geometry Dash objects.

python render.py [--atlas PATH/TO/GeometryDash/Resources] [--video]
The optional atlas path supplies the game's UHD textures for interactive objects.
All authored artwork is drawn from its native geometric primitives.
"""
import argparse
import base64
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import plistlib
import re
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
CLASSES = {1:"square_01", 8:"spike_01", 10:"portal_01_front", 11:"portal_02_front",
           12:"portal_03_front",13:"portal_04_front",35:"bump_01",36:"ring_01",
           47:"portal_07_front", 67:"bump_02", 84:"ring_02", 111:"portal_08_front",
           140:"bump_03", 141:"ring_03", 200:"boost_01_01",201:"boost_02_01",
           202:"boost_03_01",203:"boost_04_01",660:"portal_13_front",745:"portal_15_front",
           1022:"ring_04",1331:"portal_16_front",1332:"bump_04",1333:"ring_05",
           1334:"boost_05_01",1594:"ring_06"}
PRIMITIVES = {211,917,3621,693,914}
TRIGGERS = {899,901,1006,1007,1049,1346,1913,1916,2067,3600}
SPEED_IDS = {200:251.16,201:311.58,202:387.42,203:468,1334:576}
WHITE = (255,255,255)


def unpack_pairs(data, sep=','):
    tokens = data.split(sep)
    return dict(zip(tokens[::2],tokens[1::2]))


def unpack(data):
    return gzip.decompress(base64.urlsafe_b64decode(data+'===')).decode()


def read_export(path):
    root = ET.fromstring(unpack(path.read_text().strip())).find('dict')
    fields = {k.text:v.text for k,v in zip(root[::2],root[1::2])}
    header,*rows = unpack(fields['k4']).rstrip(';').split(';')
    h = unpack_pairs(header)
    objects = [{int(k):v for k,v in unpack_pairs(row).items()} for row in rows if row]
    palette = {}
    for row in h['kS38'].strip('|').split('|'):
        channel = unpack_pairs(row,'_')
        palette[int(channel['6'])] = tuple(int(channel[str(i)]) for i in (1,2,3))
    return h,palette,objects


def rgb(o):
    return tuple(int(float(o.get(k,0))) for k in (7,8,9))


def blend(a,b,f):
    return tuple(round(x+(y-x)*f) for x,y in zip(a,b))


def easing(kind,t,rate=2):
    t = min(1,max(0,t))
    if kind == 1:
        return .5*(2*t)**rate if t<.5 else 1-.5*(2-2*t)**rate
    if kind == 2:
        return t**rate
    if kind == 3:
        return t**(1/rate)
    if kind == 13:
        return (1-math.cos(t*math.pi))*.5
    if kind == 14:
        return 1-math.cos(t*math.pi*.5)
    if kind == 15:
        return math.sin(t*math.pi*.5)
    return t


def progress(t,start,o):
    duration = float(o.get(10,0))
    return easing(int(o.get(30,0)), (t-start)/duration if duration else 1,float(o.get(85,2)))


def groups(o):
    return tuple(int(i) for i in o.get(57,'').split('.') if i)


@lru_cache(maxsize=128)
def font(px):
    try:
        return ImageFont.truetype('DejaVuSansCondensed-Bold.ttf', max(5,px))
    except OSError:
        return ImageFont.load_default(size=max(5,px))


def bitmap_font_mask(text):
    face = font(96)
    box = face.getbbox(text)
    image = Image.new("L",(max(1,box[2]-box[0]),max(1,box[3]-box[1])))
    ImageDraw.Draw(image).text((-box[0],-box[1]),text,font=face,fill=255)
    return image


def fallback_sprite(oid):
    """Portable gameplay glyphs when the player-supplied atlases are absent."""
    size = (30,30)
    if oid in (12,13,47,111,660,745,1331,10,11):
        size = (44,85)
    elif oid in (35,67,140,1332):
        size = (25,5)
    im = Image.new('RGBA',(size[0]*4,size[1]*4))
    d = ImageDraw.Draw(im)
    w,h = im.size
    if oid in (8,39,103,144):
        d.polygon([(0,h-1),(w/2,0),(w-1,h-1)], fill='#332b40',outline='white',width=5)
    elif oid in (35,67,140,1332):
        d.ellipse([0,0,w-1,2*h],fill='#ffcf83',outline='#fffae5',width=3)
    elif oid in [36,84,141,1022,1333,1594]:
        tint = {36:'#ffdc64',84:'#80cfff',141:'#ff99cd',1022:'#79fa92',1333:'#ff7862',1594:'#464257'}[oid]
        d.ellipse([8,8,w-9,h-9],fill=tint,outline='white',width=5)
    elif size == (44,85):
        tint = {10:'#75caff',11:'#f3d575',12:'#67ed73',13:'#f9a8dc',47:'#ef7b61',
                111:'#ed8547',660:'#63d9e6',745:'#f1e9da',1331:'#bf7ae8'}[oid]
        d.ellipse([w*.18,4,w*.84,h-5],outline=tint,width=11)
    elif oid in SPEED_IDS:
        for u in (0.2,.55):
            d.line([(w*u,h*.2),(w*(u+.23),h*.5),(w*u,h*.8)],fill='#d9f08a',width=7)
    else:
        d.rectangle([1,1,w-2,h-2],fill='#393041',outline='white',width=4)
    return im


class Atlas:
    def __init__(self,path):
        self.frames = {}
        self.sheets = {}
        self.unknown = set()
        if path:
            for p in sorted(path.glob('GJ_GameSheet*-uhd.plist')):
                png = p.with_suffix('.png')
                if png.exists():
                    entries = plistlib.loads(p.read_bytes())['frames']
                    self.frames.update({k:(png,v) for k,v in entries.items()})

    @lru_cache(maxsize=128)
    def crop(self,name):
        if name not in self.frames:
            return None
        path,info = self.frames[name]
        if path not in self.sheets:
            self.sheets[path] = Image.open(path).convert('RGBA')
        nums = lambda key: list(map(int,re.findall(r'-?\d+', info[key])))
        x,y,w,h = nums('textureRect')
        rotated = info.get('textureRotated',False)
        crop = self.sheets[path].crop((x,y,x+(h if rotated else w),y+(w if rotated else h)))
        if rotated:
            crop = crop.transpose(Image.Transpose.ROTATE_90)
        W,H = nums('spriteSourceSize')
        dx,dy = nums('spriteOffset')
        canvas = Image.new('RGBA',(W,H))
        canvas.paste(crop,(round((W-w)/2+dx),round((H-h)/2-dy)))
        return canvas

    @lru_cache(maxsize=256)
    def sprite(self,oid):
        name = CLASSES.get(oid)
        if name:
            front = self.crop(name+'_001.png')
            if front:
                if '_front' in name:
                    back = self.crop(name.replace('_front','_back')+'_001.png')
                    if back and back.size == front.size:
                        front = Image.alpha_composite(back,front)
                return front
        self.unknown.add(oid)
        return fallback_sprite(oid)


@dataclass
class Object:
    oid:int
    x:float
    y:float
    angle:float
    sx:float
    sy:float
    channel:int
    order:tuple
    groups:tuple
    caption:str
    detail:bool


class ExportScene:
    def __init__(self,path,atlas=None,ldm=False):
        h,self.palette,rows = read_export(path)
        self.atlas = Atlas(atlas)
        self.rows = rows
        self.header = h
        self.end_x = max(float(o[2]) for o in rows if int(o[1]) == 3600)
        # Base editor coordinates. Authored speed portal centres determine the score clock.
        INITIAL = (311.58,251.16,387.42,468,576)
        self.speedmap = [(0,0,INITIAL[int(h.get('kA4',0))])]
        for o in sorted((o for o in rows if int(o[1]) in SPEED_IDS),key=lambda o:float(o[2])):
            x = float(o[2])
            self.speedmap.append((x,self.time(x),SPEED_IDS[int(o[1])]))
        self.duration = self.time(self.end_x)
        self.gcenters = defaultdict(list)
        self.events = []
        self.objects = []
        self.unknown = set()
        for index,o in enumerate(rows):
            oid,x,y = int(o[1]),float(o[2]),float(o[3])
            gg = groups(o)
            if oid in TRIGGERS:
                self.events.append((self.time(x),index,oid,o))
                continue
            for g in gg:
                self.gcenters[g].append((x,y))
            if o.get(135) == '1' or (ldm and o.get(103) == '1'):
                continue
            if oid not in PRIMITIVES and oid not in CLASSES:
                self.unknown.add(oid)
                continue
            caption = base64.urlsafe_b64decode(o.get(31,'')+'===').decode(errors='replace') if oid == 914 else ''
            sx = float(o.get(128,o.get(32,1)))*(-1 if o.get(4) == '1' else 1)
            sy = float(o.get(129,o.get(32,1)))*(-1 if o.get(5) == '1' else 1)
            # Most generated artwork names both channels. Apply the annotation to the rendered primitive.
            chan = int(o.get(21,o.get(22,1004)))
            self.objects.append(Object(oid,x,y,float(o.get(6,0)),sx,sy,chan,
                                       (int(o.get(24,3)),int(o.get(25,0)),index),gg,
                                       caption,o.get(103)=='1'))
        self.centers = {g:tuple(np.mean(v,axis=0)) for g,v in self.gcenters.items()}
        self.objects.sort(key=lambda o:o.order)
        self.events.sort()
        self.group_indices = defaultdict(list)
        for i,o in enumerate(self.objects):
            self.group_indices[o.groups].append(i)
        self.group_indices = {g:np.array(v,dtype=int) for g,v in self.group_indices.items()}
        self.positions = np.array([(o.x,o.y) for o in self.objects], dtype=float)
        self.bounds = np.array([max(abs(o.sx),abs(o.sy))*(55 if o.oid not in PRIMITIVES else 22)
                                if o.oid!=914 else max(25,len(o.caption)*abs(o.sx)*15) for o in self.objects])

    def time(self,x):
        bx,t,s = self.speedmap[bisect_right([r[0] for r in self.speedmap],x)-1] if x >= 0 else self.speedmap[0]
        return t+(x-bx)/s

    def x(self,t):
        bx,ts,s = self.speedmap[bisect_right([r[1] for r in self.speedmap],t)-1] if t>=0 else self.speedmap[0]
        return bx+(t-ts)*s

    def state(self,t):
        colors = self.palette.copy()
        alpha,ops,offset = defaultdict(lambda:1.),defaultdict(list),defaultdict(lambda:[0.,0.])
        zoom,pan = 1.,(0.,0.)
        for start,idx,oid,o in self.events:
            if start>t: break
            q = progress(t,start,o)
            g = int(o.get(51,0))
            if oid == 899:
                c = int(o[23])
                colors[c] = blend(colors.get(c,WHITE),rgb(o),q)
            elif oid == 1006:
                a,h,d = (float(o.get(k,0)) for k in (45,46,47))
                e = t-start
                if e < a+h+d and not int(o.get(52,0)):
                    w = e/a if a and e<a else min(1,(a+h+d-e)/max(d,1e-10))
                    colors[g] = blend(colors.get(g,WHITE),rgb(o),w)
            elif oid == 1007:
                alpha[g] += (float(o.get(35,1))-alpha[g])*q
            elif oid == 1049:
                alpha[g] = 1. if o.get(56) == '1' else 0.
            elif oid == 901:
                dx,dy = float(o.get(28,0))*q,float(o.get(29,0))*q
                if o.get(58)=='1' or o.get(141)=='1':
                    dx += (self.x(min(t,start+float(o.get(10,0))))-self.x(start))*float(o.get(143,1))
                v = offset[g]
                v[0] += dx
                v[1] += dy
            elif oid in (1346,2067):
                pivot = self.centers.get(int(o.get(71,0)), self.centers.get(g,(0.,0.)))
                if oid == 1346:
                    angle = (float(o.get(68,0))+360*float(o.get(69,0)))*q
                    if angle:
                        ops[g].append(('r',angle,0,pivot,int(o.get(70,0))))
                else:
                    sx,sy = float(o.get(150,1)),float(o.get(151,1))
                    sx = 1/sx if o.get(153)=='1' and sx else sx
                    sy = 1/sy if o.get(154)=='1' and sy else sy
                    if sx!=1 or sy!=1:
                        ops[g].append(('s',1+(sx-1)*q,1+(sy-1)*q,pivot,int(o.get(133,0))))
            elif oid == 1913:
                zoom += (float(o.get(371,1))-zoom)*q
            elif oid == 1916:
                target = (float(o.get(28,0)),float(o.get(29,0)))
                pan = tuple(a+(b-a)*q for a,b in zip(pan,target))
        return colors,alpha,ops,offset,zoom,pan

    def transform(self,t):
        colors,alpha,ops,offset,zoom,pan = self.state(t)
        positions = self.positions.copy()
        group_states = {}
        for gg,indices in self.group_indices.items():
            angle = 0.
            sx = sy = 1.
            opacity = math.prod(alpha[g] for g in gg)
            shifts = [0.,0.]
            for g in gg:
                for kind,a,b,pivot,locked in ops[g]:
                    points = positions[indices]-pivot
                    if kind == 'r':
                        c,s = math.cos(math.radians(a)),math.sin(math.radians(a))
                        points = points@np.array(((c,-s),(s,c)))
                        if not locked: angle += a
                    else:
                        points *= (a,b)
                        if not locked:
                            sx*=a; sy*=b
                    positions[indices] = points+pivot
                shifts[0]+=offset[g][0]
                shifts[1]+=offset[g][1]
            if shifts != [0.,0.]:
                positions[indices] += shifts
            group_states[gg] = angle,sx,sy,opacity
        return colors,positions,group_states,zoom,pan

    @staticmethod
    @lru_cache(maxsize=128)
    def lettering(text):
        return bitmap_font_mask(text)

    def frame(self,t,size=(1600,900), left=None, center_y=133., view_width=610.):
        W,H = size
        colors,positions,group_states,zoom,pan = self.transform(t)
        span = view_width/max(.2,zoom)
        scale = W/span
        left = self.x(t)-span*.24+pan[0] if left is None else left
        top = center_y+H/scale/2+pan[1]
        x,y = positions.T
        radius = self.bounds*1.6
        visible = np.flatnonzero((x+radius>=left)&(x-radius<=left+span)&(y+radius>=top-H/scale)&(y-radius<=top))
        im = Image.new('RGB',(W,H),colors.get(1000,(18,20,24)))
        draw = ImageDraw.Draw(im,'RGBA')
        for i in visible:
            o = self.objects[i]
            rotation,gx,gy,opacity = group_states[o.groups]
            if opacity <= .001:
                continue
            px,py = (x[i]-left)*scale,(top-y[i])*scale
            angle = o.angle+rotation
            sx,sy = o.sx*gx*scale,o.sy*gy*scale
            tint = colors.get(o.channel,WHITE)
            fill = (*tint,round(min(1,opacity)*255))
            if o.oid in (211,917,693,3621):
                extent = 3.75 if o.oid == 917 else 15
                a,b = extent*sx,extent*sy
                if abs(a) < .012 or abs(b) < .012:
                    continue
                if o.oid == 3621:
                    if abs(angle)%180 < .02 or abs(abs(a)-abs(b)) < .3:
                        draw.ellipse((px-abs(a),py-abs(b),px+abs(a),py+abs(b)),fill=fill)
                        continue
                    n = min(128,max(12,math.ceil(math.sqrt(max(abs(a),abs(b)))*5)))
                    points = [(a*u,b*v) for u,v in unit_circle(n)]
                else:
                    points = [(-a,-b),(a,-b),(a,b)]
                    if o.oid != 693: points.append((-a,b))
                ca,sa = math.cos(math.radians(angle)),math.sin(math.radians(angle))
                draw.polygon([(px+u*ca+v*sa,py+u*sa-v*ca) for u,v in points],fill=fill)
            else:
                if o.oid == 914:
                    mask = self.lettering(o.caption)
                    source = Image.new('RGBA',mask.size,fill)
                    source.putalpha(mask.point(lambda a:round(a*opacity)))
                    dx,dy = abs(sx)*.275,abs(sy)*.275
                else:
                    source = self.atlas.sprite(o.oid)
                    dx,dy = abs(sx)/4,abs(sy)/4
                    if o.channel not in (0,1004) or opacity < 1:
                        source = Image.fromarray((np.array(source)*np.array((*tint,opacity*255))/255).astype('uint8'))
                source = source.resize((max(1,round(source.width*dx)),max(1,round(source.height*dy))),Image.Resampling.LANCZOS)
                if sx < 0: source = ImageOps.mirror(source)
                if sy < 0: source = ImageOps.flip(source)
                if angle % 360:
                    source = source.rotate(-angle,Image.Resampling.BICUBIC,expand=True)
                im.paste(source,(round(px-source.width/2),round(py-source.height/2)),source)
        return im


@lru_cache(maxsize=128)
def unit_circle(n):
    return [(math.cos(i*math.tau/n),math.sin(i*math.tau/n)) for i in range(n)]


def render_all(args):
    from engine import Score
    score = Score()
    scene = ExportScene(args.level,args.atlas,args.ldm)
    dest = args.output
    dest.mkdir(parents=True,exist_ok=True)
    sheet = Image.new('RGB',(1224,6*378+90),(31,28,38))
    sheet_draw=ImageDraw.Draw(sheet)
    sheet_draw.text((16,18),"SILK AND CINDER",fill='#f8e8cd',font=font(32))
    sheet_draw.text((16,57),"SIX SCENES   /   RENDERS FROM THE LEVEL EXPORT",fill='#c4b7c4',font=font(14))
    for i,(a,b) in enumerate(zip(score.bounds,score.bounds[1:])):
        for j,f in enumerate((.25,.71)):
            t = a+(b-a)*f
            frame=scene.frame(t,(1920,1080))
            path=dest/f'{i+1:02d}-{j+1}.png'
            frame.save(path,optimize=True)
            thumb=frame.resize((592,333),Image.Resampling.LANCZOS)
            ox,oy=16+600*j,92+378*i
            sheet.paste(thumb,(ox,oy))
            sheet_draw.text((ox,oy+338),f'{score.names[i]}   /   {t:.2f} s',fill='#f8e8cd',font=font(16))
    sheet.save(dest/'All scenes.jpg',quality=92)
    if args.video:
        fps,size=args.fps,(896,504)
        output=dest/'Silk and Cinder - animated study.mp4'
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{size[0]}x{size[1]}','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264',
             '-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
        if args.audio:
            cmd[cmd.index('-an'):cmd.index('-an')+1] = ['-ss',scene.header.get('kA13','0'),'-i',str(args.audio),'-shortest','-c:a','aac']
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
            for n in range(math.ceil(scene.duration*fps)):
                frame=scene.frame(n/fps,size)
                encoder.stdin.write(frame.tobytes())
            encoder.stdin.close()
            if encoder.wait(): raise RuntimeError('ffmpeg failed')
    print('Elapsed level time:',scene.duration)
    print('Unrecognized visible/trigger IDs:',sorted(scene.unknown))
    print('Fallback glyph IDs:',sorted(scene.atlas.unknown))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--level',type=Path,default=HERE/'release'/'Silk and Cinder.gdlvl')
    parser.add_argument('--output',type=Path,default=HERE/'previews')
    parser.add_argument('--atlas',type=Path,help='Optional game resource directory containing UHD sheets.')
    parser.add_argument('--ldm',action='store_true')
    parser.add_argument('--video',action='store_true')
    parser.add_argument('--fps',type=int,default=15)
    parser.add_argument('--audio',type=Path,help='Optional locally supplied full song for personal video export.')
    render_all(parser.parse_args())
