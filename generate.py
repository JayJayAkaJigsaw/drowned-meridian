#!/usr/bin/env python3
"""Build and read the Geometry Dash 2.2 level Drowned Meridian."""
import argparse
import base64
import gzip
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

NAME = "Drowned Meridian"
SPEED = 311.58
BEAT = .375
SONG_OFFSET = 25.269
END = SPEED * 48
# Sea, abyss, current, metal, edge, lamp, reflection per station.
THEMES = [
    ("071823", "0b2331", "133447", "286178", "509dab", "9eeddf", "c9fff4"),
    ("101527", "171d35", "242a47", "444770", "776fa8", "bdadff", "e8dfff"),
    ("1c161c", "2c1e28", "422b30", "775040", "af7960", "ffc88d", "ffe4bc"),
    ("081d24", "102c32", "193f43", "306865", "68a991", "b5f5c9", "ecffe2"),
]
STATIONS = ("Sounding Station", "Violet Trench", "Thermal Relay", "Dawn Array")
# Two-beat cells, except 'deck' and 'crest', which occupy a full bar.
SCORE = (
    "- - s - s s d - s d deck d s - s",
    "- d s d s s deck d s crest d s d -",
    "- s d s deck d s d s crest s d d -",
    "- d s d deck s d s crest s d s - -",
)
CUE_OFFSET = 65  # distance from a jump accent to the first spike centre
BLOCK, SPIKE, PANEL, PIXEL, DISC, TEXT = 1, 8, 211, 917, 3621, 914
MOVE, COLOR, PULSE, ZOOM, END_TRIGGER = 901, 899, 1006, 1913, 3600


def b64(data):
    return base64.urlsafe_b64encode(data).decode("ascii")


def unzip(encoded):
    encoded = encoded.strip()
    return gzip.decompress(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))


def zip_string(data):
    return b64(gzip.compress(data, mtime=0))


def pairs(line, separator=","):
    parts = line.split(separator)
    if len(parts) % 2:
        raise ValueError("Uneven property record")
    return dict(zip(parts[::2], parts[1::2]))


def record(props, separator=","):
    return separator.join(str(v) for kv in props.items() for v in kv)


def pairs_from_xml(node):
    return {k.text: val.text for k, val in zip(node[::2], node[1::2])}


def read_level(path):
    root = ET.fromstring(unzip(Path(path).read_text()))
    fields = pairs_from_xml(root[0])
    raw = unzip(fields["k4"]).decode("ascii")
    header, *rows = raw.rstrip(";").split(";")
    return fields, pairs(header), [pairs(row) for row in rows], raw


def rgb(value):
    return tuple(bytes.fromhex(value))


def color_entry(channel, color, opacity=1):
    r, g, b = rgb(color)
    return record({1:r, 2:g, 3:b, 4:-1, 6:channel, 7:opacity, 8:1,
                   11:r, 12:g, 13:b, 15:opacity, 18:0}, "_")


