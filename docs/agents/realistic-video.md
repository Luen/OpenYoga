# Realistic video

Instructors must look and move like real people. This is a product requirement:
people copy what they see, so believable bodies and accurate alignment matter
as much as attractive lighting.

## What realistic means here

| Area | Expect | Reject |
|---|---|---|
| Body | Natural proportions, joints, and muscle shape | Long necks, bulging shoulders, pinched hips |
| Skin | Texture, colour variation, and soft light scattering | Flat colour or a plastic shine |
| Face | Natural eyes, lids, hairline, and calm expression | Painted features or a fixed stare |
| Hair and clothes | Strands or convincing hair; fabric that folds and stretches | Solid shells or clothes painted on |
| Movement | Weight shifts, breath, and planted feet | Sliding feet, floating, or robotic timing |
| Contact | Hands and feet press into the mat with correct shadows | Gaps or limbs passing through surfaces |

Compare frames with photographs of real people in the same pose. Use references
only to judge anatomy; do not copy a person's likeness. Show the maintainer
stills before rendering a long clip.

## Rules

- Design original instructors. Never imitate a real person's face or body
  without written consent, or model one on another app's instructor.
- Include a range of body types, ages, and skin tones. Instructors are adults.
- Stylised figures may be used to test tools, but not shipped.
- Clips that join must share the same pose, camera, and lighting at the join.
- Keep source files and scripts so every clip can be rendered again.
- Movement stays `draft` until a qualified yoga teacher reviews it.

## What we have learned

In December 2026 we tested [Bloodshot](https://github.com/anomalyco/bloodshot)
v0.1.2, a film tool written in Blood, on an Apple M2 with 16 GB of memory:

- It sculpted, animated, lit, and rendered an original figure moving into
  Warrior II. The result was recognisable but stylised, not realistic.
- It includes no realistic person, and
  [cannot yet import animated characters](https://github.com/anomalyco/bloodshot/issues/534).
  The workaround was to deform the mesh in our own Blood code.
- Its motion solver bent the front knee to 114° when the source pose had 105°.
  Check joint angles against the source; do not trust the solver for alignment.
- Its motion importer and solver use different data formats, so the motion
  needed converting.
- A 1280×720 frame took about 1.8 seconds at 16 samples per pixel.

No production tool has been chosen. The next test should use a realistic model
from [Human models](human-models.md). Blender remains the fallback for rigging,
hair, and clothing.
