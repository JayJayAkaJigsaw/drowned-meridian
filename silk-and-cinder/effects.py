"""Choreography of the silk cycle in native X-activated Geometry Dash triggers.

Every scattering of fibres gets its own object group. The parent anchor of an
articulated drawing moves with the drawing; its Rotate and Scale triggers keep
their independent target and centre IDs. All time values are local song beats.
"""
import math

SINE, OUT = 13, 15


class Cues:
    def __init__(self, level, score):
        self.level = level
        self.score = score

    def fire(self, beat, object_id, properties):
        time = max(0., min(self.score.end - .018, beat * self.score.beat))
        self.level.trigger(object_id, max(0.15, self.score.x(time)), properties)

    def move(self, beat, group, dx, dy, length, easing=SINE):
        self.fire(beat, 901, {51:group, 28:dx, 29:dy, 10:length*self.score.beat,
                              30:easing, 85:2})

    def rotate(self, beat, group, center, degrees, length, easing=SINE):
        self.fire(beat, 1346, {51:group, 71:center, 68:degrees, 10:length*self.score.beat,
                               30:easing, 85:2})

    def scale(self, beat, group, center, sx, sy, length):
        self.fire(beat, 2067, {51:group, 71:center, 150:round(sx,5), 151:round(sy,5),
                               10:length*self.score.beat, 30:SINE, 85:2})

    def alpha(self, beat, group, amount, length=0):
        self.fire(beat, 1007, {51:group, 35:amount, 10:length*self.score.beat})

    def zoom(self, beat, amount, length):
        self.fire(beat, 1913, {371:amount, 10:length*self.score.beat, 30:SINE})

    def pulse(self, beat, channel, color, attack, hold, release):
        red, green, blue = bytes.fromhex(color)
        self.fire(beat, 1006, {51:channel, 52:0, 7:red, 8:green, 9:blue,
                               45:attack*self.score.beat, 46:hold*self.score.beat,
                               47:release*self.score.beat, 86:1})


def background_tracking(cues):
    score = cues.score
    for scene, (left,right) in enumerate(zip(score.bounds,score.bounds[1:])):
        start = max(0, left-.92)
        stop = min(score.end-.03, right+.75)
        for first_group, span in ((500,142), (510,70)):
            group = first_group+scene
            # Artwork is authored with extended edges. At either end of the
            # shot the far bank is only 71 units from its mapped position.
            cues.move(max(0, start/score.beat-3.5), group, -span/2, 0, 0, 0)
            cues.move(start/score.beat+.008, group, span, 0, (stop-start)/score.beat, 0)


def hero_cues(cues):
    for kind, scene, subject, anchor, x in getattr(cues.level, 'fx_rigs', []):
        # The hero sits in the leading half of the frame at its main accent.
        middle = max(1, round(cues.score.t(x-95)/cues.score.beat*2)/2)
        opening = max(.1, middle-5)
        if kind == 'wheel':
            cues.rotate(opening,subject,anchor,215,9,0)
        elif kind == 'sway':
            cues.rotate(opening,subject,anchor,-12,2.5)
            cues.rotate(opening+2.6,subject,anchor,25,3.8)
            cues.rotate(opening+6.6,subject,anchor,-17,2.6)
        elif kind == 'bloom':
            cues.scale(opening,subject,anchor,.59,.84,0)
            cues.scale(opening+2,subject,anchor,1/.59,1/.84,4)
            cues.rotate(opening+2,subject,anchor,7,5)
        elif kind == 'flutter':
            for t in (opening,opening+3,opening+6):
                cues.scale(t,subject,anchor,.76,.94,1.42)
                cues.scale(t+1.47,subject,anchor,1/.76,1/.94,1.44)
        elif kind == 'rise':
            cues.move(opening,subject,0,-15,0)
            cues.move(opening+.2,subject,10,29,7)
        elif kind == 'fade':
            cues.alpha(opening,subject,.16)
            cues.alpha(opening+1,subject,1,3)
        else:
            raise ValueError(f"Unknown scenery animation rig {kind}")


def scene_score(cues):
    # Gentle shifts of framing leave approaches to portals open.
    for beat, zoom, length in [(0,.96,0), (12,.99,7), (27,.91,5), (46,.88,5),
                               (58,.96,3), (63,.91,2.5), (80,.96,5), (101,.89,4),
                               (121,.94,5), (143,.89,7), (167,.94,5),
                               (191,.87,8), (211,.94,8), (230,.87,8)]:
        cues.zoom(beat, zoom, length)
    # Graded halation in the kiln's far scenery, held out of the player layer.
    cues.fire(1, 2904,{196:0,197:6})
    for beat, strength, length in [(148,.08,4),(158,.16,5),(176,.22,3),
                                   (192,.10,4),(199,0,4)]:
        cues.fire(beat,2920,{176:strength})
    # These channels carry only atmospheric art. Hazard colours stay independent.
    for beat in (6,17,25):
        cues.pulse(beat,14,"91B79E",.8,.35,2.4)
    for beat in (36,44,52):
        cues.pulse(beat,23,"D5E7EC",.55,.2,1.65)
    # Three pickup glints at the end of the kite run
    # turn into a wide, slower ribbon of light on the drop.
    for beat in (61,62,63):
        cues.pulse(beat,26,"FFE6B6",.16,.08,.49)
    for beat in (64,77,90,97):
        cues.pulse(beat,14,"B8AABD",.25,.15,2.1)
    for beat in (106,112,120,131,138,147):
        cues.pulse(beat,26,"FFE3AF",.28,.24,1.45)
    for beat in (152,158,164,172,175,180,187,194,196):
        cues.pulse(beat,20,"FFBE9D",.12,.18,1.2)
    for beat in (200,206,218,229,237):
        cues.pulse(beat,23,"EBF6EF",.72,.2,2.4)


