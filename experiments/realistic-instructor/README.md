# Realistic instructor test

Builds an original, computer-generated adult instructor and renders an
8-second Warrior II clip. This is an experiment, not part of an app.

**The movement is a draft.** A qualified yoga teacher has not reviewed it, so do
not use the clip to teach. See [Realistic video](../../docs/agents/realistic-video.md)
for what we learned.

No models or textures are stored here. The first step downloads them.

## Run it

You need [Blood](https://github.com/anomalyco/blood) v0.0.30 and
[Bloodshot](https://github.com/anomalyco/bloodshot) v0.1.2 source set up to build
films. On an Apple silicon Mac, Blood also needs Apple Clang 17 or newer, which
comes with Xcode. Tested only on macOS with an Apple M2 and 16 GB of memory.

From this folder:

```sh
blood test
blood run --release -- fetch assets assets.sha256
blood run --release -- build assets out
```

`fetch` downloads about 11 MB,
checks every file against `assets.sha256`, and keeps them in `assets`. The build takes
about a minute. It stops if the front knee holds more than 1.5° from its 101°
target, the feet slide, or the leggings poke through the top.

To check her shape quickly while sculpting, draw clay pictures of the body. This
takes a few seconds and needs no downloads:

```sh
mkdir -p clay
blood run --release -- clay clay
```

Then set `BLOODSHOT` to your Bloodshot source folder and render:

```sh
mkdir -p "$BLOODSHOT/target/openyoga"
cp out/* "$BLOODSHOT/target/openyoga/"
cp film/openyoga_instructor.blood "$BLOODSHOT/src/examples/flagship/"
cd "$BLOODSHOT"
./scripts/bloodshot build openyoga_instructor
./target/openyoga_instructor --stills target/openyoga/stills --at f0,f75,f135
./target/openyoga_instructor --render target/openyoga/warrior2.mp4
```

Check the stills before the full 1080p render, which took 87 minutes on an Apple
M2. Keep the computer awake: sleep pauses the render.
For a close-up of the face, create an empty file at
`target/openyoga/close`, and delete it afterwards.

## Files

| File | Purpose |
|---|---|
| `main.blood` | Commands, body shape, and face. Start here to change how she looks |
| `anatomy.blood` | Our own body: joints, bones, muscles, tendons, hands, and feet. Change her shape here |
| `solid.blood` | Solid shapes that blend together, used to sculpt the anatomy |
| `wrap.blood` | Wraps the anatomy in skin, softens it, and draws clay pictures |
| `graft.blood` | Joins our body to the head, and works out how skin follows each bone |
| `body.blood` | The `Body` type, and the borrowed head. The only file that reads MakeHuman |
| `clothes.blood` | Our own tank top and leggings |
| `cloth.blood` | How the clothes hang, fold, and crease as she moves, and their hems |
| `room.blood` | Our own oak floor, plaster wall, and yoga mat |
| `eyes.blood` | Our own eyeballs and painted iris |
| `skin.blood` | Our own skin: tone, blush, freckles, lips, nails, pores, and shine |
| `hair.blood` | Our own hair, eyebrows, and eyelashes |
| `warrior2.blood` | Movement, breathing, blinking, and timing |
| `mesh.blood`, `linear.blood` | Smoothing, cutting, file output, and maths |
| `fetch.blood`, `assets.sha256` | Download the assets and check they have not changed |
| `film/openyoga_instructor.blood` | Scene, materials, lights, and camera. Built by Bloodshot, not by this package |

The clothes and hair are adjusted for this body and pose. Check them again after
changing either.

## What is ours, and what we still borrow

| Part | Source |
|---|---|
| Body, skeleton, and bone weights below the neck | Made by our own code |
| Skin colour, clothes, eyes, brows, lashes, hair, movement, scene | Made by our own code |
| Head and face shape, and how the face follows its bones | MakeHuman, adjusted to our own face |
| Joint names and their order | MakeHuman |

No model, scan, or person was measured or traced for the body. Its sizes were
chosen by eye to follow ordinary adult anatomy. They have not been checked
against published measurements.

Her body is complete under her clothes, but plain like a shop mannequin, with no
intimate detail. Keep it that way, and always show her dressed.

Replace the borrowed head when we can make our own just as realistic.

## Asset records

Downloaded on 31 December 2026.

| Item | Creator | Source | Licence | Changes |
|---|---|---|---|---|
| Base mesh, skeleton, bone weights, and body shapes | MakeHuman | [MPFB](https://github.com/makehumancommunity/mpfb2) v2.0.18, commit `d0a32e5` | CC0 (its code is GPLv3, and we use none of it) | Combined into one body, smoothed, and cut at the neck. Only the head is shown |
| Expression shapes `faceunits01` | MakeHuman community | [Pack](https://files.makehumancommunity.org/functional/faceunits01.zip) | Listed as CC0 | Mixed into a slight smile, and used to shut her eyes |

The way body shapes are combined, and the table that closes the chest surface in
`body.blood`, follow [Anny](https://github.com/naver/anny) by NAVER, commit
`8f35dc2` (Apache-2.0). Anny itself is not used.

This code has no licence of its own until the project chooses one.
