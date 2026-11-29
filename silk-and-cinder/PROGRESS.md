# Silk and Cinder

The overhaul is built, rendered and packaged. The original release is preserved under the silk-and-cinder-v1 tag. The revised score uses Metamorphosis by Intersonic Sound at 79.070 s, with six game modes across 84.7 seconds. The final scene pass connected the windows into an arcade and added glass vaults, pylons and chimney-aligned smoke.

Both exports, the complete 240 Hz replay, low-detail replay, group/colour audit, ground seams, reference wrappers and independent object-schema check passed. The report is README.md. The renderer approximates the camera and omits the player and three shader controls. The outstanding external milestone is an in-game GDShare import and human playtest for feel, frame rate, music and difficulty.

To resume, enter silk-and-cinder and run the reproduction commands in README.md. After editing collisions regenerate validation/inputs.bin with python validation/find_route.py. Use music/analyze.py only when changing the recording. Build previews from the exported data and retain both formats in release.