def airborne_marks(cues):
    """Hand-place gatherings. Each line of the score has a different gesture."""
    level, score = cues.level, cues.score
    groups = [
        # beat positions of each independently travelling group of fibres
        [5,14,24,30], [35,42,51,56,62], [67,75,82,93,102],
        [108,117,126,137,145], [155,162,171,178,190,197], [202,210,219,225,232,237],
    ]
    for scene, beats in enumerate(groups):
        for index, beat in enumerate(beats):
            group = 600+scene*30+index*2
            anchor = group+1
            x = score.x(beat*score.beat)+95
            y = ((169,225,144,207,248,187) if scene in (0,2,5)
                 else (227,190,241,208,270,220))[index]
            first = len(level.objects)
            # In full detail a family of three to six pieces rises along a
            # diagonal. Source geometry is deliberately small in the lane.
            count = (4,3,6,4,5,4)[scene]
            for j in range(count):
                px = x + j*14 - count*6
                py = y + 6*math.sin(j*1.2+index) + 4*j
                size = (7,10,6,8,5,9)[j]
                if scene == 0:                 # paired mulberry samaras
                    level.ellipse(px,py,size,2.5,21,-1,42,-32,group)
                    level.ellipse(px+5,py+2,size*.7,2,14,-1,42,18,group)
                elif scene == 1:               # airborne creases from the kite tail
                    level.line(px-5,py-2,px,py+4,1,23,-1,42,group)
                    level.line(px,py+4,px+8,py-1,1.3,14,-1,42,group)
                elif scene == 2:               # loose double filaments in the loom
                    level.line(px-size,py-2,px+4,py+2,1.2,23,-1,42,group)
                    level.line(px+4,py+2,px+8,py+1,1,14,-1,42,group)
                elif scene == 3:               # small lanterns seen across the valley
                    level.ellipse(px,py,4,6,20,-1,42,-9,group)
                    level.rect(px,py+3.2,3.5,.9,17,-1,42,0,group)
                    level.line(px,py-3,px-1,py-6,.7,26,-1,42,group)
                elif scene == 4:               # chips of ash lifting diagonally
                    level.ellipse(px,py,size,2,20,-1,42,42+j*8,group)
                    level.disc(px+5,py+7,1.5,26,-1,42,group)
                else:                          # paired flakes of torn silk
                    level.ellipse(px-2,py+2,size*.8,2.6,23,-1,42,-37,group)
                    level.ellipse(px+2,py+1,size*.72,2.2,21,-1,42,51,group)
            # Optional particles only. Major hero animation remains in low detail.
            for obj in level.objects[first:]:
                obj[103] = 1
            level.add(917,x,y,{57:anchor,135:1,121:1,96:1,103:1,24:-1,25:-12})
            enter = max(.02, beat-4)
            cues.alpha(enter,group,0)
            cues.alpha(enter+.02,group,(.72,.78,.68,.86,.91,.86)[scene],1.8)
            cues.rotate(enter+.02,group,anchor,(-14,9,-8,5,22,-15)[scene],6)
            drift = (-10,17,27,5,-22,18)[scene]
            cues.move(enter+.02,group,drift,12+scene*2,6)
            # Anchor follows the translational path as well as the design.
            cues.move(enter+.02,anchor,drift,12+scene*2,6)
            cues.alpha(beat+2.25,group,0,1.6)


def build(level, score):
    cues = Cues(level,score)
    cues.fire(0,2899,{161:1,195:1})
    background_tracking(cues)
    scene_score(cues)
    # Strike only the clerestory glass on the strongest detected attack in alternating bars.
    import csv
    from engine import BASE
    with (BASE/'music/subdivisions.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    for i in range(0,len(rows),16):
        hit=max(rows[i:i+8],key=lambda row:float(row['relative_peak_strength']))
        if hit['nearest_peak_level_seconds'] and float(hit['relative_peak_strength'])>.5:
            t=float(hit['nearest_peak_level_seconds'])
            cues.pulse(t/score.beat,28,"D5BFAC",.28,.16,1.65)
    airborne_marks(cues)
    hero_cues(cues)
