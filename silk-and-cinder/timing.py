"""Shift complete held-input episodes in a saved witness and measure local survival."""
import json
from pathlib import Path
from gdgen.sim.fast import FastSimulator
from gdgen.sim.level import build_level
from engine import BASE,legacy
_,h,rows,_=legacy.read_level(BASE/'release'/'Silk and Cinder.gdlvl')
sim=FastSimulator(build_level(h,rows))
data=(BASE/'validation/inputs.bin').read_bytes()
# Sample three separated physical presses per mode. Ignore presses within 80 ms of a neighbour.
episodes=[]
start=None
for t,b in enumerate(data+b'\0'):
    if b and start is None: start=t
    if not b and start is not None:
        episodes.append((start,t));start=None
states=[]; state=sim.initial_state()
for held in data:
    states.append(state);state=sim.step(state,bool(held))
by={}
for i,(a,b) in enumerate(episodes[1:-1],1):
    if min(a-episodes[i-1][1],episodes[i+1][0]-b)<20:continue
    mode=sim.view(states[a])['mode']; by.setdefault(mode,[]).append((a,b))
results=[]
for mode,pool in by.items():
    for index in sorted(set(round((len(pool)-1)*f) for f in (.2,.5,.8))):
        a,b=pool[index];good=[]
        for shift in range(-18,19,3):
            state=states[a-19]
            for t in range(a-19,min(len(data),b+240)):
                held=a+shift<=t<b+shift if a-18<=t<b+18 else data[t]
                state=sim.step(state,bool(held))
                if sim.view(state)['dead']:break
            else:good.append(round(1000*shift/240,1))
        results.append(dict(mode=mode,time=round(a/240,3),surviving_offsets_ms=good))
(BASE/'validation/timing.json').write_text(json.dumps(results,indent=2))
print('Sampled',len(results),'episodes,',sum(len(r['surviving_offsets_ms'])<13 for r in results),'sensitive to a tested shift.')
