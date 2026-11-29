"""Scenic plates for Silk and Cinder. Coordinates are native editor units.

Each plate follows an ink-and-paper construction: a contour, a folded face,
then a few cut lines. Work at the size of one screen when placing each motif.
"""
import math
import random


def path(l, pts, width, c, z=-1, order=0, g=None):
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        if math.hypot(x2-x1,y2-y1) > .22:
            l.line(x1,y1,x2,y2,width,c,z,order,g)


def bezier(a,b,c,d,steps=12):
    return [tuple((1-t)**3*p+3*(1-t)**2*t*q+3*(1-t)*t*t*r+t**3*s
                  for p,q,r,s in zip(a,b,c,d))
            for t in [i/steps for i in range(steps+1)]]


def xf(pts,x,y,s=1,mirror=1):
    return [(x+u*s*mirror,y+v*s) for u,v in pts]


def detail(l, fn, *args):
    """Small secondary marks may be omitted by the game's Low Detail Mode."""
    start = len(l.objects)
    fn(*args)
    for o in l.objects[start:]:
        o[103] = 1


def arc(l,x,y,rx,ry,start,stop,width,c,z,order,g=None,n=15):
    pts = [(x+rx*math.cos(math.radians(start+(stop-start)*i/n)),
            y+ry*math.sin(math.radians(start+(stop-start)*i/n))) for i in range(n+1)]
    path(l,pts,width,c,z,order,g)


def rig(l,kind,act,x,y):
    group = 1500+2*len(l.fx_rigs)
    pivot = group+1
    # The plain native group anchor has Hide and No Touch enabled.
    l.add(917,x,y,{57:pivot,121:1,135:1,96:1,64:1,67:1})
    l.fx_rigs.append((kind,act,group,pivot,x))
    return group


def horizon(l,a,b,act):
    """Block printed skies, distant folded ridge lines, and low haze."""
    # Overscan for the camera on initiation and arrival.
    left = a-960 if act==0 else a
    right = b+960 if act==5 else b
    tile = 270
    samples = max(1, math.ceil((right-left)/tile))
    width = (right-left)/samples
    for i in range(samples):
        x = left+(i+.5)*width
        # A ±500-unit view is covered even during a high jump or zoom out.
        for low,high in ((-216,0),(0,200),(200,400),(400,600)):
            l.rect(x,(low+high)/2,width+1,high-low+1,10,-3,-950)
    far = 500+act
    mid = 510+act
    rng = random.Random(2999+act)
    # Stratified ridges: each quadrilateral has an independent silhouette
    # and facets pass behind the next one, so they can scroll in the editor.
    tops = [
        (124,34,19),(165,57,31),(137,46,21),(130,37,25),(145,51,29),(119,38,23)
    ]
    baseline,amp,wobble=tops[act]
    for layer,g,c in [(0,far,11),(1,far,12),(2,mid,13)]:
        origin = left-145
        last = (origin,baseline+55-43*layer)
        for k in range(math.ceil((right-left+330)/98)+1):
            x = origin+(k+1)*98
            wave = (math.sin(k*.63+2*act+layer)*amp+
                    math.sin(k*.19+layer*2.7)*wobble+
                    rng.uniform(-15,15))
            y = baseline+47-43*layer+wave
            z_ord=-700+layer*20
            l.poly([last,(x,y),(x,-180),(last[0],-180)],c,-3,z_ord,g)
            if layer<2 and y>last[1]+12:
                l.poly([last,(x,y),(x-22,y-17),(last[0]+45,last[1]-12)],
                       10+layer,-3,z_ord+1,g)
            if layer==2 and k%3:
                detail(l,path,l,[(last[0]+3,last[1]-5),(x-3,y-5)],1.1,12,-3,z_ord+1,g)
            last=(x,y)
    # Wisps are ribbons, not dots. The two lips taper into the paper.
    for i in range(max(2,int((b-a)/245))):
        x = a+55+i*242+rng.uniform(-42,36)
        y = rng.uniform(180,322)
        if x>b-30:continue
        span=rng.uniform(25,92)
        l.poly([(x-span,y),(x-.42*span,y+2),(x+.1*span,y+5),
                (x+.59*span,y+2),(x+span,y+1),(x+.1*span,y+2)],11,-3,-730,far)
        if i%3==1:
            l.ellipse(x+span*.4,y+12,span*.66,2,11,-3,-731,0,far)


