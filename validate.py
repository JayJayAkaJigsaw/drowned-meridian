#!/usr/bin/env python3
"""Audit the export and estimate cube click windows with a fixed-step model."""
import argparse
from collections import Counter
from itertools import groupby
from pathlib import Path
from generate import (
    BEAT, BLOCK, COLOR, DISC, END, END_TRIGGER, MOVE, PANEL, PIXEL, PULSE,
    SONG_OFFSET, SPEED, SPIKE, TEXT, ZOOM, build, pairs, read_level,
)

TICK = 1/240
# Nominal ~0.39 s jump and ~59 units of height plus two sensitivity cases.
PHYSICS = ((604,3105), (580,3220), (628,2990))


def simulate(start, stop, click, surface, blocks, spikes, physics):
    velocity, gravity = physics
    x, bottom, vy = start, surface, 0
    touching = True
    clicks = iter(click if isinstance(click, list) else [click])
    next_click = next(clicks, float("inf"))
    tick_x = SPEED*TICK
    while x < stop:
        prior_x, prior_bottom = x, bottom
        x += tick_x
        if prior_x <= next_click < x:
            if not touching:
                return False
            vy = velocity
            touching = False
            next_click = next(clicks, float("inf"))
        if not touching:
            bottom += vy*TICK
            vy -= gravity*TICK
        touching = False
        ground = 0
        for left, right, top in blocks:
            if x+10 <= left or x-10 >= right:
                continue
            if prior_bottom >= top-.001 and bottom <= top:
                ground = max(top, ground)
            elif bottom < top-.001:
                return False
        if bottom <= ground:
            touching = True
            bottom, vy = ground, 0
        for sx, sy in spikes:
            # A generous triangular hitbox, tested against the nearest edge of the cube.
            dx = max(0, abs(sx-x)-10)
            if dx < 13.5 and sy+29*(1-dx/13.5) > bottom+2 and sy < bottom+28:
                return False
    return True


def windows(cues, blocks, spikes, physics):
    results = []
    for i, x in enumerate(cues):
        start, stop = x-90, x+135
        surface = 0
        if i:
            start = max(start, cues[i-1]+140)
            for left,right,top in blocks:
                if left+20 < start < right-15:
                    surface = top
        local_blocks = [b for b in blocks if b[0] < stop+12 and b[1] > start-12]
        local_spikes = [s for s in spikes if start-24 < s[0] < stop+24]
        offsets = [d for d in range(-68, 75, 2)
                   if x+d >= start and simulate(start, stop, x+d, surface, local_blocks, local_spikes, physics)]
        intervals = [list(g) for _,g in groupby(offsets, key=lambda d, it=iter(range(len(offsets))): d-2*next(it))]
        results.append(set(max(intervals,key=len,default=[])))
    return results


def audit(path):
    fields, header, objects, raw = read_level(path)
    ids = Counter(int(o["1"]) for o in objects)
    colors = {int(pairs(c, "_")["6"]) for c in header["kS38"].split("|")}
    assert int(fields["k48"]) == len(objects)
    assert ids.keys() == {BLOCK, SPIKE, PANEL, PIXEL, DISC, TEXT, MOVE, COLOR, PULSE, ZOOM, END_TRIGGER}
    assert ids[END_TRIGGER] == 1
    assert fields["k8"] == fields["k45"] == header["kA1"] == "0"
    assert float(header["kA13"]) == SONG_OFFSET and header["kA4"] == "0"
    coords = [(int(o["1"]), float(o["2"]), float(o["3"])) for o in objects]
    assert all(-65 < y < 500 and 0 <= x <= END+.001 for _,x,y in coords)
    occupied_groups = {o["57"] for o in objects if "57" in o}
    for o in objects:
        oid = int(o["1"])
        if oid in (PANEL, PIXEL, DISC):
            assert o["121"] == "1"
        for key in ("21", "22", "23"):
            if key in o:
                assert int(o[key]) in colors
        if oid == MOVE:
            assert o["51"] in occupied_groups
        if oid == PULSE:
            assert int(o["51"]) in colors
    assert len({tuple(sorted(o.items())) for o in objects}) == len(objects)
    solid_tiles = sorted((x-15, x+15, y+15) for i,x,y in coords if i == BLOCK)
    blocks = []
    for a,b,h in solid_tiles:
        if blocks and abs(blocks[-1][1]-a) < .002 and blocks[-1][2] == h:
            blocks[-1] = (blocks[-1][0], b, h)
        else:
            blocks.append((a,b,h))
    spikes = [(x,y-15) for i,x,y in coords if i == SPIKE]
    cues = build().cues
    variants = [windows(cues, blocks, spikes, physics) for physics in PHYSICS]
    shared = [set.intersection(*w) for w in zip(*variants)]
    assert all(shared), [(i,round(cues[i],1)) for i,w in enumerate(shared) if not w]
    presses = [x + (min(w)+max(w))/2 for x,w in zip(cues,shared)]
    full = [simulate(0, END, presses, 0, blocks, spikes, p) for p in PHYSICS]
    assert all(full), full
    timing = [(min(w)-max(w))/-SPEED*1000 for w in shared]
    assert all(t >= 65 for t in timing)
    assert all(abs(x/SPEED/BEAT*2-round(x/SPEED/BEAT*2)) < .00001 for x in cues)
    peak = max(sum(n <= x < n+480 for _,x,_ in coords) for n in range(0,int(END),60))
    print(f"{fields['k2']} | {len(objects):,} objects | {len(raw):,} decoded characters")
    print(f"Object counts: {dict(sorted(ids.items()))}")
    print(f"{len(cues)} modeled timing windows, {min(timing):.1f}–{max(timing):.1f} ms shared across variants")
    print(f"{sum(full)}/{len(full)} continuous runs | maximum {peak} objects in a sampled 480-unit window")
    print("Beat alignment and structural assertions passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", nargs="?", type=Path, default=Path(__file__).with_name("Drowned Meridian.gdlvl"))
    args = parser.parse_args()
    audit(args.level)
