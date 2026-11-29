"""Check exported group/colour references, skins, timebase and known-good wrappers."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from engine import Score, Level, legacy
import gameplay, structures
sc=Score()
path=root/'release/Silk and Cinder.gdlvl'
meta,h,objs,_=legacy.read_level(path)
ref=legacy.read_level(root.parent/'Drowned Meridian.gdlvl')[0]
assert set(ref)<=set(meta) and float(h['kA13'])==sc.offset
def wrapper(p):
    top=ET.parse(p).getroot()
    assert top[0][0].text=='root'
    inner=top[0][1]
    return dict((k.text,(v.tag,v.text)) for k,v in zip(inner[::2],inner[1::2]))
src=wrapper(path.with_suffix('.gmd')); baseline=wrapper(root.parent/'Drowned Meridian.gmd')
assert all(src[k][0]==v[0] for k,v in baseline.items()) and src['k4'][1]==meta['k4']
groups={g for o in objs for g in o.get('57','').split('.') if g}
channels={dict(zip(c.split('_')[::2],c.split('_')[1::2]))['6'] for c in h['kS38'].strip('|').split('|')}
for o in objs:
    for k in ('21','22','23'):
        if k in o: assert o[k] in channels,(k,o[k])
    if o['1'] in ('901','1007','1346','2067'):
        assert o['51'] in groups
        if '71' in o: assert o['71'] in groups
    if o['1']=='1006': assert o['51'] in channels
assert not any(o['1']=='1268' for o in objs)
raw=Level(); gameplay.build(raw,sc)
moving=[o for o in raw.objects if 57 in o and o[1] in (1,89)]
for o in moving:
    test=Level(); test.objects=[o.copy()]; structures.build(test,sc)
    skins=[i for i in test.objects[1:] if i.get(57)==o[57]]
    assert len(skins)>3
    assert all(i.get(121)==1 for i in skins)
# Top ground segments form an overlapping interval chain including camera overscan.
tiles=sorted((float(o['2']),float(o['128'])*30) for o in objs if o['1']=='211' and o['3']=='-1.5' and o.get('25')=='-3')
assert tiles
left=tiles[0][0]-tiles[0][1]/2
right=left
for x,w in tiles:
    assert x-w/2<=right+.02
    right=max(right,x+w/2)
assert left<-950 and right>sc.x(sc.end)+950
print(f'{len(groups)} groups; {len(channels)} channels; {len(moving)} group-linked colliders; ground {left:.1f} to {right:.1f}; both wrapper checks passed')
