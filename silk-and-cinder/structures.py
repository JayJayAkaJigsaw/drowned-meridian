"""Foreground set dressing and collision-aligned artwork for Silk and Cinder.

Coordinates are in editor units. The surface of the custom ground is y=0.
The underlying solid / hazard remains in its authored position when its
sprite is hidden. Every fragment of a moving skin inherits its source groups.
"""
import bisect
import math

INK, SHADOW, FABRIC, LILAC, ROSE, PEACH = 15, 16, 17, 18, 19, 20
MINT, CREAM, ICE, CHARCOAL, CORAL, GILT, WHITE = 21, 22, 23, 24, 25, 26, 27
PLANE = 3
EDGE = 5
ACCENTS = (MINT, ICE, LILAC, PEACH, CORAL, CREAM)
PORTALS = {12, 13, 47, 111, 660, 745}
PADS = {35, 67, 140, 1332}
ORBS = {36, 84, 141, 1022, 1333}
SAWS = {89:21.6}


def chain(level, points, width, color, z=PLANE, order=0, group=None):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        level.line(ax, ay, bx, by, width, color, z, order, group)


def transformed(points, x, y, angle=0):
    a = math.radians(-angle)
    cs, sn = math.cos(a), math.sin(a)
    return [(x+u*cs-v*sn, y+u*sn+v*cs) for u,v in points]


def leaf(level, x,y,w,h,tilt,color,vein,z=PLANE,order=0):
    path = [(-w*.5,0),(-w*.31,h*.35),(w*.10,h*.53),(w*.5,0),
            (w*.24,-h*.37),(-w*.18,-h*.44)]
    level.poly(transformed(path,x,y,tilt),color,z,order)
    vein_points = transformed([(-w*.48,0),(-w*.08,-h*.02),(w*.37,0)],x,y,tilt)
    chain(level,vein_points,1.15,vein,z,order+1)


def garden(level, l,r,n):
    """Curved herbarium vines in a dark glazed earthen trough."""
    mid = (l+r)/2
    width = r-l
    pts = [(l,-58),(l+width*.25,-30),(mid,-41),(l+width*.74,-67),(r,-41)]
    chain(level,pts,4.2,FABRIC,PLANE,0)
    for j, (a,b) in enumerate(zip(pts,pts[1:])):
        u,v = (a[0]+b[0])/2,(a[1]+b[1])/2
        for side in (-1,1):
            leaf(level,u+8,v+side*8,24+j*3,12,-side*(27+j*4),
                 MINT if (n+j)%5==0 and side==1 else SHADOW,FABRIC,PLANE,1)
    level.line(l+6,-74,r-5,-74,1.6,FABRIC,PLANE,0)
    for fraction in (.14,.55,.83):
        level.disc(l+width*fraction,-78,2,GILT,PLANE,0)


def sailcloth(level,l,r,n):
    """Two superimposed sail panels with basting and corner eyelets."""
    width = r-l
    bend = l+width*(.37 if n%2 else .62)
    level.poly([(l+1,-13),(r-1,-13),(r-1,-33),(bend,-72),(l+1,-43)],SHADOW,PLANE,-1)
    # Offset curved seams suggest depth without implying extra walkable edges.
    chain(level,[(l+2,-26),(bend-12,-52),(bend,-56),(r-2,-25)],2.6,FABRIC,PLANE,0)
    chain(level,[(l+3,-31),(bend,-64),(r-3,-31)],1.2,ICE,PLANE,1)
    for i in range(8):
        u=l+width*(i+.5)/8
        t=(u-l)/width
        y=-20-22*(1-abs(2*t-1))
        level.line(u,y,u+4,y-2.2,1.4,FABRIC,PLANE,0)
    for u in (l+9,r-9):
        level.disc(u,-19,6,GILT,PLANE,1)
        level.disc(u,-19,3,INK,PLANE,2)


