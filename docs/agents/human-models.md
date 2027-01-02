# Human models

Candidates for realistic instructors, checked in December 2026. Read the
licence at its source again before adding any files.

| Model | Licence | Good for | Limits |
|---|---|---|---|
| **[MakeHuman / MPFB](https://github.com/makehumancommunity/mpfb2)** | Core assets and output: CC0. MPFB code: GPLv3 | **In use for the head only.** The Blender experiment still uses the whole body. Adjustable adult bodies and skeletons. Our Blood code reads the CC0 data files directly | MPFB's own code runs inside Blender. Default hair and skin need work to look real |
| **[Anny](https://github.com/naver/anny)** | Code: Apache-2.0. MakeHuman data: CC0 | Clear reference for how MakeHuman bodies are combined. We used it first, then replaced it with Blood | Python only. No finished skin, hair, or clothes. **Avoid its `smplx` option: non-commercial only** |
| **[MHR](https://github.com/facebookresearch/MHR)** | Apache-2.0 repository | Realistic body shape and natural bending at joints | No skin textures, hair, or clothes found. Confirm the terms of the model files |
| **[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox)** | MIT | 115 rigged, textured characters; quick pipeline tests | Low-detail models that look dated, and not dressed for yoga. Archived. Use adult models only |
| **[Blender Studio Human Base Meshes](https://www.blender.org/download/demo-files/)** | Reported as CC0; not confirmed at source | Well-made realistic body shapes | Reported to be base meshes only |

## Recommended approach

1. Use our own body. See [Our own body](realistic-video.md#our-own-body).
2. Replace borrowed parts with our own as soon as ours look as real. Clothes,
   skin, eyes, brows, lashes, hair, and the whole body below the neck are done.
   Only the head is left, and it is the hardest.
3. Test shoulders, hips, and knees in deep poses, where problems show first.
4. Use Rocketbox only to test the import and animation pipeline.

## Licence traps

- MakeHuman **community** assets vary. Some packs are CC0 and others are CC BY,
  which requires credit. Check every skin, hairstyle, and garment.
- **Open each file, not just the pack page.** The `hair01` and `skins01` packs
  are listed as CC0, but some files inside say AGPL3 or CC BY. Do not use a file
  whose own licence text conflicts with its pack.
- SMPL and SMPL-X have their own restrictive terms. Do not use them, or data
  derived from them, without the maintainer's approval.
- "Free" on a model site is not a licence. Reject NC, ND, editorial-only, and
  "no redistribution" terms.
- Some CC0 models are AI-generated. Record that, and check the terms of the
  tool that made them.
- Scans of real people need evidence that the person gave consent.

Keep a record for each asset: name, link, creator, licence, version or commit,
download date, and changes made.
