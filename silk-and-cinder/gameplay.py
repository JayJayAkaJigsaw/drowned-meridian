"""Hand-scored playfield for Silk and Cinder. Coordinates are editor units above ground."""

MODES = ("cube", "ship", "ball", "ufo", "wave", "robot")
SPEEDS = (311.58, 387.42, 311.58, 311.58, 387.42, 311.58)


class Layout:
    def __init__(self, level, score):
        self.level = level
        self.score = score
        self.act = 0

    def at(self, position):
        """Write the phrase in relative time, snapping accents to the recording's half beat."""
        a,b = self.score.bounds[self.act:self.act+2]
        subdivision = self.score.beat/2
        return self.score.x(a+round(position*(b-a)/subdivision)*subdivision)

    def put(self, kind, x, y, extra=None):
        props = {21: 22, 22: 25, 64: 1, 67: 1, 96: 1, 24: 3, 25: 0, 20: 2}
        props.update(extra or {})
        self.level.add(kind, x, y, props)

    def solid(self, x, bottom, width, height, group=None):
        # Center the vertical faces over the physical ledge. The artist uses these same dimensions.
        props = {128:round(width/30,5),129:round(height/30,5),21:16,22:16}
        if group:
            props[57] = group
        self.put(1, x+width/2,bottom+height/2, props)

    def spikes(self,x,count,y=0,ceiling=False):
        for idx in range(count):
            self.put(8,x+idx*30,y+(-15 if ceiling else 15),{6:180 if ceiling else 0})

    def saw(self,x,y,scale,group=None):
        props = {32:scale,21:25}
        if group:
            props[57] = group
        self.put(89,x,y,props)

    def glide_gate(self,x,center,opening,width,embellish):
        low,high = center-opening/2,center+opening/2
        if low >= 12:
            self.solid(x,0,width,low)
        if high < 290:
            self.solid(x,high,width,312-high)
        if embellish and low > 18:
            self.saw(x+width*.55,low+5,.50)
        elif embellish:
            self.saw(x+width*.55,high-5,.50)

    def moving_deck(self,x,width,height,travel,group):
        self.solid(x,0,width,height,group)
        self.level.add(901,x-245,337,{36:1,51:group,28:0,29:travel,10:.56,30:13,20:3})

    def portal(self, section, oid):
        x = self.score.x(self.score.bounds[section])
        # Collision starts at the left edge of a portal expanded by the player half-width.
        # Keep doorways tall enough for every legal approach, including the gravity ceiling.
        self.put(oid,x+30,112,{13:1,129:4.5,128:1,24:3,25:4})
        if SPEEDS[section] != SPEEDS[section-1]:
            sid = 202 if SPEEDS[section] > 320 else 201
            self.put(sid,x+(40 if sid == 202 else 31),114,{135:1,13:1,129:7,128:1})
        if section == 3:
            self.put(10,x+49,115,{135:1,129:4})

    def nursery(self):
        x = self.at
        # Open with a clear two-spike pickup, climb the stamping bed, then leap off the lip.
        self.spikes(x(.070)+50,2)
        self.solid(x(.152)+44,0,128,30)
        self.spikes(x(.152)+130,1,30)
        self.saw(x(.225)+62,19,.85)
        # Two yellow rings across a continuous bed: seed, catch, release.
        front = x(.291)+43
        self.spikes(front,7)
        self.put(36,front+44,55)
        self.put(141,front+150,73)
        self.solid(x(.414)+53,0,140,38)
        self.spikes(x(.414)+148,1,38)
        self.solid(x(.486),0,68,22)
        self.spikes(x(.486)+85,2)
        self.put(35,x(.545),3.75)
        self.spikes(x(.545)+61,4)
        # The floor shuttle rises during the approach, stays still through takeoff.
        self.moving_deck(x(.631)+40,135,26,15,101)
        self.spikes(x(.711)+57,3)
        front=x(.790)+57
        self.spikes(front,6)
        self.put(36,front+55,55)
        self.solid(x(.904)+39,0,104,30)
        self.spikes(x(.904)+128,1,30)

    def gallery(self):
        # A broad upward sweep, a shallow double slalom, then a low transition.
        score = [
            (.048,85,145,67),(.123,148,121,41),(.184,192,138,96),
            (.245,170,124,56),(.332,78,116,90),(.403,104,132,55),
            (.470,185,118,72),(.529,201,115,74),(.60,139,108,55),
            (.672,95,109,122),(.744,151,111,68),(.813,184,115,63),
            (.88,116,116,45),(.947,68,109,57),
        ]
        for i,(pos,y,gap,w) in enumerate(score):
            x=self.at(pos)
            if i in (3,8,11):
                self.solid(x,y+gap/2,w,312-y-gap/2)
                self.saw(x+w*.5,y-gap/2-16,.78)
            elif i in (1,6):
                self.solid(x,0,w,y-gap/2)
                self.saw(x+w*.65,y+gap/2+13,.72)
            else:
                self.glide_gate(x,y,gap,w,i in (2,5,9))
        for pos,y,size in ((.207,74,.91),(.356,213,.98),(.55,84,.72),(.836,68,.96)):
            self.saw(self.at(pos),y,size)

    def wheelhouse(self):
        start=self.score.x(self.score.bounds[2])
        end=self.score.x(self.score.bounds[3])
        # Ceiling rail endpoints remain visible and flush across every seam.
        start += 110
        end -= 96
        pos=start
        while pos < end-1:
            width=min(end-pos,270)
            self.solid(pos,180,width,24)
            pos+=width
        # Curtains alternately hang and rise. Flipping across the fibres is mandatory.
        chart=[(.079,False,82,3),(.162,True,116,2),(.245,False,98,3),
               (.319,True,66,2),(.390,False,124,2),(.455,True,58,3),
               (.529,False,110,1),(.620,True,74,2),(.710,False,125,3),
               (.765,True,65,2),(.849,False,117,3),(.93,True,77,2)]
        for pos,up,width,count in chart:
            x=self.at(pos)
            h=41 if count==3 else 32
            self.solid(x,180-h if up else 0,width,h)
            self.spikes(x+width/2-(count-1)*15,count,180-h if up else h,up)
        self.saw(self.at(.563),72,.61)

    def atrium(self):
        # Successive 'arches' deliberately vary width; they cue long floats and short taps.
        chart=[(.041,122,154,48),(.111,176,121,49),(.19,130,110,84),
               (.256,66,106,41),(.321,108,106,57),(.393,178,113,74),
               (.449,217,119,41),(.510,180,124,88),(.608,94,122,54),
               (.668,73,111,92),(.746,134,109,86),(.82,196,118,60),
               (.891,143,116,51),(.949,96,124,51)]
        for i,(pos,y,gap,w) in enumerate(chart):
            x = self.at(pos)
            if i in (2,7,11):
                # The upper lantern hangs on a short neck above the central opening.
                # Its rounded lower edge gives the player an extra beat of float.
                self.solid(x+8,y+gap/2+32,14,312-y-gap/2-32)
                self.saw(x+15,y+gap/2+20,1.15)
                self.solid(x,0,w,y-gap/2)
            elif i in (4,8):
                self.solid(x,y+gap/2,w,312-y-gap/2)
                self.saw(x+13,y-gap/2-12,.90,104 if i==4 else None)
                if i==4:
                    self.level.add(901,x-165,339,{36:1,51:104,28:0,29:12,10:.77,30:13,20:3})
            else:
                self.glide_gate(x,y,gap,w,i==10)
        for pos,y in ((.224,230),(.482,99),(.715,210),(.852,68)):
            self.saw(self.at(pos),y,.79)

    def furnace(self):
        # A gate opening is a full diagonal envelope (width costs vertical travel in wave).
        # Alternating high/low openings create held lines. Broader gaps allow a reversal inside.
        chart=[(.046,124,160,23),(.101,184,131,28),(.162,140,125,24),
               (.221,69,117,21),(.289,115,122,34),(.343,191,121,20),
               (.414,145,116,31),(.475,91,129,54),(.550,158,137,42),
               (.624,193,126,32),(.675,163,115,21),(.733,94,116,31),
               (.804,135,120,26),(.866,191,127,30),(.927,111,139,27)]
        for i,(pos,y,gap,w) in enumerate(chart):
            x = self.at(pos)
            if i in (3,6,10,13):
                # Cantilever tips: three fifteen-unit steps reverse the silhouette.
                for j in range(3):
                    off = (-12,0,12)[j] * (1 if i%2 else -1)
                    self.glide_gate(x+j*16,y+off,gap+12,16,False)
            else:
                self.glide_gate(x,y,gap,w,False)
        for pos,y,size in ((.132,94,.68),(.250,191,.85),(.379,63,.77),
                           (.451,207,.78),(.578,61,.79),(.700,232,.79),(.835,59,.84)):
            self.saw(self.at(pos),y,size)

    def emergence(self):
        x=self.at
        self.spikes(x(.050)+47,2)
        self.solid(x(.115)+53,0,122,52)
        self.saw(x(.115)+138,65,.54)
        self.spikes(x(.195)+54,3)
        front=x(.259)+48
        self.spikes(front,8)
        self.put(36,front+67,71)
        self.put(141,front+173,92)
        self.solid(x(.383)+51,0,83,35)
        self.solid(x(.383)+145,0,102,65)
        self.saw(x(.383)+205,79,.61)
        self.put(35,x(.505),3.75)
        self.spikes(x(.505)+55,4)
        self.moving_deck(x(.592)+41,123,26,21,102)
        self.solid(x(.670),0,63,28)
        self.spikes(x(.670)+88,2)
        self.solid(x(.737)+48,0,131,50)
        self.spikes(x(.737)+140,1,50)
        front=x(.846)+43
        self.spikes(front,6)
        self.put(36,front+68,62)
        self.solid(x(.935)+49,0,86,30)

    def build(self):
        for i,(method,portal) in enumerate(zip(
            (self.nursery,self.gallery,self.wheelhouse,self.atrium,self.furnace,self.emergence),
            (None,13,47,111,660,745))):
            self.act=i
            if i: self.portal(i,portal)
            method()


def build(level,score):
    Layout(level,score).build()