def shuttle(level,l,r,n):
    """A heddle beam with alternately rising warp cords and short shuttle."""
    mid=(l+r)/2
    width=r-l
    level.rect(mid,-43,width-11,52,SHADOW,PLANE,-1)
    for i in range(9):
        u=l+(i+1)*width/10
        direction=1 if (n+i)%2 else -1
        level.line(u,-17,u+6*direction,-59,1.6,FABRIC,PLANE,0)
        level.ellipse(u+3*direction,-38,4,8,LILAC,PLANE,1)
        level.rect(u+3*direction,-38,1.2,3.2,INK,PLANE,2)
    skew=(-.18,.13,.02)[n%3]*width
    level.poly([(mid+skew-34,-58),(mid+skew-24,-52),(mid+skew+24,-52),
                (mid+skew+34,-58),(mid+skew+22,-62),(mid+skew-23,-62)],FABRIC,PLANE,2)
    level.ellipse(mid+skew,-57,32,2,GILT,PLANE,4)
    level.rect(mid,-69,width-6,4,FABRIC,PLANE,0)


def lattice(level,l,r,n):
    """Bentwood arcade fronts with a line of warm hanging paper tassels."""
    mid=(l+r)/2
    width=r-l
    for i in range(2):
        a=l+3+i*width/2
        b=l-3+(i+1)*width/2
        center=(a+b)/2
        points=[(a,-72),(a,-39),(a+9,-25),(center,-17),(b-9,-25),(b,-39),(b,-72)]
        chain(level,points,4,FABRIC,PLANE,1)
        chain(level,[(a+4,-68),(a+4,-40),(a+11,-29)],1.3,GILT,PLANE,2)
        level.line(center,-19,center,-32,1.5,FABRIC,PLANE,1)
        level.poly([(center,-30),(center+7,-39),(center,-49),(center-7,-39)],
                   PEACH if (n+i)%3==0 else ROSE,PLANE,3)
        level.line(center,-49,center,-58,1.3,FABRIC,PLANE,2)
    level.rect(mid,-74,width-5,3,SHADOW,PLANE,1)


def firebrick(level,l,r,n):
    """Segmental kiln arch cut into a staggered bank of refractory bricks."""
    width=r-l
    for row in range(2):
        for i in range(3):
            a=l+2+i*width/3
            b=a+width/3-4
            top=-18-row*21
            level.poly([(a,top),(b,top),(b-3,top-16),(a+2,top-16)],
                       SHADOW if (row+i+n)%3 else FABRIC,PLANE,0)
    mid=(l+r)/2 + width*(.1 if n%2 else -.1)
    arch=[(mid-31,-68),(mid-31,-49),(mid-23,-37),(mid-11,-32),
          (mid+11,-32),(mid+23,-37),(mid+31,-49),(mid+31,-68)]
    level.poly(arch,INK,PLANE,2)
    chain(level,arch,3,ROSE,PLANE,3)
    for i in range(5):
        u=mid+(i-2)*8
        level.line(u,-65,u+2,-44+3*math.cos(i),2.2,
                   CORAL if (i+n)%3==1 else FABRIC,PLANE,3)


def selvage(level,l,r,n):
    """A hammered-metal mounting holding two intersecting scallops of silk."""
    width=r-l
    for j in range(2):
        y=-26-j*11
        pts=[(l+width*i/12,y-(24+j*3)*math.sin(i*math.pi/12)) for i in range(13)]
        chain(level,pts,2.5 if j==0 else 1.4,FABRIC if j==0 else MINT,PLANE,0)
    mid=(l+r)/2
    leaf(level,mid-14,-45,31,11,-25,SHADOW,FABRIC,PLANE,1)
    leaf(level,mid+14,-45,31,11,25,SHADOW,FABRIC,PLANE,1)
    level.ellipse(mid,-49,5,15,GILT,PLANE,2)
    for u in (l+6,r-6):
        level.disc(u,-26,5.5,GILT,PLANE,3)


FAMILIES=(garden,sailcloth,shuttle,lattice,firebrick,selvage)