def radial(l,x,y,r,act,style):
    g=500+act
    l.disc(x,y,r*2,11,-3,-812,g)
    l.disc(x,y,r*1.82,23 if act in (1,3) else 20,-3,-811,g)
    if style=="eclipse":
        l.disc(x-r*.17,y+r*.22,r*1.58,10,-3,-810,g)
    elif style=="disc":
        for i in (0,1,2):
            l.rect(x,y-r*.26-i*r*.19,1.45*r,1.3,11,-3,-809,0,g)
    else:
        arc(l,x,y,r*1.14,r*1.14,15,138,1.2,11,-3,-810,g)
        l.disc(x+r*.82,y+r*.80,3.1,22,-3,-809,g)


def leaf(l,x,y,size,angle,side,c1,c2,z=-1,order=1,g=None):
    """An oblique mulberry leaf, including asymmetrical saw-tooth margins."""
    ang=math.radians(angle)
    def tr(points):
        return [(x+size*(u*math.cos(ang)-v*math.sin(ang)*side),
                 y+size*(u*math.sin(ang)+v*math.cos(ang)*side)) for u,v in points]
    blade=[(0,0),(.13,.29),(.30,.29),(.34,.37),(.51,.30),(.56,.33),
           (.76,.20),(1,.02),(.67,-.16),(.61,-.23),(.39,-.18),(.31,-.21),(.17,-.1)]
    l.poly(tr(blade),c1,z,order,g)
    l.poly(tr([(0,0),(.34,.10),(.68,.09),(1,.02),(.65,-.12),(.37,-.16),(.15,-.08)]),
           c2,z,order+1,g)
    path(l,tr([(.02,.01),(.5,.075),(.91,.038)]),max(.7,size*.025),14,z,order+2,g)


def mulberry(l,x,y,s,mirror=1,g=None):
    pts=xf([(-134,-y/s-4),(-133,-54),(-125,-38),(-82,-13),(-43,-3),(-3,16),(42,28),(94,56)],x,y,s,mirror)
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        path(l,[p,q],max(1.4,8.6-i*.9)*s,16,-1,7,g)
    for u,v,size,angle,side in [(-96,-19,43,144,1),(-81,-10,31,107,1),
             (-62,-8,57,60,-1),(-46,-1,42,-45,1),(-29,4,38,120,1),
             (-2,16,48,-28,1),(12,19,31,82,-1),(27,23,43,48,-1),
             (50,34,36,-28,1),(66,41,35,77,-1),(85,51,32,42,1)]:
        leaf(l,x+u*s*mirror,y+v*s,size*s,angle if mirror==1 else 180-angle,
             side*mirror,17 if side>0 else 14,13 if side>0 else 16,-1,9,g)
    for u,v in [(-41,-4),(20,21),(74,42)]:
        bx,by=x+u*s*mirror,y+v*s
        path(l,[(bx,by),(bx+2*s,by-9*s)],1.8*s,16,-1,10,g)
        for j,(dx,dy) in enumerate([(-2,-9),(2,-10),(-4,-13),(0,-14),(4,-14),(-2,-17),(2,-18),(0,-21)]):
            l.disc(bx+dx*s,by+dy*s,(6.3 if j<6 else 4.8)*s,19 if j%3==0 else 16,-1,11,g)


def glasshouse(l,x,y,s,profile):
    """Gabled fern house, cupola house and sloping propagation wing."""
    base = 118 if profile!=2 else 145
    roof = [[(-115,53),(-82,86),(-46,101),(0,111),(46,101),(82,86),(115,53)],
            [(-117,54),(-80,68),(-49,72),(-38,99),(-16,113),(0,125),(20,111),(39,96),(49,72),(80,68),(117,54)],
            [(-145,47),(-95,64),(-63,75),(-35,83),(20,94),(57,106),(96,112),(145,62)]][profile]
    top = xf(roof,x,y,s)
    shape=[(x-base*s,y)]+top+[(x+base*s,y)]
    l.poly(shape,13,-1,-30)
    for i in range(len(roof)-1):
        a,b=roof[i],roof[i+1]
        if i%2==0:
            l.poly(xf([(a[0]+1,4),(a[0]+1,a[1]-3),(b[0]-1,b[1]-3),(b[0]-1,4)],x,y,s),
                   14,-1,-29)
        path(l,xf([(a[0],0),a,b],x,y,s),2.2*s,16,-1,-25)
        if b[0]-a[0]>26:
            u=(a[0]+b[0])*.5
            path(l,xf([(u,2),(u,(a[1]+b[1])*.5)],x,y,s),1.25*s,13,-1,-26)
    for v in (8,27,46):
        path(l,xf([(-base,v),(base,v)],x,y,s),2*s,16,-1,-25)
    path(l,top,3.4*s,17,-1,-24)
    for u in range(-int(base)+8,int(base),22):
        path(l,xf([(u,8),(u+12,27)],x,y,s),.8*s,17,-1,-24)
    for u in (-43,0,43):
        l.ellipse(x+u*s,y+13*s,14*s,26*s,13,-1,-26,-17)
    l.rect(x,y+2*s,2*base*s,6*s,16,-1,-21)


