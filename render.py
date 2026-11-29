#!/usr/bin/env python3
"""Render the exported .gdlvl as a scene study and full-course contact sheet."""
import argparse
import base64
import math
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from generate import BLOCK, COLOR, DISC, END, MOVE, NAME, PANEL, PIXEL, PULSE, SPEED, SPIKE, TEXT, pairs, read_level

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
VISIBLE = {BLOCK, DISC, PANEL, PIXEL, SPIKE, TEXT}


def font(px):
    try:
        return ImageFont.truetype(FONT_PATH, max(7, int(px)))
    except OSError:
        return ImageFont.load_default()


def mix(a, b, weight):
    return tuple(round(p+(q-p)*weight) for p,q in zip(a,b))


class Render:
    def __init__(self, filename):
        _, header, raw_objects, _ = read_level(filename)
        self.palette = {}
        for entry in header["kS38"].split("|"):
            c = pairs(entry, "_")
            self.palette[int(c["6"])] = tuple(int(c[str(i)]) for i in (1,2,3))
        self.effects = defaultdict(list)
        self.objects = []
        for raw in raw_objects:
            o = {int(k): v for k,v in raw.items()}
            oid,x,y = int(o[1]),float(o[2]),float(o[3])
            if oid in VISIBLE:
                self.objects.append((int(o.get(24,5)),int(o.get(25,0)),oid,x,y,o))
            if oid in (COLOR,PULSE,MOVE):
                self.effects[oid].append((x,o))
        self.objects.sort(key=lambda item:item[:2])
        for effects in self.effects.values():
            effects.sort(key=lambda pair:pair[0])

    def state(self, viewpoint):
        color = self.palette.copy()
        offsets = defaultdict(lambda: [0.,0.])
        for oid in (COLOR,PULSE,MOVE):
            for x, o in self.effects[oid]:
                elapsed = (viewpoint-x)/SPEED
                if elapsed < 0:
                    break
                if oid == MOVE:
                    progress = min(1, elapsed/float(o[10]))
                    ease = .5-.5*math.cos(math.pi*progress)
                    shift = offsets[o[51]]
                    shift[0] += float(o[28])*ease
                    shift[1] += float(o[29])*ease
                else:
                    target = int(o[23] if oid == COLOR else o[51])
                    rgb = tuple(int(o[k]) for k in (7,8,9))
                    if oid == COLOR:
                        opacity = min(1,elapsed/float(o[10]))
                    else:
                        attack, hold, decay = (float(o[k]) for k in (45,46,47))
                        opacity = elapsed/attack if elapsed < attack else max(0,min(1,(attack+hold+decay-elapsed)/decay))
                    color[target] = mix(color[target],rgb,opacity)
        return color, offsets

    def frame(self, left, span, w=1120, h=400, view=None, top=290, bottom=-62):
        view = left+span*.25 if view is None else view
        colors, moves = self.state(view)
        im = Image.new("RGB",(w,h))
        d = ImageDraw.Draw(im)
        sx, sy = w/span, h/(top-bottom)
        def point(x,y):
            return ((x-left)*sx,(top-y)*sy)
        for py in range(h):
            wy = top-py/sy
            sea = colors[1000]
            c = mix(sea, (0,4,11), min(.43,py/h*.43))
            if wy < 0:
                c = mix(colors[1001], (0,4,11), .28+min(.5,-wy/130))
            d.line((0,py,w,py),fill=c)
        d.line((*point(left,0),*point(left+span,0)),colors[1002],max(1,int(sy)))
        for z, order, oid, x, y, o in self.objects:
            if not left-200 <= x <= left+span+200:
                continue
            dx,dy = moves[o.get(57)]
            x,y = x+dx,y+dy
            c = colors[int(o.get(21,1004))]
            detail = colors[int(o.get(22,1004))]
            if oid == TEXT:
                if span <= 1600:
                    label = base64.urlsafe_b64decode(o[31]+"===").decode()
                    d.text(point(x,y),label,font=font(27*float(o[32])*sy),fill=c,anchor="mm")
                continue
            size = 7.5 if oid == PIXEL else 30
            width = size*float(o.get(128,1))
            height = size*float(o.get(129,1))
            if oid == DISC:
                d.ellipse((point(x-width/2,y+height/2),point(x+width/2,y-height/2)), fill=c)
                continue
            if oid == SPIKE:
                shape = [(-15,-15),(15,-15),(0,15)]
                outline = c
                inside = mix(detail,(22,17,24),.75)
            else:
                shape = [(-width/2,-height/2),(width/2,-height/2),(width/2,height/2),(-width/2,height/2)]
                outline = c
                inside = c
            a = -math.radians(float(o.get(6,0)))
            co,si = math.cos(a),math.sin(a)
            poly = [point(x+u*co-v*si,y+u*si+v*co) for u,v in shape]
            d.polygon(poly,fill=inside)
            if oid == SPIKE:
                d.line(poly+[poly[0]],fill=outline,width=max(1,round(1.6*min(sx,sy))),joint="curve")
        return im

    def sheet(self, folder):
        samples = [(70,"01 / Sounding Station"),(1130,"01 / Intake catwalk"),
                   (3950,"02 / Violet Trench"),(5480,"02 / Pressure gate"),
                   (7560,"03 / Thermal Relay"),(9280,"03 / Heat exchanger"),
                   (11350,"04 / Dawn Array"),(14255,"04 / Signal restored")]
        w,h,gap = 900,337,18
        atlas = Image.new("RGB",(w*2+gap*3, h*4+gap*5+100),"#0c151c")
        d = ImageDraw.Draw(atlas)
        d.text((gap,21),NAME.upper(),font=font(34),fill="#dcf8ef")
        d.text((gap,66),"GEOMETRY DASH 2.2  /  SCENE PREVIEWS",font=font(14),fill="#91b4bf")
        for i,(x,caption) in enumerate(samples):
            a,b = gap+(i%2)*(w+gap),94+gap+(i//2)*(h+gap)
            atlas.paste(self.frame(x,990,w,h-33), (a,b))
            d.text((a+8,b+h-22),f"{caption}    {x/SPEED:04.1f}s",font=font(14),fill="#c1d5d8")
        atlas.save(folder/"Scene Previews.png")
        overview = Image.new("RGB",(1720,960),"#0c151c")
        d = ImageDraw.Draw(overview)
        d.text((24,20),NAME.upper()+"  /  COURSE OVERVIEW",font=font(28),fill="#dcf8ef")
        for i in range(8):
            x = i*END/8
            y = 68+i*109
            overview.paste(self.frame(x,END/8,1640,93,view=x+END/16),(60,y))
            d.text((12,y+34),f"{i*6:02d}s",font=font(14),fill="#91b4bf")
        overview.save(folder/"Course Overview.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", nargs="?", type=Path, default=Path(__file__).with_name(NAME+".gdlvl"))
    parser.add_argument("--output",type=Path,default=Path(__file__).parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    Render(args.level).sheet(args.output)