def ground(level,score):
    for act,(start,end) in enumerate(zip(score.xbounds,score.xbounds[1:])):
        start -= 960 if act==0 else 0
        end += 960 if act==5 else 0
        count=max(1,round((end-start)/210))
        for n in range(count):
            left=start+(end-start)*n/count
            right=start+(end-start)*(n+1)/count
            width=right-left
            mid=(left+right)/2
            # The opaque fill is segmented at the same joins as the decorative fascia.
            level.rect(mid,-176,width+.25,352,INK,PLANE,-10)
            level.rect(mid,-99,width+.25,31,CHARCOAL,PLANE,-9)
            level.rect(mid,-10,width+.25,11,SHADOW,PLANE,-6)
            level.rect(mid,-4.5,width+.25,4,FABRIC,PLANE,-4)
            level.rect(mid,-1.5,width+.25,3,CREAM,PLANE,-3)
            FAMILIES[act](level,left,right,n)
            strip=35+(n*11+act*9)%37
            level.rect(left+strip/2+6,-7,strip,1.5,ACCENTS[act],
                       PLANE,3,group=2700+act)
            level.line(right-2,-14,right-2,-75,2,FABRIC,PLANE,2)
            for depth in (18,69):
                level.disc(right-6,-depth,2.7,GILT,PLANE,3)
            # A thin decorated ceiling coincides with the engine roof in free-flight sections.
            if act in (1,3,4):
                level.rect(mid,325,width+.25,50,INK,PLANE,-6)
                level.rect(mid,301.5,width+.25,3,ACCENTS[act],PLANE,-4)
                level.rect(mid,308,width+.25,5,FABRIC,PLANE,-4)
                c=left+width*(.38+.16*(n%2))
                chain(level,[(left,324),(c,314),(right,324)],2.1,SHADOW,PLANE,-3)
                for u in (left+7,right-7):
                    level.line(u,313,u,332,1.7,GILT,PLANE,-2)


def plate(level,x,y,w,h,act,serial):
    """Flush cut metal and enamel skin, including undersides for inverted play."""
    left,right=x-w/2,x+w/2
    top,bottom=y+h/2,y-h/2
    accent=ACCENTS[act]
    count=max(1, math.ceil(w/164))
    for i in range(count):
        a=left+w*i/count
        b=left+w*(i+1)/count
        mid=(a+b)/2
        span=b-a
        level.rect(mid,y,span+.08,h,INK,PLANE,10)
        if span>10 and h>10:
            level.rect(mid,y,span-3,h-4,SHADOW,PLANE,11)
            # Hand-off from the structural rim to a different inlay at each station.
            inset=min(4,h*.12)
            low=bottom+inset
            high=top-inset
            if span>=23 and h>=17:
                if act==0:
                    chain(level,[(a+4,low+2),(mid,high-2),(b-4,low+2)],
                          2,FABRIC,PLANE,13)
                    level.ellipse(mid,high-3,5,3,GILT,PLANE,14)
                elif act==1:
                    for f in (.27,.55,.78):
                        u=a+span*f
                        level.line(u-2,low+1,u+2,high-1,1.7,FABRIC,PLANE,13)
                    level.line(a+4,high-1,b-4,low+1,1.5,ICE,PLANE,13)
                elif act==2:
                    length=min(9,span/5)
                    for f in (.23,.50,.77):
                        u=a+span*f
                        level.line(u-length/2,low,u+length/2,high,2,FABRIC,PLANE,13)
                    level.rect(mid,y,span-8,1.8,LILAC,PLANE,14)
                elif act==3:
                    # Bentwood struts with stamped octagonal joints.
                    for f in (.27,.74):
                        u=a+span*f
                        chain(level,[(u-4,low),(u-4,y),(u+3,high)],2.2,FABRIC,PLANE,13)
                        level.disc(u-4,y,3,GILT,PLANE,14)
                elif act==4:
                    level.rect(mid,y,span-9,(high-low)*.51,INK,PLANE,12)
                    for f in (.26,.43,.60,.77):
                        u=a+span*f
                        level.line(u-2,y-2.5,u+2,y+2.5,1.5,CORAL,PLANE,14)
                else:
                    chain(level,[(a+3,high-1),(mid,y-1),(b-3,high-1)],1.7,FABRIC,PLANE,13)
                    level.disc(mid,y,4.2,GILT,PLANE,14)
            if h>49 and span>=16:
                bands=max(1,round(h/43))
                for j in range(1,bands):
                    v=bottom+h*j/bands
                    level.rect(mid,v,span-4,2.3,FABRIC,PLANE,15)
                    for u in (a+4,b-4):
                        level.disc(u,v+3,2.4,GILT,PLANE,16)
        # Always retain a solid baseline under the colored, segmented inlay.
        level.rect(mid,top-min(1.2,h*.15),span,min(2.4,h*.30),CREAM,EDGE,0)
        level.rect(mid,bottom+min(.9,h*.10),span,min(1.8,h*.20),accent,EDGE,0)
        if span>=18 and h>9:
            level.rect(a+span*.29,top-4,span*.42,1.4,accent,PLANE,17)
            if i%2==serial%2 and span>56:
                level.rect(b-12,top-4.5,8,1.6,GILT,PLANE,17)
    side=min(1.8,w*.16)
    for u in (left+side*.5,right-side*.5):
        level.rect(u,y,side,h,FABRIC,PLANE,18)