def kite(l,x,y,s,act,tilt,variant):
    g=rig(l,'sway',act,x,y+39*s)
    mirror=1 if tilt>0 else -1
    def p(pts):return xf(pts,x,y,s,mirror)
    tail=bezier((0,-29),(-29,-55),(-71,-13),(-98,-49),14)
    path(l,p(tail),2*s,19,-1,-4,g)
    for u,v in tail[4::4]:
        l.poly(p([(u-4,v-4),(u+4,v+2),(u+2,v-5)]),20,-1,-3,g)
    wing=[(-42,9),(2,47),(47,11),(-4,-32)]
    l.poly(p(wing),16,-1,3,g)
    for tri,col in [([(-37,9),(2,42),(0,9)],22), ([(2,42),(42,11),(0,9)],18),
                     ([(42,11),(-4,-26),(0,9)],19),([(-4,-26),(-37,9),(0,9)],23)]:
        l.poly(p(tri),col,-1,5,g)
    for a,b in [((-38,9),(41,11)),((2,43),(-4,-28))]:
        path(l,p([a,b]),1.3*s,16,-1,7,g)
    if variant:
        for d in (8,15):
            path(l,p([(-d,8),(0,d+9),(d,10)]),1.15*s,17,-1,8,g)


def crane(l,x,y,s,mirror=1):
    """An angular folded crane in three pieces, tail and folded neck."""
    def p(pts):return xf(pts,x,y,s,mirror)
    for pts,c in [
        ([(-31,5),(-5,0),(13,9),(29,32),(27,15),(35,20),(41,20),(34,14),(28,13),(21,-1),(-6,-6)],17),
        ([(-14,0),(-31,36),(6,7),(21,4),(1,-1)],18),
        ([(-13,0),(-29,34),(0,8)],22),
        ([(-5,-2),(7,6),(25,32),(10,1)],23)]:
        l.poly(p(pts),c,-1,8)
    path(l,p([(-23,28),(-7,5),(-1,4)]),.9*s,17,-1,9)


def terrace(l,x,y,s,flip,depth):
    g=511
    # Stepped earthen silhouette; contour seams lead the eye towards the eave.
    pts=[(-115,-27),(-115,4),(-83,4),(-69,15),(-39,15),(-23,25),(4,25),(24,38),
         (62,38),(79,47),(114,47),(114,-27)]
    l.poly(xf(pts,x,y,s,flip),13,-3,-260,g)
    for d in (3,9,17):
        path(l,xf([(u,v-d) for u,v in pts[1:-1]],x,y,s,flip),1.8*s,14,-3,-259,g)
    for u,v,wide in [(-38,17,24),(61,40,40),(93,48,24)]:
        bx,by=x+u*s*flip,y+v*s
        l.rect(bx,by+7*s,wide*s,15*s,17,-3,-253,0,g)
        l.poly(xf([(-wide*.7,0),(-wide*.23,8),(0,15),(wide*.17,9),
                    (wide*.73,0),(wide*.55,-2),(-wide*.5,-2)],bx,by+14*s,s),16,-3,-252,g)
        for slit in (-.24,.24):
            l.rect(bx+wide*s*slit,by+7*s,3*s,8*s,13,-3,-251,0,g)


def cocoon(l,x,y,s,act,g=None):
    if g is None:g=rig(l,'sway',act,x,y+49*s)
    pts=[(-2,34),(-14,27),(-22,15),(-23,1),(-19,-17),(-10,-31),
         (1,-36),(11,-27),(20,-14),(24,4),(19,22),(10,31)]
    l.poly(xf(pts,x,y,s),17,-1,12,g)
    l.poly(xf([(-9,29),(-17,16),(-18,2),(-12,-17),(2,-31),
               (9,-23),(14,-7),(12,14),(4,26)],x,y,s),20,-1,13,g)
    for j in range(8):
        q=-23+j*6
        extent=math.sqrt(max(0,1-(q/36)**2))*19
        curve=bezier((-extent,q+5),(-2,q-3),(8,q+.5),(extent,q+8),6)
        path(l,xf(curve,x,y,s),1.1*s,22 if j%3==0 else 17,-1,14,g)
    path(l,xf([(0,33),(-1,47),(0,56)],x,y,s),1.3*s,17,-1,11,g)
    return g


