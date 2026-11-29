"""Generate a 240 Hz completion witness from the playfield."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root/'tools/simulator')]
from engine import Score, Level
import gameplay
from gdgen.sim.fast import FastSimulator
from gdgen.sim.level import build_level
score, level = Score(), Level()
gameplay.build(level, score)
rows = [{str(k): str(v) for k,v in o.items()} for o in level.objects]
sim = FastSimulator(build_level({}, rows))
result = sim.find_path(goal_x=score.x(score.end), max_ticks=21600, input_period=14,
                       max_frontier=350, time_limit=160)
print('clear',result.passed,'furthest x',result.max_x, flush=True)
if not result.passed:
    sys.exit(1)
(root/'validation/inputs.bin').write_bytes(bytes(result.inputs))