def thorn(level,x,y,sx,sy,angle,act):
    """A double-faceted needle. The three visible extremities match the source spike."""
    def path(points):
        return transformed([(a*sx,b*sy) for a,b in points],x,y,angle)
    level.poly(path([(-15,-15),(0,15),(15,-15)]),INK,EDGE,4)
    level.poly(path([(-14,-14),(0,14),(-2,-11)]),CORAL,EDGE,5)
    level.poly(path([(0,14),(13,-14),(-2,-11)]),SHADOW,EDGE,5)
    level.poly(path([(-3,-9),(0,10),(3,-9),(0,-6)]),PEACH,EDGE,6)
    border=path([(-14.5,-14.5),(0,14.7),(14.5,-14.5)])
    chain(level,border,max(.75,min(abs(sx),abs(sy))*1.6),CREAM,EDGE,7)
    chain(level,path([(-12,-13),(12,-13)]),1.9,CORAL,EDGE,7)


def bobbin(level,x,y,r,act):
    """Twelve-tooth thread cutter with a stable outer warning ring and native-size centre."""
    count=12 if r>20 else 9
    level.disc(x,y,r*1.94,CORAL,EDGE,3)
    level.disc(x,y,r*1.81,INK,EDGE,4)
    def point(a,d):
        return x+math.cos(a)*d*r,y+math.sin(a)*d*r
    for j in range(count):
        a=j*math.tau/count
        level.poly([point(a-.19,.71),point(a-.06,1.0),point(a+.19,.88),point(a+.21,.72)],
                   CREAM if j%3==0 else PEACH,EDGE,5)
    level.disc(x,y,r*1.41,SHADOW,EDGE,6)
    level.disc(x,y,r*1.22,INK,EDGE,7)
    for j in range(4):
        angle=j*math.pi/2
        chain(level,[point(angle,.13),point(angle+.47,.46),point(angle+.63,.55)],
              max(1.2,r*.076),FABRIC,EDGE,9)
    level.disc(x,y,r*.53,GILT,EDGE,10)
    level.disc(x,y,r*.32,INK,EDGE,11)
    level.disc(x,y,r*.13,CREAM,EDGE,12)


def ring_mount(level,x,y,scale,oid):
    color={36:GILT,84:ICE,141:ROSE,1022:MINT,1333:CORAL}.get(oid,CREAM)
    r=23*scale
    for side in (-1,1):
        # Two separated crescents leave the native orb open to direct recognition.
        angles=[side*math.pi/2+off for off in (-.53,-.32,0,.32,.53)]
        pts=[(x+r*math.cos(a),y+r*math.sin(a)) for a in angles]
        chain(level,pts,1.6,INK,PLANE,6)
        for u,v in (pts[0],pts[-1]):
            level.disc(u,v,2.8,color,PLANE,7)
        u,v=pts[2]
        level.disc(u,v,3.5,color,PLANE,7)