def wheel(l,x,y,s,act,style=0):
    g=rig(l,'wheel',act,x,y)
    for diameter,col in [(100,16),(94,17),(85,13),(73,16),(67,13)]:
        l.disc(x,y,diameter*s,col,-1,2,g)
    for j in range(8):
        a=j*math.tau/8+.17
        vx,vy=math.cos(a),math.sin(a)
        px,py=-vy,vx
        l.poly([(x+7*s*vx,y+7*s*vy),(x+39*s*vx+2.8*s*px,y+39*s*vy+2.8*s*py),
                (x+40*s*vx-2*s*px,y+40*s*vy-2*s*py)],17,-1,5,g)
        l.disc(x+44.5*s*vx,y+44.5*s*vy,2.3*s,22,-1,6,g)
    for diameter,col in [(20,16),(14,19),(7,22)]:
        l.disc(x,y,diameter*s,col,-1,9,g)
    # Pedestal stays stationary as the wheel turns.
    path(l,xf([(-36,-69),(0,-1),(32,-69)],x,y,s),6*s,16,-1,11)
    l.rect(x,y-69*s,80*s,6*s,17,-1,12)


def loom(l,x,y,s,typ):
    """A sloping warp with a polished shuttle, supported by pegged trestles."""
    for u in (-94,91):
        path(l,xf([(u-13,-53),(u+3,55),(u+15,-50)],x,y,s),5*s,16,-1,0)
        l.disc(x+(u+3)*s,y+56*s,10*s,17,-1,2)
    for j in range(14):
        u=-76+j*11
        path(l,xf([(u-8,-40),(u+6,48)],x,y,s),1*s,18 if j%3==0 else 14,-1,2)
    for v in (-40,48):
        l.rect(x,y+v*s,203*s,8*s,17,-1,4)
        l.rect(x,y+(v+2)*s,202*s,1.5*s,20,-1,5)
    for j in range(7):
        v=-31+j*7
        path(l,xf([(-73,v),(82,v+5)],x,y,s),1.6*s,17,-1,5)
    l.poly(xf([(-60,-3),(-37,6),(35,13),(58,9),(38,2),(-29,-7)],x,y,s),16,-1,7)
    l.ellipse(x,y+4*s,42*s,6*s,22,-1,9,-6)


def worm(l,x,y,s,mirror=1):
    """A profile of Bombyx on a curved stem. Each segment overlaps its collar."""
    spine=[(-56,-3),(-45,-1),(-32,2),(-18,7),(-4,14),(10,22),
           (24,23),(37,17),(47,15)]
    path(l,xf([(-88,-16),(-35,-11),(12,-1),(66,2)],x,y,s,mirror),3.8*s,16,-1,13)
    for i,(u,v) in enumerate(spine):
        w=14 if i==0 else 20 if i<6 else 22
        bx,by=x+u*s*mirror,y+v*s
        l.ellipse(bx,by,w*s,(14+i%3*2)*s,17,-1,14+i,9*mirror)
        l.ellipse(bx,by+2*s,(w-3)*s,(10+i%3*2)*s,22,-1,15+i,9*mirror)
        if i in (2,4,6,7):
            path(l,xf([(u,v-4),(u+1,v-12),(u+7,v-13)],x,y,s,mirror),1.8*s,16,-1,27)
    l.disc(x+48*s*mirror,y+18*s,3.2*s,15,-1,26)
    l.disc(x+51*s*mirror,y+14*s,1.6*s,19,-1,26)
    leaf(l,x-54*s*mirror,y-11*s,45*s,155 if mirror==1 else 25,mirror,17,14,-1,12)