class Level:
    def __init__(self):
        self.objects = []
        self.cues = []
        self.channels = {1000:THEMES[0][0], 1001:"07131b", 1002:"54878f",
                         1003:"07131b", 1004:"ffffff", 1009:"07131b",
                         1:"df8264", 2:"fff0d1", 3:"132c39", 4:"e2fffa"}
        for act, theme in enumerate(THEMES):
            self.channels.update({self.ink(act, i): c for i, c in enumerate(theme)})

    @staticmethod
    def ink(act, offset):
        return 20 + act * 10 + offset

    def add(self, oid, x, y, props=None):
        obj = {1:oid, 2:round(x, 3), 3:round(y, 3)}
        obj.update(props or {})
        self.objects.append(obj)

    def shape(self, oid, x, y, w, h, color, z, order, angle=0, group=None):
        size = 7.5 if oid == PIXEL else 30
        props = {21:color, 22:color, 24:z, 25:order, 64:1, 67:1, 96:1,
                 121:1, 128:round(w / size, 4), 129:round(h / size, 4)}
        if angle:
            props[6] = round(angle, 3)
        if group:
            props[57] = group
        self.add(oid, x, y, props)

    def rect(self, x, y, w, h, c, z=3, order=0, angle=0, group=None):
        oid = PANEL if max(w, h) > 45 else PIXEL
        self.shape(oid, x, y, w, h, c, z, order, angle, group)

    def disc(self, x, y, d, c, z=3, order=0, group=None):
        self.shape(DISC, x, y, d, d, c, z, order, group=group)

    def line(self, x1, y1, x2, y2, width, c, z=3, order=0, group=None):
        dx, dy = x2 - x1, y2 - y1
        self.rect((x1+x2)/2, (y1+y2)/2, math.hypot(dx, dy), width, c, z,
                  order, -math.degrees(math.atan2(dy, dx)), group)

    def label(self, x, y, value, size, color, layer=5):
        self.add(TEXT, x, y, {31:b64(value.encode()), 32:size, 21:color,
                              22:color, 24:layer, 25:20, 64:1, 67:1, 96:1})

    def trigger(self, oid, x, props):
        self.add(oid, x, 345 + (oid % 7) * 18, {36:1, 64:1, 67:1, 20:20, **props})

    def change(self, x, channel, color, duration):
        r, g, b = rgb(color)
        self.trigger(COLOR, x, {7:r, 8:g, 9:b, 10:duration, 23:channel, 35:1})

    def pulse(self, x, channel, color, decay=.27):
        r, g, b = rgb(color)
        self.trigger(PULSE, x, {7:r, 8:g, 9:b, 45:.025, 46:.045, 47:decay,
                                51:channel, 52:0})

    def spike_row(self, x, floor, count, cue):
        self.cues.append(cue)
        for i in range(count):
            self.add(SPIKE, x+i*30, floor+15, {21:2, 22:1, 24:7, 25:15, 96:1})
        self.rect(x + (count-1)*15, floor-2, count*30+5, 3, 1, 6, 14)

    def deck(self, left, count, act):
        steel, trim, lamp = [self.ink(act, i) for i in (3, 4, 5)]
        for i in range(count):
            x = left + 15 + i*30
            self.add(BLOCK, x, 15, {21:3, 22:3, 24:5, 25:3, 96:1})
            self.rect(x, 14, 27, 26, steel, 5, 6)
            self.rect(x, 13, 22, 16, 3, 5, 7)
            self.line(x-9, 8, x+9, 20, 2, steel, 5, 8)
            self.disc(x-9, 23, 2.4, trim, 5, 10)
            self.disc(x+9, 6, 2.4, trim, 5, 10)
            self.rect(x, 27, 29.4, 3, lamp, 5, 12)
        for x, sign in ((left, 1), (left+30*count, -1)):
            self.rect(x+sign*2, 14, 3, 27, trim, 5, 11)

    def gameplay(self):
        for act, phrase in enumerate(SCORE):
            beat = act * 32
            for step in phrase.split():
                x = beat * BEAT * SPEED
                if step in ("s", "d"):
                    self.spike_row(x+CUE_OFFSET-(9 if step == "d" else 0),
                                   0, 1 if step == "s" else 2, x)
                if step in ("deck", "crest"):
                    self.cues.append(x)
                    self.deck(x+61, 8, act)
                    if step == "crest":
                        second = x + 1.5*BEAT*SPEED
                        self.spike_row(second+CUE_OFFSET, 30, 1, second)
                beat += 4 if step in ("deck", "crest") else 2
            if beat > (act+1)*32:
                raise ValueError(f"Station {act} exceeds its musical section: {beat}")

    def frame(self, x, y, r, act, order=0):
        sea, dark, current, metal, edge, lamp, sheen = [self.ink(act, i) for i in range(7)]
        points = [(x+r*math.cos(j*math.tau/12), y+r*math.sin(j*math.tau/12)) for j in range(12)]
        for i, (ax, ay) in enumerate(points):
            bx, by = points[(i+1)%len(points)]
            self.line(ax, ay, bx, by, 3.6, metal, 4, order)
            self.disc(ax, ay, 5, edge, 4, order+1)
            if i % 3 == 0:
                self.line(ax, ay, ax+(ax-x)*.13, ay+(ay-y)*.13, 2, edge, 4, order)
        self.disc(x, y, r*1.75, current, 3, order)
        self.disc(x, y, r*1.53, dark, 3, order+1)

    def instrument(self, x, y, r, act, serial):
        sea, dark, current, metal, edge, lamp, sheen = [self.ink(act, i) for i in range(7)]
        self.frame(x, y, r, act)
        group = 100+serial
        for j in range(12):
            a = j*math.tau/12
            self.line(x+math.cos(a)*r*.6, y+math.sin(a)*r*.6,
                      x+math.cos(a)*r*.72, y+math.sin(a)*r*.72, 1.8, edge, 4, 2)
        self.line(x-r*.55, y, x+r*.55, y, 1, current, 4, 2)
        self.line(x, y-r*.55, x, y+r*.55, 1, current, 4, 2)
        if act in (0, 3):
            for j in range(-4, 5):
                h = (10+13*(1+math.cos(j*1.3+serial))) * r/61
                self.rect(x+j*r*.115, y, 2, h, lamp if j % 3 == 0 else edge, 4, 4, group=group)
        elif act == 1:
            for j in range(8):
                a = j*math.tau/8 + serial*.9
                self.line(x, y, x+math.cos(a)*r*.45, y+math.sin(a)*r*.45,
                          1.3, edge, 4, 3, group)
                self.disc(x+math.cos(a)*r*.45, y+math.sin(a)*r*.45, 4.5, lamp, 4, 4, group)
        else:
            for j in range(4):
                self.rect(x, y, r*(.90-j*.19), r*(.90-j*.19),
                          (metal, dark, edge, lamp)[j], 4, 3+j, 45, group)
        self.disc(x, y, 5, sheen, 4, 10, group)
        self.rect(x, y-r-14, r*1.12, 12, dark, 4, 0)
        self.label(x, y-r-14, f"{act+1:02d}.{serial%8+1:02d}", .26, edge)
        start = max(1, x-355)
        self.trigger(MOVE, start, {51:group, 28:0, 29:9, 10:1.05, 30:13, 85:2})
        self.trigger(MOVE, start+340, {51:group, 28:0, 29:-9, 10:1.05, 30:13, 85:2})

    def seabed(self, x, act, mode):
        sea, dark, current, metal, edge, lamp, sheen = [self.ink(act, i) for i in range(7)]
        # Segment-and-bevel construction keeps the playing surface readable.
        self.rect(x, -15, 117, 29, dark, 4, 1)
        self.rect(x, -4, 112, 3, metal, 4, 2)
        self.rect(x, -25, 112, 2, current, 4, 2)
        self.rect(x+53, -15, 2, 14, metal, 4, 3)
        self.rect(x-49, -15, 2, 14, current, 4, 3)
        if mode:
            for k in range(3):
                self.line(x-42+k*9, -21, x-34+k*9, -9, 2.1, metal, 4, 4)
            self.rect(x+17, -14, 28, 4, lamp, 4, 4)
            self.rect(x+17, -14, 18, 1.4, sheen, 4, 5)
        else:
            for k in range(7):
                self.rect(x-34+k*10, -15, 5, 6, current, 4, 4)
        self.line(x-57, -31, x, -57, 3, metal, 4, 0)
        self.line(x, -57, x+57, -31, 3, metal, 4, 0)
        self.disc(x, -57, 5, edge, 4, 1)

    def scenery(self):
        rng = random.Random(5770)
        segment = END/4
        for act in range(4):
            left = segment*act
            sea, dark, current, metal, edge, lamp, sheen = [self.ink(act, i) for i in range(7)]
            for j in range(8):
                x = left + 267 + j*457
                y = [171, 150, 190, 155, 177, 145, 181, 157][j]
                r = [63, 47, 76, 53, 65, 51, 73, 48][j]
                self.instrument(x, y, r, act, act*8+j)
                self.line(x, y+r+8, x+65, 274, 3, current, 3, 2)
                self.line(x+65, 274, x+160, 274, 3, current, 3, 2)
            for j in range(32):
                x = left + (j+.5)*segment/32
                self.seabed(x, act, (j+act)%3 == 0)
                y = rng.uniform(100,251)
                width = rng.randrange(37,110)
                self.line(x-width/2, y, x+width/2, y, 1.25, current, 3, -4)
                for i in range(7):
                    px = x+rng.uniform(-54,54)
                    py = rng.uniform(47,265)
                    self.disc(px, py, rng.uniform(1,4), current if i<5 else metal, 3, -2)
                if j%4 == 2:
                    # Diver silhouettes and bubbles stay in the rear layer.
                    fx, fy = x-12, 75+(j%3)*16
                    for k in range(3):
                        u, v = fx-13*k, fy-7*k
                        self.rect(u, v, 13, 4, metal, 3, 1, -17)
                        self.line(u-7, v, u-13, v-4, 1.45, edge, 3, 1)
                        self.line(u-7, v, u-13, v+3, 1.45, edge, 3, 1)
                        self.disc(u+3, v+1, 1.7, edge, 3, 2)
            for j in range(8):
                x = left+91+j*segment/8
                self.line(x-45, 236, x-45, 257, 3, metal, 4, 0)
                self.line(x-45, 257, x+45, 257, 3, metal, 4, 0)
                self.line(x+45, 257, x+45, 235, 3, metal, 4, 0)
                self.rect(x, 252, 74, 3, current, 4, 1)
                for k in range(5):
                    self.rect(x+(k-2)*13, 251, 4, 3, lamp, 4, 3)
            for j in range(4):
                x = left+730+j*830
                self.line(x-133, 55, x+95, 55, 1.3, current, 3, -3)
                self.line(x-110, 43, x+103, 43, 1.3, current, 3, -3)
            for station in range(4):
                self.landmark(left+570+station*904, act, station)
            label_x = left + (225 if act == 0 else 322)
            self.rect(label_x, 218, 160, 16, dark, 5, 15)
            self.label(label_x, 218, STATIONS[act].upper(), .43, lamp)
            if act:
                self.change(left, 1000, THEMES[act][0], .48)
                self.change(left, 1001, THEMES[act][1], .48)
                self.change(left, 1002, THEMES[act][3], .48)
            self.trigger(ZOOM, max(1,left), {10:.72, 371:(1,.96,.91,.97)[act], 30:1})
            for beat in range(0,32,4):
                self.pulse(max(1,left+beat*BEAT*SPEED), lamp, THEMES[act][6])
        self.title()
        self.finale()

    def landmark(self, x, act, station):
        sea, dark, current, metal, edge, lamp, sheen = [self.ink(act, i) for i in range(7)]
        if act == 0:  # Suspended cable-saddles and ribbed bulkheads
            for side in (-1,1):
                x2 = x+side*118
                self.line(x2, 59, x2, 248, 18, dark, 3, -12)
                self.line(x2+side*6, 59, x2+side*6, 248, 2, current, 3, -11)
                self.line(x2, 211, x+side*58, 266, 16, dark, 3, -12)
                self.line(x2, 212, x+side*58, 266, 2, metal, 3, -11)
                for j in range(6):
                    self.rect(x2, 94+j*16, 13, 3, metal if j==4 else current, 3, -10)
            self.line(x-59, 266, x+59, 266, 10, dark, 3, -12)
            self.rect(x, 267, 55, 2, metal, 3, -10)
        elif act == 1:  # Beams and depth marks radiate from sonar apertures
            for r in (58, 82, 107):
                points = [(x+math.cos(a*math.pi/18)*r, 156+math.sin(a*math.pi/18)*r)
                          for a in range(5,24)]
                for j, (first,second) in enumerate(zip(points,points[1:])):
                    self.line(*first,*second,1.8,dark if j%3 else current,3,-9)
            for j in range(7):
                self.line(x+100,81+j*19,x+100+(19 if j%3==0 else 9),81+j*19,
                          2,metal if j%3==0 else current,3,-9)
            self.label(x+136,140,f"-{350+station*75} M",.31,edge,4)
        elif act == 2:  # Serpentine exchanger and radiating fins
            for j in range(8):
                px = x-94+j*27
                self.rect(px,174,18,133, dark,3,-12)
                self.rect(px-5,174,2.5,127,current,3,-11)
                for k in range(3):
                    self.rect(px+4,128+k*30,3,11,metal,3,-10)
                if j < 7:
                    self.line(px,235 if j%2==0 else 113,px+27,235 if j%2==0 else 113,
                              7,current,3,-11)
            self.line(x-112,248,x+115,248,2,metal,3,-10)
            self.line(x-112,101,x+115,101,2,metal,3,-10)
        else:  # Splayed antenna elements converge on a narrow signal band
            for j in range(6):
                dist = 24+j*17
                self.line(x-dist,85+j*5,x-dist*.52,242-j*5,4, dark,3,-12)
                self.line(x+dist,85+j*5,x+dist*.52,242-j*5,4, dark,3,-12)
                self.disc(x-dist,85+j*5,3,metal,3,-10)
                self.disc(x+dist,85+j*5,3,metal,3,-10)
            self.rect(x,130,5,139,current,3,-11)
            self.rect(x,130,1.5,140,metal,3,-10)
            for j in range(4):
                self.line(x-31-j*4,89+j*17,x+31+j*4,89+j*17,1.4,current,3,-9)

    def title(self):
        x, y = 232, 121
        self.rect(x, y, 334, 60, 21, 5, 12)
        self.rect(x, y+29, 334, 2, 24, 5, 13)
        self.rect(x, y-29, 334, 2, 24, 5, 13)
        self.label(x, y+8, NAME.upper(), .83, 25)
        self.label(x, y-15, "DEEP WATER TELEMETRY", .37, 24)
        for dx in (-155,155):
            self.rect(x+dx, y, 4, 26, 24, 5, 14)
            self.disc(x+dx, y+16, 4, 25, 5, 15)

    def finale(self):
        x = END-248
        self.frame(x, 154, 93, 3, 7)
        self.frame(x, 154, 70, 3, 9)
        for i, y in enumerate((20, 31, 42)):
            self.rect(x, y, 132-i*22, 2.0, 54+i%2, 4, 10)
        self.rect(x, 151, 250, 42, 51, 5, 17)
        self.rect(x, 130, 250, 2, 54, 5, 18)
        self.label(x, 155, "SIGNAL RESTORED", .67, 55)
        self.label(x, 140, "DROWNED MERIDIAN", .34, 54)
        self.trigger(ZOOM, END-526, {10:1.28, 371:.9, 30:1})
        self.pulse(END-235, 55, THEMES[3][6], .62)
        self.trigger(END_TRIGGER, END, {})

    def export(self, path):
        colliders = {BLOCK, SPIKE}
        assert all(k[1] not in colliders or k.get(121, 0) == 0 for k in self.objects)
        colors = "|".join(color_entry(i, color) for i, color in self.channels.items())
        header = {"kS38":colors, "kA1":0, "kA2":0, "kA3":0, "kA4":0, "kA6":13,
                  "kA7":8, "kA13":SONG_OFFSET, "kA14":"", "kA15":1, "kA16":1,
                  "kA17":1, "kA18":0, "kA22":0, "kA25":0, "kA57":1}
        raw = (";".join([record(header), *(record(o) for o in self.objects)])+";").encode()
        root = ET.Element("plist", version="1.0", gjver="2.0")
        data = ET.SubElement(root, "dict")
        description = "Traverse four deep-sea observatories. Designed for Harder."
        for key, tag, value in [
            ("kCEK", "i", 4), ("k2", "s", NAME), ("k3", "s", b64(description.encode())),
            ("k4", "s", zip_string(raw)), ("k8", "i", 0), ("k13", "t", None),
            ("k16", "i", 1), ("k17", "i", 22), ("k21", "i", 2), ("k23", "i", 2),
            ("k45", "i", 0), ("k48", "i", len(self.objects)), ("k50", "i", 51),
            ("kI6", "d", None),
        ]:
            ET.SubElement(data, "k").text = key
            if value is not None:
                ET.SubElement(data, tag).text = str(value)
            else:
                ET.SubElement(data, tag)
        path.write_text(zip_string(ET.tostring(root, encoding="utf-8", xml_declaration=True)))
        # GDShare 1.6 uses a plain XML .gmd with a nested root dictionary.
        root.remove(data)
        wrapper = ET.SubElement(root, "dict")
        ET.SubElement(wrapper, "k").text = "root"
        wrapper.append(data)
        gmd = path.with_suffix(".gmd")
        gmd.write_bytes(b'<?xml version="1.0"?>'+ET.tostring(root, encoding="utf-8"))
        gmd_fields = pairs_from_xml(ET.parse(gmd).getroot()[0][1])
        assert unzip(gmd_fields["k4"]) == raw
        assert read_level(path)[3].encode() == raw


def build():
    level = Level()
    level.gameplay()
    level.scenery()
    return level


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path(__file__).with_name(NAME+".gdlvl"))
    args = parser.parse_args()
    if args.output.suffix != ".gdlvl":
        parser.error("the output must use the .gdlvl extension")
    level = build()
    level.export(args.output)
    print(f"{args.output}: {len(level.objects):,} objects, {len(level.cues)} jumps, {END/SPEED:.1f}s")
