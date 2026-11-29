# Silk and Cinder

A silk moth's life passes through six hand-scored scenes in 84 seconds. The opening glass panes become paper kites, loom reeds become lantern wires, and kiln embers give way to wing markings. The moth’s dark outline and cream eyespots return at several scales as the adult emerges.

**Play** — Import `release/Silk and Cinder.gmd` through GDShare, or open the companion .gdlvl with a compatible importer. Download **Electric Butterfly** by **t+pazolite**, Music Library ID **10008836**, through Geometry Dash. All artwork, effects and collision geometry are native objects. Preview footage is silent.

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

The cached 240 Hz simulation clears the exported collision course in normal and low detail. It uses 190 presses across six modes, with sustained flight control and a variable-height robot finale. Drowned Meridian used 48 intended cube jumps over 48 seconds and was human-rated about 2 stars. Input counts include the solver's control choices. In an additional test, nine of eighteen sampled presses caused a death within roughly a second when shifted by at least one tested amount up to 75 ms. The raw offset sets, input recording, per-mode times, object and trigger counts are in validation/. Target difficulty is Harder (6–7 stars). Actual difficulty, feel, native camera and shader behavior still need a human engine playtest; award quality remains an artistic goal.

The renderer reads the exported k4 data, resolves object colors, layers, affine transforms and group animation, and can sample a local GD texture atlas. The sheets and video approximate the camera and omit the player, native postprocessing and audio. Each scene has two 1920×1080 studies. After reviewing the first sheet I added tapered woven bands to vary the skyline, staged a cocoon-to-adult progression at the finish and gave the moths an animated wing fold.

## Reproduce

Run from silk-and-cinder, with Python 3.12. The parent generate.py supplies the original codec and drawing primitives. Pillow and NumPy support rendering; FFmpeg encodes video. Physics uses a C++ compiler and the vendored MIT-licensed gd-levelgen simulator at revision 9496709eadd22fc3a130f89043169c17da4d5b9c. The music analysis script documents its separate requirements and caches the recording locally.

```sh
python build.py
PYTHONPATH=tools/simulator python validate.py
PYTHONPATH=tools/simulator python timing.py
python render.py --video --fps 12 --atlas /path/to/GeometryDash/Resources
```

The score study and subdivision data are in music/. The source recording remains in the game's library.