def lantern(l,x,y,s,act,design):
    g=rig(l,'sway',act,x,y+37*s)
    if design%3==0:  # Hexagonal silk-panel night light.
        shell=[(-16,29),(16,29),(29,16),(30,-9),(15,-27),(-13,-27),(-29,-10),(-30,14)]
    elif design%3==1:  # Flat emperor's parasol, suspended over a little bell.
        shell=[(-8,35),(8,35),(23,19),(34,10),(33,3),(18,-16),(8,-27),
               (-9,-27),(-16,-17),(-32,2),(-33,10),(-18,21)]
    else:
        shell=[(-11,38),(12,38),(17,24),(22,14),(20,-14),
               (12,-35),(-12,-35),(-21,-11),(-23,15),(-16,27)]
    l.poly(xf(shell,x,y,s),16,-1,7,g)
    l.poly(xf([(u*.91,v*.91) for u,v in shell],x,y,s),20,-1,8,g)
    for side in (-1,1):
        for f in (.56,.82):
            curve=bezier((side*6,30),(side*28*f,11),(side*27*f,-12),(side*6,-28),9)
            path(l,xf(curve,x,y,s),1.1*s,17,-1,9,g)
    l.poly(xf([(0,15),(5,1),(0,-15),(-5,-1)],x,y,s),22,-1,10,g)
    for v,w in [(30,30),(-29,27),(-34,14)]:
        l.rect(x,y+v*s,w*s,3.3*s,17 if v!=-29 else 16,-1,11,0,g)
    for u in (-4,0,4):
        path(l,xf([(u,-33),(u*.82,-44),(u*.4,-51+(u%3))],x,y,s),1.2*s,19,-1,11,g)
    return g


def lightline(l,x0,x1,y,sag,act,n,serial):
    def height(t):
        return y-sag*4*t*(1-t)
    g=510+act
    points=[(x0+(x1-x0)*i/16,height(i/16)) for i in range(17)]
    path(l,points,2,13,-1,-10)
    for i in range(n):
        t=(i+.52)/n
        x=x0+t*(x1-x0)
        scale=(.65,.38,.49,.32,.55,.41)[(i+serial)%6]
        # Hanging wire belongs to the static architecture. Its attachment sits over the pendulum.
        stem=(6,21,8,16)[(i+serial)%4]
        path(l,[(x,height(t)),(x,height(t)-stem)],1.4,16,-1,-8)
        lantern(l,x,height(t)-stem-37*scale,scale,act,i+serial)


def moonbridge(l,x,y,s):
    """One plank arch with a central covered pavilion over the water."""
    for side in (-1,1):
        path(l,xf([(side*124,-17),(side*104,1),(side*77,14),(side*45,21),(0,23)],x,y,s),
             5*s,16,-1,-23)
        path(l,xf([(side*124,-9),(side*104,9),(side*77,22),(side*45,30),(0,31)],x,y,s),
             1.4*s,19,-1,-22)
        for u,v in [(32,23),(62,18),(89,7),(111,-5)]:
            l.rect(x+side*u*s,y+(v+4)*s,2.2*s,13*s,17,-1,-22)
    p=[(-45,56),(-28,61),(-10,67),(0,78),(9,68),(32,60),(47,56),(43,52),
       (20,54),(-19,54),(-42,52)]
    l.poly(xf(p,x,y,s),16,-1,-23)
    for u in (-27,27):
        l.rect(x+u*s,y+41*s,3.5*s,30*s,16,-1,-23)
    l.disc(x,y+79*s,4*s,20,-1,-22)
    for i in range(6):
        l.rect(x+math.sin(i*2)*28*s,y-(25+i*6)*s,(59-i*7)*s,1.5*s,14,-1,-25)


def kiln(l,x,y,s,shape):
    # Stepped chimney, a shouldered brick body, and a recessed firebox.
    silhouette=[(-108,0),(-104,40),(-85,56),(-62,63),(-43,93),(-27,99),(-24,131),
                (15,131),(17,105),(46,99),(60,71),(86,62),(104,39),(108,0)]
    if shape:
        silhouette[5:9]=[(-39,107),(-33,151),(12,151),(17,110)]
    l.poly(xf(silhouette,x,y,s),16,-1,-18)
    l.poly(xf([(-102,3),(-98,37),(-79,52),(-54,58),(-37,86),(-16,94),
               (-16,112),(-8,117),(-6,90),(19,84),(37,67),(55,57),(67,39),(73,2)],x,y,s),17,-1,-17)
    fire=[(-45,5),(-43,27),(-34,44),(-17,53),(0,58),(22,50),(38,36),(45,18),(45,5)]
    l.poly(xf(fire,x,y,s),15,-1,-10)
    for k,col in [(1,19),(.77,20),(.5,22)]:
        l.poly(xf([(u*k,4+(v-4)*k) for u,v in
                   [(-36,6),(-29,19),(-31,33),(-19,26),(-10,40),(-11,48),
                    (1,38),(6,22),(16,35),(23,31),(26,20),(34,7)]],
                  x,y,s),col,-1,-8+int((1-k)*6))
    for j in range(6):
        v=13+j*12
        for side in (-1,1):
            u=side*(58-j*1.7)
            path(l,xf([(u,v),(u+side*(28-j*3),v)],x,y,s),1.3*s,13,-1,-13)
            if j%2==0:
                path(l,xf([(u+side*9,v),(u+side*9,v+8)],x,y,s),1.2*s,13,-1,-13)
    for j in (0,1):
        path(l,xf([(-103+j*3,-2-j*4),(107-j*2,-2-j*4)],x,y,s),3*s,14,-1,-12)


