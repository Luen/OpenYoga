# Blender instructor test

Builds the same 8-second Warrior II clip as the
[Bloodshot test](../realistic-instructor/README.md), but from scratch in Blender,
so the two can be compared. This is an experiment, not part of an app.

**The movement is a draft.** A qualified yoga teacher has not reviewed it, so do
not use the clip to teach. See [Realistic video](../../docs/agents/realistic-video.md)
for what we learned.

## Why this is in Python

Blender can only be scripted in Python. This is an exception to the project's
Blood-only rule, approved by the maintainer for this experiment.

**Check before choosing a project licence:** [Blender's FAQ](https://www.blender.org/support/faq/)
says that published scripts which use its Python API must have a licence compatible
with the GPL. Videos and images made with Blender belong to whoever makes them.

## Run it

You need [Blender](https://www.blender.org/) 5.3, FFmpeg, and Blood v0.0.30 to
download the open body data. Tested only on macOS with an Apple M2 and 16 GB of
memory.

From this folder:

```sh
(cd ../realistic-instructor && blood run --release -- fetch assets assets.sha256)
blender -b --factory-startup --python-exit-code 1 -P film.py -- ../realistic-instructor/assets out
```

The build takes about 90 seconds and writes `out/scene.blend`, which also opens in
Blender. It stops if the front knee holds more than 1.5° from its 101° target or
her feet slide.

Check a still before rendering everything. `-f` takes frame numbers from 0 to 239:

```sh
blender -b out/scene.blend -o out/still_#### -f 75,135 -- --cycles-device METAL
```

Then render the frames, which takes one to two hours, and join them:

```sh
blender -b out/scene.blend -o out/frames/#### -a -- --cycles-device METAL
ffmpeg -framerate 30 -i out/frames/%04d.png -vf "noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -crf 16 -movflags +faststart out/warrior2.mp4
```

The `noise` filter adds a little film grain. On a computer without an Apple GPU,
replace `METAL` with `OPTIX`, `CUDA`, `HIP`, or `CPU`.

If the render stops, turn off **Overwrite** in Blender's output settings and run it
again to carry on from the last finished frame.

## Known problems

- The front of her top slips under the leggings, leaving small flaps at the sides.
- There are no automated tests beyond the knee and foot checks in the build.

## Files

| File | Purpose |
|---|---|
| `film.py` | Builds the scene. Start here |
| `body.py` | Her shape and skeleton. The only file that knows about MakeHuman |
| `movement.py` | Pose, timing, breathing, blinking, and the skeleton's animation |
| `clothes.py` | Cuts the clothes, and simulates how the top hangs |
| `hair.py` | Hair, eyebrows, and eyelashes |
| `looks.py` | Skin, eyes, fabric, hair, wood, and mat materials |
| `room.py` | Studio, daylight, cameras, and render settings |

## What is ours, and what we still borrow

Her clothes, skin, eyes, brows, lashes, hair, movement, and studio are made by this
code. No image files are used.

Her body shape, skeleton, and bone weights are MakeHuman's, with the settings the
Bloodshot test used at the time. That test has since made its own body below the
neck, and this one has not. Both download the same files, so the
[asset records](../realistic-instructor/README.md#asset-records) there cover both. Here,
the files are combined into one body, smoothed, and closed at the chest. The table that closes the chest surface in `body.py` comes from
[Anny](https://github.com/naver/anny) by NAVER, commit `8f35dc2` (Apache-2.0).

This code has no licence of its own until the project chooses one.
