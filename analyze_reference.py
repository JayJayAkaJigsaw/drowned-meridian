#!/usr/bin/env python3
"""Produce a reproducible read-only audit of the two Stranger Things uploads."""
import argparse
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
from generate import pairs, read_level

SPEED = {200:251.16, 201:311.58, 202:387.42, 203:468, 1334:576}
PORTALS = {12:"cube",13:"ship",47:"ball",111:"UFO",660:"wave",745:"robot",
           1331:"spider",10:"gravity down",11:"gravity up",99:"mini",
           101:"normal size",286:"dual",287:"single",747:"teleport",749:"teleport exit"}
TRIGGERS = {29:"legacy BG",30:"legacy ground",104:"legacy object",221:"legacy color 1",
            899:"Color",901:"Move",1006:"Pulse",1007:"Alpha",1049:"Toggle",
            1268:"Spawn",1346:"Rotate",1347:"Follow",1520:"Shake",1585:"Animate",
            1595:"Touch",1611:"Count",1612:"Hide",1613:"Show",1616:"Stop",
            1811:"Instant Count",1812:"On Death",1814:"Follow Y",1815:"Collision",
            1817:"Pickup",1818:"BG Effect On",1819:"BG Effect Off"}

def inspect(export, decoded):
    metadata, header, objects, raw = read_level(export)
    metadata.pop("k4")
    counts = Counter(int(o["1"]) for o in objects)
    order = sorted(objects, key=lambda o: float(o["2"]))
    changes = [(float(o["2"]),SPEED[int(o["1"])]) for o in order
               if int(o["1"]) in SPEED and o.get("13") == "1"]
    def time_at(x):
        t, prev, speed = 0, 0, SPEED[(201,200,202,203,1334)[int(header.get("kA4",0))]]
        for bx, rate in changes:
            if bx > x:
                break
            t += (bx-prev)/speed
            prev, speed = bx, rate
        return round(t+(x-prev)/speed,3)
    buckets = []
    for left in range(0, 24000, 3000):
        items = [o for o in order if left <= float(o["2"]) < left+3000]
        triggers = Counter(TRIGGERS[int(o["1"])] for o in items if int(o["1"]) in TRIGGERS)
        if items:
            buckets.append({"x":left,"seconds":time_at(left),"objects":len(items),
                            "dominant_ids":Counter(o["1"] for o in items).most_common(6),
                            "effects":triggers})
    colors = [pairs(c,"_") for c in header.pop("kS38").strip("|").split("|") if c]
    return {
        "sha256": {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (export,decoded)},
        "text_matches_export": "".join(decoded.read_text().split()) == raw,
        "metadata":metadata, "start":header,
        "object_count":len(objects), "unique_ids":len(counts),
        "x_range":[float(order[0]["2"]),float(order[-1]["2"])],
        "y_range":[min(float(o["3"]) for o in order),max(float(o["3"]) for o in order)],
        "last_object_seconds":time_at(float(order[-1]["2"])),
        "counts":dict(counts.most_common()),
        "channels":len(colors),
        "group_ids":len({g for o in objects for g in o.get("57","").split(".") if g}),
        "initial_palette":{c["6"]:{"rgb":[int(c.get(k,0)) for k in ("1","2","3")],
                                     "copy":c.get("9"),"alpha":c.get("7")} for c in colors},
        "effects":{name:counts[i] for i,name in TRIGGERS.items() if counts[i]},
        "effect_activation":{name:dict(Counter(
            "spawn" if o.get("62") == "1" else "touch" if o.get("11") == "1" else "x"
            for o in objects if o["1"] == str(i))) for i,name in TRIGGERS.items() if counts[i]},
        "moves_lock_x":sum(o["1"] == "901" and o.get("58") == "1" for o in objects),
        "timeline":[{"id":o["1"],"kind":PORTALS.get(int(o["1"]),SPEED.get(int(o["1"]))),
                     "x":float(o["2"]),"y":float(o["3"]),"sec":time_at(float(o["2"])),
                     "checked":o.get("13") == "1"} for o in order
                    if int(o["1"]) in PORTALS or int(o["1"]) in SPEED],
        "text":[[float(o["2"]),base64.urlsafe_b64decode(o["31"]+"===").decode("utf-8","replace")]
                for o in order if o["1"] == "914" and o.get("31")],
        "bg_changes":[[float(o["2"]),time_at(float(o["2"])),
                       [int(o.get(k,0)) for k in ("7","8","9")],o.get("50")]
                      for o in order if o["1"] == "899" and o.get("23") == "1000"],
        "by_section":buckets,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export",type=Path)
    parser.add_argument("decoded",type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.export,args.decoded),indent=2))