def smoke(l,x,y,s,act,mirror):
    # Nested hooked plume. Lower saturation distinguishes vapour from the fiery colliders.
    for j in range(4):
        pts=bezier((-6+j*5,0),(-26+j*5,24),(45+j*4,41),(17+j*5,65+j*4),11)
        pts+=bezier(pts[-1],(-2+j*6,89),(46+j*4,93),(64+j*3,112),9)[1:]
        path(l,xf(pts,x,y,s,mirror),s*(6-j),13 if j%2==0 else 14,-1,-25)
    for j in range(5):
        l.disc(x+(35+j*8)*s*mirror,y+(89+j*8)*s,3*s,17,-1,-21)


def moth(l,x,y,s,act,design=0,animate=True):
    """A silk moth cut from four patterned wings. Each forewing has a
    discal spot, scalloped fascia and a fan of pale radial veins."""
    g=rig(l,'flutter',act,x,y) if animate else None
    outer=[(4,5),(14,20),(34,31),(59,39),(85,47),(104,48),(102,37),
           (95,24),(85,15),(78,9),(72,12),(64,3),(57,4),(47,-1),(40,0),
           (32,-4),(24,-1),(10,-4)]
    hind=[(7,0),(36,12),(57,9),(68,-5),(67,-19),(61,-23),(56,-22),
          (49,-31),(43,-29),(36,-35),(28,-34),(20,-46),(13,-49),(15,-31),(6,-16)]
    for side in (-1,1):
        def pts(a):return xf(a,x,y,s,side)
        l.poly(pts(hind),17,-1,18,g)
        l.poly(pts([(8,-1),(36,9),(53,6),(63,-4),(60,-16),(51,-17),
                    (40,-25),(29,-24),(19,-34),(20,-18)]),19,-1,19,g)
        l.poly(pts(outer),16,-1,20,g)
        l.poly(pts([(7,6),(16,19),(41,33),(73,42),(99,45),(94,32),
                    (81,19),(65,10),(56,8),(36,3),(21,4)]),
               21 if design%2==0 else 18,-1,21,g)
        l.poly(pts([(9,5),(26,16),(51,24),(77,27),(94,37),(86,24),
                    (76,20),(53,17),(30,11)]),18 if design%2==0 else 19,-1,22,g)
        for u,v in [(31,5),(49,8),(69,12),(87,21),(96,35)]:
            curve=bezier((8,7),(24,14),(u*.8,v+7),(u,v),6)
            detail(l,path,l,pts(curve),max(.65,1.1*s),17,-1,24,g)
        for u,v,rx,ry,col in [(48,22,22,15,16),(48,23,16,10,20),(47,24,8,6,22),
                                 (41,-11,16,12,16),(41,-10,11,7,18),(41,-9,5,4,22)]:
            l.ellipse(x+u*s*side,y+v*s,rx*s,ry*s,col,-1,26,-side*12,g)
        for j in range(4):
            u=68+j*7
            v=32+j*3
            l.disc(x+u*s*side,y+v*s,(2.8-j*.32)*s,22,-1,25,g)
        feeler=bezier((2,12),(5,19),(17,27),(22,27),7)
        path(l,pts(feeler),max(.65,1.25*s),16,-1,27,g)
        for i in range(1,7):
            u,v=feeler[i]
            path(l,pts([(u,v),(u+1,v+(6.5-i*.58))]),max(.55,.85*s),16,-1,27,g)
    l.ellipse(x,y-2*s,7.5*s,37*s,16,-1,29,0,g)
    l.ellipse(x,y+5*s,11*s,15*s,22,-1,30,0,g)
    l.disc(x,y+13*s,7*s,17,-1,31,g)
    for j in range(3):
        path(l,xf([(-2,-4-j*4.4),(2,-4-j*4.4)],x,y,s),.8*s,17,-1,30,g)


