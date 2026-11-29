#!/usr/bin/env python3
"""Optional independent physics replay using kholkink/gd-levelgen."""
import argparse
from pathlib import Path
import sys
from generate import END, NAME, SPEED, build, read_level


def check(repository, path):
    sys.path.insert(0, str(repository))
    from gdgen.sim.fast import FastSimulator
    from gdgen.sim.level import build_level

    _, header, objects, _ = read_level(path)
    level = build_level(header, objects)
    assert len(level.objects) == 114
    assert not level.dynamic_objects
    simulator = FastSimulator(level)
    route = simulator.find_path(goal_x=END, max_frontier=225, time_limit=30)
    assert route.passed, route.max_x
    print(f"Independent search reached {route.max_x:.3f} after {len(route.inputs)} ticks")
    windows = []
    for displacement in range(-32,33,2):
        presses = {round((x+displacement)/SPEED*240) for x in build().cues}
        state = simulator.initial_state()
        for tick in range(len(route.inputs)):
            state = simulator.step(state, tick in presses)
            if simulator.view(state)["dead"]:
                break
        view = simulator.view(state)
        if not view["dead"] and view["x"] >= END:
            windows.append(displacement)
    assert 0 in windows
    print("Successful uniform click offsets, ms:",
          ", ".join(f"{x/SPEED*1000:+.1f}" for x in windows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simulator_repository", type=Path)
    parser.add_argument("level", nargs="?", type=Path, default=Path(__file__).with_name(NAME+".gdlvl"))
    args = parser.parse_args()
    check(args.simulator_repository, args.level)
