# Silk and Cinder

A silk moth's life passes through six hand-scored scenes in 84.7 seconds. The opening glass panes become paper kites, loom reeds become lantern wires, and kiln embers give way to wing markings. The moth’s dark outline and cream eyespots return at several scales as the adult emerges.

**Play** — Import `release/Silk and Cinder.gmd` through GDShare, or open the companion .gdlvl with a compatible importer. Download **Metamorphosis** by **Intersonic Sound**, Music Library ID **10003271** (song offset **79.070 s**), through Geometry Dash. All artwork, effects and collision geometry are native objects. Preview footage is silent.

| Scene | Mode | Composition and play |
|---|---|---|
| Mulberry House | Cube | Cabinet glass, serrated foliage and segmented silkworms surround timed ring and pad phrases. |
| Kite Orchard | Ship | Pastel paper kites rock above terraced roofs. Gliding through high and low openings changes the player's relationship to the skyline. |
| Spinning Room | Ball | Turning spindles and crossed warp threads frame floor-to-ceiling gravity changes. |
| Lantern Walk | UFO | Folded lanterns hang at different heights above a covered bridge. Taps guide the player between columns and suspended hazards. |
| Cinder Flight | Wave | Brick kilns and smoke turn the sky to plum. Stepped openings accent the diagonals. |
| First Light | Robot | Variable-height jumps, a moving deck and ring clusters recall the opening. A sequence of increasingly large moths closes the final phrase. |

The horizon, architecture, paper ornaments and foreground each occupy a separate drawing depth. Every palette has the same functional roles, including dark structural ink, warm cream paper, coral hazard edges and a restrained gilt accent. The eighteen swatches for each scene are in engine.py. Short color fades carry those roles across transitions. Independent moving banks, pivoted instruments, folding moth drawings, particles, camera zoom and background shader cues follow the score. Ground treatment changes from conservatory beds through sailcloth, shuttle supports, lattice, brick and woven selvage.

DJade's original uses 94 color channels and 1,064 Move triggers. Its opening alone assembles thousands of colored top-middle pieces and inner squares into larger forms. In the central section, groups move a tile over a quarter-second in opposing directions. The new design takes the idea of one picture moving in several coordinated pieces into the lanterns, spindles and moths. The source inventory, palette and timeline are in the historical Reference Audit.json at the repository root.

## Verification and difficulty

The export contains 53,001 native objects. Its 240 Hz completion recording clears all six modes in 84.708 seconds in both normal and low detail. The solver used 235 presses. Ten of eighteen sampled inputs had at least one tested timing shift of up to 75 ms that caused a collision. This is a feasibility check. The intended difficulty is Harder, and a native playtest is still needed to judge fairness, difficulty, camera behavior, shader rendering and frame rate.

Both formats carry identical compressed level data. Their wrappers match the corresponding Drowned Meridian exports. The audit checks group targets, color channels, ground interval coverage and the three moving collider assemblies. There are no spawn chains. The official Music Library catalog identifies the artist and track, and the CDN recording matches the catalog byte count. The selected passage moves from a quiet break at the glasshouse into a sustained rhythmic middle and a decaying finale. The 85 BPM pulse is charted at double time. Clerestory lighting uses measured attacks in alternate bars.

The overhaul replaces paired ship gates with alternating open banks and bobbins, reshapes the ball, UFO and wave phrases, and adds stepped takeoffs for cube and robot. Brass trestles carry the machinery, suspension arms hold the cocoons, and connected window bays run behind the playfield. The camera can travel 960 editor units beyond either endpoint before the custom ground stops. The twelve stills and silent motion study are export-derived approximations with no player or native shaders. A Geometry Dash 2.2 client was unavailable for a live GDShare import or playtest.

## Reproduce

Run from silk-and-cinder, with Python 3.12. The parent generate.py supplies the original codec and drawing primitives. Pillow and NumPy support rendering; FFmpeg encodes video. Physics uses a C++ compiler and the vendored MIT-licensed gd-levelgen simulator at revision 9496709eadd22fc3a130f89043169c17da4d5b9c. The music analysis script documents its separate requirements and caches the recording locally.

```sh
python build.py
PYTHONPATH=tools/simulator python validate.py
PYTHONPATH=tools/simulator python timing.py
python validation/audit.py
python render.py --video --fps 12 --atlas /path/to/GeometryDash/Resources
```

The score study and subdivision data are in music/. The source recording remains in the game's library.