def spray(l,x,y,s,mirror,c=14):
    stem=bezier((-40,-20),(-12,5),(-4,28),(36,50),10)
    path(l,xf(stem,x,y,s,mirror),1.7*s,c,-1,-11)
    for i in range(2,10):
        u,v=stem[i]
        a=math.radians(70 if i%2 else -8)
        d=(22-i)*s
        qx=x+u*s*mirror; qy=y+v*s
        ex=qx+d*math.cos(a)*mirror; ey=qy+d*math.sin(a)
        path(l,[(qx,qy),(ex,ey)],s,c,-1,-10)
        l.ellipse(ex,ey,8*s,3.2*s,17,-1,-9,-mirror*math.degrees(a))


def works(l,x,s,j,act,half):
    """Support the illustrated subjects on the same plane as their feet and pivots."""
    deck=(67,80-27*s,142-50*s if j%2 else 92,77-17*s,58,35)[act]
    width=(145 if act==0 and j%3==2 else (118,115,115,124,108,104)[act])*s
    g=511 if act==1 else None
    def beam(u,v,w,h,c,order):
        l.rect(u,v,w,h,c,-3 if g else -1,order,group=g)
    beam(x,deck-4,width*2+10,8,16,-40)
    beam(x,deck-2,width*2+10,2,14,-39)
    for sign in (-1,1):
        u=x+sign*(width-7)
        beam(u,(deck-8)/2,7,deck,13,-41)
        l.line(u,deck-8,x+sign*width*.5,7,3,13,-3 if g else -1,-42,g)
    if act==2 and j%2==0:
        for sign in (-1,1):
            l.line(x+sign*32,deck,x,158,6,16,-1,-32)
    if act in (2,3,5):
        hook=x+(133 if act==2 else 0)
        top=(212+49*.63 if act==2 else 148+37*s*1.48 if act==3 else 190+49*s)
        if act==2 or act==3 and j%2 or act==5 and j%3==1:
            l.line(hook-45,0,hook-45,top+24,4,13,-1,-35)
            l.line(hook-45,top+24,hook,top+24,3,16,-1,-34)
            l.line(hook-45,top,hook-15,top+24,2,16,-1,-35)
            l.line(hook,top+24,hook,top,1.5,17,-1,-34)
    # Clerestory windows: pointed glass, round fanlights and shuttered kiln vents.
    # A continuous arcade carries the windows and their sills. Changes in roofline
    # distinguish the bays without breaking the masonry at the adjoining ends.
    roof=96+(4,12,24,10,15,2)[act]+8*math.sin(j*1.4)
    wall=[(x-half,-14),(x-half,84),(x-half*.68,84),(x-half*.56,roof),
          (x+half*.38,roof),(x+half*.49,84),(x+half,84),(x+half,-14)]
    l.poly(wall,12,-3,-212)
    path(l,wall[1:-1],2,14,-3,-211)
    l.rect(x,18,half*2+.2,3,14,-3,-208)
    # Wide scenes have a second architectural scale: scalloped glass vaults,
    # lattice pylons, or a clerestory with pleated silk stretched between posts.
    if j%3==1:
        span=half*.93
        gfar=500+act
        if act in (0,3,5):
            rib=bezier((x-span,112),(x-span*.56,325),(x+span*.56,325),(x+span,112),26)
            path(l,rib,5,12,-3,-600,gfar)
            path(l,[(u,v-6) for u,v in rib],1.4,14,-3,-599,gfar)
            for k in range(3,24,4):
                u,v=rib[k]
                l.line(u,v,u-9,117,1.3,12,-3,-602,gfar)
        else:
            for sign in (-1,1):
                foot=x+sign*span*.73
                crest=257+(j%2)*20
                path(l,[(foot-17,95),(foot,crest),(foot+17,95)],3,12,-3,-600,gfar)
                for k in range(4):
                    h=114+k*27
                    l.line(foot-13+k*2,h,foot+11-k*2,h+23,1.3,14,-3,-598,gfar)
            sail=bezier((x-span*.73,crest),(x-span*.35,192),(x+.25*span,187),(x+.73*span,crest),16)
            l.poly(sail+[(x+span*.25,242),(x-span*.22,233)],11,-3,-607,gfar)
            path(l,sail,1.8,14,-3,-601,gfar)
    step=half*2/5
    for i in range(5):
        u=x-half+(i+.5)*step
        sill=21+(j%3)*4
        crown=sill+(27,38,51,62,33,44)[act]+8*math.cos(i*.8+j)
        w=18+(i+j)%3*3
        pane=[(u-w,sill),(u-w,crown-12),(u,crown),(u+w,crown-12),(u+w,sill)]
        l.poly(pane,13,-3,-205)
        inside=[(u+(px-u)*.74,sill+3+(py-sill)*.82) for px,py in pane]
        l.poly(inside,28,-3,-204)
        l.line(u,sill,u,crown-4,2,13,-3,-203)
        l.line(u-w,sill+11,u+w,sill+11,2,13,-3,-203)
        if act in (2,4):
            for dy in (4,18,23):
                l.line(u-w,sill+dy,u+w,sill+dy+3,2,13,-3,-202)


