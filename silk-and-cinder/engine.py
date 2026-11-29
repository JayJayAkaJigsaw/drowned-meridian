"""Native object drawing, palette and musical coordinates for Silk and Cinder."""
from bisect import bisect_right
import json
import math
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
import generate as legacy

NAMES = ("Mulberry House", "Kite Orchard", "Spinning Room", "Lantern Walk", "Cinder Flight", "First Light")
SPEEDS = (311.58, 387.42, 311.58, 311.58, 387.42, 311.58)
# Channel roles stay fixed while the material and source of light change.
ROLES = ("zenith", "haze", "far ridge", "near ridge", "reflected light", "ink",
         "dark weave", "cloth", "lavender", "rose", "peach", "mint", "cream",
         "pale blue", "charcoal", "coral edge", "gilt", "light")
PALETTES = [s.split() for s in (
    "717897 a2a5b6 879ba7 597e82 97b5aa 25363c 345254 6f8982 b6a5c2 ce9ca9 eabfa9 b9d9c2 f7e7ca c4dce0 293038 f39b85 dcb782 fff2d8",
    "788eaf c5c2ce 90aabd 60869d 9abec0 283d50 405f70 7796a4 b1a5ce d6a4b6 f2c3ad aed6c5 f7ebcd b9dfec 263442 f89985 e2bd8b fff3d6",
    "8d7280 b9a0a1 968997 766578 b29ba1 392f40 574458 96797d bba7c6 d8a8b3 f1bda3 aed0bd f7e9cd bed2df 322c39 f29a78 dfaf79 ffedc9",
    "575875 8d7d9a 74738f 565b75 91869d 30283d 494059 817389 b0a0c5 d6a9bc eebeaa afd0c5 fae4c3 a7c8da 2b2838 ffad85 ecc18d fff1cb",
    "503d56 986f7c 785e78 58465c a17887 302235 493247 8a626e b29abc d797ab edb19a a4c6bb fbe2bc bbc9da 2b2430 ffad80 dfad70 fff0c6",
    "8298a6 c7c3c4 9aaeb2 728c92 b0bbb3 303f49 435f64 8ba29b bfb3cc dbaeb9 f1c4ad b9dac6 fcf0d6 c3dfe9 303740 f19880 ddc08a fff6df",
)]
class Score:
    def __init__(self):
        data = json.loads((BASE/'music'/'score.json').read_text())
        self.bounds, self.beat = data['bounds'], data['beat']
        self.end, self.song, self.offset = data['duration'], data['song'], data['offset']
        self.names = NAMES
        self.xbounds = [0.]
        for a,b,v in zip(self.bounds,self.bounds[1:],SPEEDS):
            self.xbounds.append(self.xbounds[-1]+(b-a)*v)

    def x(self,t):
        i = min(5,max(0,bisect_right(self.bounds,t)-1))
        return self.xbounds[i]+(t-self.bounds[i])*SPEEDS[i]

    def t(self,x):
        i = min(5,max(0,bisect_right(self.xbounds,x)-1))
        return self.bounds[i]+(x-self.xbounds[i])/SPEEDS[i]


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def triangles(points):
    """Ear-clip a simple outline in either winding. Drop collinear vertices."""
    pts = []
    for p in points:
        if not pts or math.dist(pts[-1],p)>.001:
            pts.append(p)
    if len(pts)>1 and math.dist(pts[0],pts[-1])<.001:
        pts.pop()
    i=0
    while len(pts)>2 and i<len(pts):
        if abs(cross(pts[i-1],pts[i],pts[(i+1)%len(pts)])) < 1e-5:
            pts.pop(i)
            i=0
        else:
            i+=1
    if len(pts)<3:
        return
    if sum(cross((0,0),a,b) for a,b in zip(pts,pts[1:]+pts[:1]))<0:
        pts.reverse()
    while len(pts)>3:
        for i,b in enumerate(pts):
            a,c=pts[i-1],pts[(i+1)%len(pts)]
            if cross(a,b,c)<=1e-6:
                continue
            if any(min(cross(a,b,p),cross(b,c,p),cross(c,a,p))>=-1e-7
                   for j,p in enumerate(pts) if j not in ((i-1)%len(pts),i,(i+1)%len(pts))):
                continue
            yield a,b,c
            pts.pop(i)
            break
        else:
            # A self-touching contour can contain almost coincident tips.
            i=min(range(len(pts)),key=lambda j:abs(cross(pts[j-1],pts[j],pts[(j+1)%len(pts)])))
            pts.pop(i)
    yield tuple(pts)


class Level(legacy.Level):
    def __init__(self):
        self.objects=[]
        self.cues=[]
        self.channels={1000:PALETTES[0][0],1001:PALETTES[0][5],1002:PALETTES[0][5],
                       1004:'ffffff',1009:PALETTES[0][5],1003:PALETTES[0][5]}
        self.channels[28] = "96a9a4"
        self.channels.update(dict(enumerate(PALETTES[0],10)))

    def add(self,oid,x,y,props=None):
        p=dict(props or {})
        if isinstance(p.get(57),(tuple,list)):
            p[57]='.'.join(map(str,p[57]))
        super().add(oid,x,y,p)
        return self.objects[-1]

    def ellipse(self,x,y,w,h,c,z=1,order=0,angle=0,group=None):
        self.shape(3621,x,y,w,h,c,z,order,angle,group)

    def label(self,x,y,value,size,color,layer=3,order=20,group=None):
        p={31:legacy.b64(value.encode()),32:size,21:color,22:color,24:layer,
           25:order,64:1,67:1,96:1,121:1}
        if group: p[57]=group
        return self.add(914,x,y,p)

    def poly(self,points,c,z=1,order=0,group=None):
        for tri in triangles(list(points)):
            j=max(range(3), key=lambda i:math.dist(tri[i-1],tri[i]))
            a,b,v=tri[j-1],tri[j],tri[(j+1)%3]
            length=math.dist(a,b)
            if length<.005: continue
            vx,vy=(b[0]-a[0])/length,(b[1]-a[1])/length
            k=(v[0]-a[0])*vx+(v[1]-a[1])*vy
            q=(a[0]+k*vx,a[1]+k*vy)
            height=math.dist(q,v)
            for end in (a,b):
                width=math.dist(q,end)
                if min(width,height)<.025: continue
                ex=(q[0]-end[0])/width
                ey=(q[1]-end[1])/width
                self.shape(693,(end[0]+v[0])/2,(end[1]+v[1])/2,width,height,c,z,order,
                           -math.degrees(math.atan2(ey,ex)),group)
                if -ey*(v[0]-q[0])+ex*(v[1]-q[1])<0:
                    self.objects[-1][5]=1