def pad_mount(level,x,y,scale,angle,act):
    w=18*scale
    for side in (-1,1):
        pts=transformed([(side*w,2),(side*(w+3),6),(side*(w+8),6)],x,y,angle)
        chain(level,pts,2,GILT,PLANE,7)
        (u,v),=transformed([(side*(w+8),6)],x,y,angle)
        level.disc(u,v,3.5,ACCENTS[act],PLANE,8)


def aperture(level,x,y,act,mode):
    """Machined split frame for mode gates with an unobstructed approach."""
    accent=ACCENTS[act]
    for side in (-1,1):
        side_x=x+side*35
        level.line(side_x,y-49,side_x,y+49,3.3,SHADOW,PLANE,7)
        for vertical in (-1,1):
            points=[(x+side*34,y+vertical*37),(x+side*34,y+vertical*49),
                    (x+side*20,y+vertical*62),(x+side*6,y+vertical*62)]
            chain(level,points,4,FABRIC,PLANE,8)
            chain(level,points[1:],1.6,accent,PLANE,9)
            level.disc(points[1][0],points[1][1],4,GILT,PLANE,10)
    # An original pictogram on the lintel previews the control change.
    cap_y=y+70
    level.rect(x,cap_y,34,12,INK,PLANE,10)
    if mode==13:
        chain(level,[(x-10,cap_y-2),(x-3,cap_y-2),(x+5,cap_y+3),(x+10,cap_y+3)],1.8,accent,PLANE,11)
    elif mode==47:
        level.line(x-10,cap_y-3,x+10,cap_y-3,1,accent,PLANE,11)
        for u,v in ((x-6,cap_y-1),(x+6,cap_y+2)):
            level.disc(u,v,4.2,accent,PLANE,11)
    elif mode==111:
        for j in range(3):
            u=x-8+8*j
            chain(level,[(u-2,cap_y-2),(u,cap_y+2),(u+2,cap_y-2)],1.2,accent,PLANE,11)
    elif mode==660:
        chain(level,[(x-10,cap_y-2),(x-5,cap_y+3),(x,cap_y-2),(x+5,cap_y+3),(x+10,cap_y-2)],1.7,accent,PLANE,11)
    else:
        level.rect(x,cap_y,5.8,5.8,accent,PLANE,11,angle=45)


def build(level,score):
    raw=list(level.objects)
    ground(level,score)
    for serial,obj in enumerate(raw):
        oid=int(obj[1])
        if oid not in {1,8,*SAWS,*PORTALS,*PADS,*ORBS} or obj.get(121) in (1,"1"):
            continue
        x,y=float(obj[2]),float(obj[3])
        scale=float(obj.get(32,1))
        sx=float(obj.get(128,scale))
        sy=float(obj.get(129,scale))
        angle=float(obj.get(6,0))
        act=max(0,min(5,bisect.bisect_right(score.xbounds,x+2)-1))
        start_index=len(level.objects)
        if oid==1:
            obj[135]=1
            plate(level,x,y,abs(sx)*30,abs(sy)*30,act,serial)
        elif oid==8:
            obj[135]=1
            thorn(level,x,y,sx*(-1 if obj.get(4) else 1),sy*(-1 if obj.get(5) else 1),angle,act)
        elif oid in SAWS:
            obj[135]=1
            bobbin(level,x,y,SAWS[oid]*scale,act)
        elif oid in ORBS:
            ring_mount(level,x,y,scale,oid)
        elif oid in PADS:
            pad_mount(level,x,y,scale,angle,act)
        else:
            aperture(level,x,y,act,oid)
        groups=obj.get(57)
        for skin in level.objects[start_index:]:
            if groups:
                skin[57]=groups
            if oid==1 and skin.get(25) in (13,14,15,16,17):
                skin[103]=1