def build(l,score):
    l.fx_rigs=[]
    for act,(a,b) in enumerate(zip(score.xbounds,score.xbounds[1:])):
        horizon(l,a,b,act)
        n=round((b-a)/435)
        for j in range(n):
            x=a+(j+.5)*(b-a)/n
            s=(.86,1.13,.76,1.02,.93)[j%5]
            flip=1 if j%2 else -1
            works(l,x,s,j,act,(b-a)/(2*n))
            if act==0:
                glasshouse(l,x,67,s,j%3)
                mulberry(l,x+135,68,s*.85,flip)
                if j%2: worm(l,x-62,166,s*.6,flip)
            elif act==1:
                terrace(l,x,80,s,flip,j)
                kite(l,x+27,204+(j%3)*17,s,act,flip*12,j%2)
                if j%2: crane(l,x+127,176,.65,flip)
            elif act==2:
                if j%2: loom(l,x,142,s,j%2)
                else: wheel(l,x,158,s,act)
                cocoon(l,x+133,212,.63,act)
                if j%3==1: worm(l,x-123,105,.76)
            elif act==3:
                lightline(l,x-(b-a)/(2*n),x+(b-a)/(2*n),275,36,act,4,j)
                if j%2==0: moonbridge(l,x,77,s)
                else: lantern(l,x,148,s*1.48,act,j)
            elif act==4:
                kiln(l,x,58,s,j%2)
                smoke(l,x-5*s,58+(151 if j%2 else 131)*s,s,act,flip)
                if j%3==1: moth(l,x+119,211,.40,act,j)
            else:
                spray(l,x+100,83,s,flip)
                if j%3==0: mulberry(l,x-80,78,s,flip)
                elif j%3==1: cocoon(l,x,190,s,act)
                else: moth(l,x,176,s,act,j)
        radial(l,a+235,228,56,act,'disc' if act!=4 else 'eclipse')
    moth(l,score.xbounds[-1]-223,172,1.22,5,1)
    l.label(242,163,'SILK AND CINDER',.68,22,1)


def silk_canopy(l,score):
    """Dyed ribbons trace the same thread through the upper field of each plate."""
    for act,(a,b) in enumerate(zip(score.xbounds,score.xbounds[1:])):
        n=round((b-a)/1050)
        for j in range(n):
            x=a+(j+.41)*(b-a)/n
            group=510+act
            y=224+18*math.sin(j*1.8+act)
            width=(143,197,124,168,133,224)[act]
            line=bezier((x-width,y+26),(x-width*.37,y+64),
                        (x+width*.24,y-43),(x+width,y+22),17)
            lip=[(u,v+3+12*math.sin(math.pi*k/17)**2) for k,(u,v) in enumerate(line)]
            l.poly(line+lip[::-1],(14,11,14,14,13,11)[act],-3,-83,group)
            path(l,lip,1.1,17,-3,-82,group)
            for k in range(2,16,2):
                u,v=line[k]
                path(l,[(u,v+1),(u+5,lip[k][1]-1)],.8,18,-3,-81,group)
            if (j+act)%3==0:
                radial(l,x+width*.62,y+13,36+6*(j%4),act,'eclipse' if act==4 else 'ring')
    # Stages of emergence at the last turn are read across one continuous frame.
    x=score.xbounds[-1]-660
    cocoon(l,x,218,.86,5)
    for k,(dx,dy,scale) in enumerate(((83,-4,.18),(170,7,.31),(265,-3,.46))):
        moth(l,x+dx,218+dy,scale,5,k)
