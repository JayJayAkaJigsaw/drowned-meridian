# Silk and Cinder
Recovered the 185 BPM Electric Butterfly score, six-mode layout, custom scene plates, structures, effect choreography, renderer and a cached physics witness. Six scenes follow the silk cycle from mulberry house to adult moth. Historical references are archived in the parent repository.

Resume here with Python 3. Run `python build.py`, validate the cached witness against the decorated export, inspect representative frames, then render the final previews and package the release. Native playtesting and a human star estimate remain outstanding.

Both level formats built with 39,519 objects. The saved 240 Hz input sequence cleared all six modes in full and low detail. Reproduce with PYTHONPATH pointing at the pinned gd-levelgen checkout and run python validate.py. Render and packaging are the remaining tasks.

Final refinement added ribbon canopies, staged emergence and moth wing scaling. Full and low-detail physics cleared the final geometry. Eighteen local timing probes and the final twelve full-resolution frames are available. Run the commands in README.md to rebuild and compare results. The outstanding external check is a human Geometry Dash 2.2 playtest and difficulty assessment.

Release assembled. Independent decoder check prompted removing an unsupported duration field on five sepia steps. Preview pixels are unaffected because the renderer omits postprocessing. The release ZIP includes the parent codec, source, validation and previews.
