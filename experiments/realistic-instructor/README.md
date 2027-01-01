# Realistic instructor test

Builds an original, computer-generated adult instructor and renders an
8-second Warrior II clip. This is an experiment, not part of an app.

**The movement is a draft.** A qualified yoga teacher has not reviewed it, so do
not use the clip to teach. See [Realistic video](../../docs/agents/realistic-video.md)
for what we learned.

No models or textures are stored here. The first step downloads them.

## Run it

You need [Blood](https://github.com/anomalyco/blood) v0.0.29 and
[Bloodshot](https://github.com/anomalyco/bloodshot) v0.1.2 source set up to build
films. Tested only on macOS with an Apple M2 and 16 GB of memory.

From this folder:

```sh
blood test
blood run --release -- fetch assets assets.sha256
blood run --release -- build assets out
```

`fetch` downloads about 115 MB,
checks every file against `assets.sha256`, and keeps about 15 MB. The build takes
a few seconds, and stops if the front knee misses its 101° target or the feet
slide.

Then set `BLOODSHOT` to your Bloodshot source folder and render:

```sh
mkdir -p "$BLOODSHOT/target/openyoga"
cp out/* "$BLOODSHOT/target/openyoga/"
cp film/openyoga_instructor.blood "$BLOODSHOT/src/examples/flagship/"
cd "$BLOODSHOT"
./scripts/bloodshot build openyoga_instructor
BLOODSHOT_SPP=16 ./target/openyoga_instructor --stills target/openyoga/stills --at f0,f75,f135
BLOODSHOT_SPP=16 ./target/openyoga_instructor --render target/openyoga/warrior2.mp4
```

Check the stills before the full render, which takes about 10 minutes or more.
For a close-up of the face, create an empty file at
`target/openyoga/close`, and delete it afterwards.

## Files

| File | Purpose |
|---|---|
| `main.blood` | Commands, body shape, and face. Start here to change how she looks |
| `body.blood` | Body, skeleton, and bone weights. The only file that knows about MakeHuman |
| `clothes.blood` | Our own tank top and leggings |
| `eyes.blood` | Our own eyeballs and painted iris |
| `hair.blood` | Our own hair, eyebrows, and eyelashes |
| `warrior2.blood` | Movement and timing |
| `mesh.blood`, `linear.blood` | Smoothing, cutting, file output, and maths |
| `fetch.blood`, `assets.sha256` | Download the assets and check they have not changed |
| `film/openyoga_instructor.blood` | Scene, materials, lights, and camera. Built by Bloodshot, not by this package |

The clothes and hair are adjusted for this body and pose. Check them again after
changing either.

## What is ours, and what we still borrow

| Part | Source |
|---|---|
| Clothes, eyes, brows, lashes, hair, movement, scene | Made by our own code |
| Body shape, skeleton, and bone weights | MakeHuman, adjusted to our own proportions and face |
| Skin texture | MakeHuman community |

Replace the borrowed parts when we can make our own just as realistic. A new body
only needs to fill in the `Body` type in `body.blood`.

## Asset records

Downloaded on 31 December 2026.

| Item | Creator | Source | Licence | Changes |
|---|---|---|---|---|
| Base mesh, skeleton, bone weights, and body shapes | MakeHuman | [MPFB](https://github.com/makehumancommunity/mpfb2) v2.0.18, commit `d0a32e5` | CC0 (its code is GPLv3, and we use none of it) | Combined into one body, chest detail removed, smoothed |
| Expression shapes `faceunits01` | MakeHuman community | [Pack](https://files.makehumancommunity.org/functional/faceunits01.zip) | Listed as CC0 | Mixed into a slight smile |
| [Skin](http://www.makehumancommunity.org/node/1579) `onlytheghosts_middle_aged_eurasian_female` | OnlyTheGhosts | [`skins01` pack](https://static.makehumancommunity.org/assets/assetpacks.html) | Pack listed as CC0; no licence text in the item's own files | Darkened beneath the hair |

The way body shapes are combined, and the table that closes the chest surface in
`body.blood`, follow [Anny](https://github.com/naver/anny) by NAVER, commit
`8f35dc2` (Apache-2.0). Anny itself is not used.

Confirm the skin's licence with MakeHuman before publishing anything made from
it. This code has no licence of its own until the project chooses one.
