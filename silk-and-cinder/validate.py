"""Replay the saved input sequence against the exported objects at 240 Hz."""
import collections,json,sys
from engine import BASE,Score,legacy
from gdgen.sim.fast import FastSimulator
from gdgen.sim.level import build_level
from xml.etree import ElementTree as ET
score=Score()
file=BASE/'release'/'Silk and Cinder.gdlvl'
fields,h,objects,raw=legacy.read_level(file)
assert len(objects)==int(fields['k48']) and int(fields['k45'])==score.song
assert ET.parse(file.with_suffix('.gmd')).getroot()[0][1].findall('s')[2].text == fields['k4']
ids=collections.Counter(int(o['1']) for o in objects)
assert 1933 not in ids and ids[3600]==1
inputs=(BASE/'validation/inputs.bin').read_bytes()
def replay(rows):
    sim=FastSimulator(build_level(h,rows)); state=sim.initial_state()
    modes=collections.Counter(); presses=collections.Counter();previous=False
    for held in inputs:
        state=sim.step(state,bool(held));v=sim.view(state)
        assert not v['dead'], (v['time'],v['x'],v['killer'])
        modes[v['mode']]+=1
        if held and not previous: presses[v['mode']]+=1
        previous=held
    assert v['x']>=score.x(score.end)-2 and len(modes)==6
    return {'duration':round(v['time'],3),'end_x':round(v['x'],2),'presses':presses,'mode_seconds':{k:round(n/240,3) for k,n in modes.items()}}
result=replay(objects)
assert replay([o for o in objects if o.get('103')!='1'])==result
result.update(objects=len(objects),object_ids=ids,high_detail=sum(o.get('103')=='1' for o in objects),ldm_replay='passed')
(BASE/'validation/results.json').write_text(json.dumps(result,indent=2))
print(result['mode_seconds'],result['presses'])
