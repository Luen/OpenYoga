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
v0.1.2, a film tool written in Blood, on an Apple M2 with 16 GB of memory.
Read its official agent skill, `skills/bloodshot` in its repository, before
writing a film. Links to source files in the skill work only inside that
repository.

### Test 1: sculpted figure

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

### Test 2: realistic figure

An adult shaped from CC0 MakeHuman body data went through the same movement. Her
skin, clothes, eyes, brows, lashes, and hair are our own. **She looked like a real
person at normal viewing distance, without using Blender.** The code and setup steps are
in [experiments/realistic-instructor](../../experiments/realistic-instructor/README.md).
The approach:

1. Read MakeHuman's body data directly in Blood, and smooth it with one
   subdivision step. A first version used Python and Anny; the Blood version
   gives the same body to within 0.001 mm.
2. Cut clothes from the base mesh's smooth `helper-tights` shape, using simple
   curves for the neckline and armholes. Rest the shoulders on the skin, and let
   the rest hang from its own smooth shape.
3. Set joint rotations directly on the model's own skeleton instead of using
   the motion solver. The front knee holds within 1.5° of its 101° target,
   and the ankles do not drift.
4. Export meshes, bone weights, and motion to simple binary files, then deform
   them in Blood with up to eight bones per point.

Problems worth avoiding:

- **Slow hair:** `Groom3D` made ray tracing about 20 times slower, and hair
  shading (`HairPigment`) was also slow. Strands baked into a normal mesh with an
  ordinary material were much faster: about 2.8 seconds per 1280×720 frame at 16
  samples per pixel. This suits tied-back hair only.
- **Seams in painted skin:** colour each pixel from its position on the body, not
  its position in the image. Marks then cross texture seams cleanly.
- **Scrambled skin:** pass MakeHuman texture coordinates through unchanged. Do
  not flip them vertically.
- **Blank eyes:** remove the body's plain eyeballs, which have no iris.
- **Sliding feet:** pivot any pelvis rotation at the hip joint.
- **Wrong root joint:** MakeHuman places the root on the skin of the back. Move it
  between the hips, or the front knee misses its target by a degree.
- **Grid on fabric:** Bloodshot's `Knit` grain showed the mesh's squares on these
  clothes. Plain fabric looked better.

### Making movement feel alive

Even a perfect pose looks like a mannequin if nothing else moves. These small
layers helped, and are in `warrior2.blood`:

- **Breath:** widen, deepen, and lengthen the ribs, and raise the shoulders. Time
  the breath in with the arms rising. A 6 mm change was invisible at full-body
  distance, so measure it in pixels. About 10 mm of depth, 7 mm of width, and a
  shoulder rise gave a gentle breath that is still subtle at 720p.
- **Overlap:** start the eyes first, then the head and hips, then the torso, arms,
  and hands. Delays of 0.05 to 0.2 seconds are enough.
- **Weight shifts:** move the hips by 3 to 5 mm, and solve the legs afterwards so
  the feet stay still.
- **Loops:** make every cycle divide evenly into the clip, so the last frame leads
  into the first.

- **Blinks:** shut the lids in a tenth of a second and open them more slowly. Bow
  the lids outwards halfway, or they cut through the round eye. Move the lashes
  with them.
- **Hands:** curl each finger a little more than the one before it, and start each
  one slightly later.

### Making cloth fold

`cloth.blood` works out how the top and leggings sit in every frame before
rendering.

- **Simulate a coarse cage, not the finished garment.** Fold width follows mesh
  spacing. The fine mesh gave tight pleats and a crumpled hem; a cage one
  subdivision coarser gave broad, soft folds.
- **Cut cloth wider than the body.** Without spare width it cannot fold.
- **Close the loop:** run the movement twice, keep the second pass, and ease its
  end into the end of the first. This cut a 4 mm jump to 0.3 mm, which is ordinary
  movement.

- **Tight clothes need slack only where they bend.** The leggings get a little at
  the hips and knees, and almost none elsewhere.
- **Fit armholes to the ribs, not the arm.** Ignore arm skin when wrapping the
  top, or the edge turns wavy. This cut the average gap from 12 mm to 4 mm.
- **Keep only the largest piece after cutting,** or scraps of sleeve float beside
  her.

- **Give fabric edges some thickness.** Paper-thin edges look fake. Each open edge
  gets a 2.4 mm rim, and a line of stitches painted by distance from the edge.

### Making the picture look filmed

These changed the picture more than any detail on the person:

- **Use a real place, not an empty backdrop.** The studio has an oak floor painted
  by `room.blood`, a plaster wall, a skirting board, and a plant.
- **Let the sun through a window.** Shadows from its bars show the shape of the
  room. Keep one strong soft light on her and very little fill, or she looks flat.
- **Grade it like film:** slightly more contrast, a soft glow, and darker corners.
- **Stop shimmer with a fixed `sample_key`.** It works only while the camera is
  still. At 24 samples per pixel it removed the floor's shimmer, which was still
  visible in measurements at 48 samples without it. A moving camera needs another
  method.
- **Hair shading:** Bloodshot's `fiber` option took about twice as long, speckled,
  and made brown hair look blonde. Ordinary shading with a low `base_ior` looked
  better.

## Compare with real people

Judge each version against real footage, not against the version before it. Look
and learn, but never copy, trace, or import footage, photos, or anyone's likeness
without a licence and the person's permission. Real yoga videos show:

- **A full range of light.** Blacks are deep and whites are white. Ours never went
  above 210 out of 255 and looked hazy. Measure it with FFmpeg's `signalstats`.
- **Neutral light and plain colours.** A warm tint over everything looks like an
  advert. Dark leggings and a muted top look more ordinary than bright ones.
- **Anatomy that changes.** Shoulder blades, collarbones, elbows, and tendons show
  and shift. Ours now show, but do not shift yet.
- **Weight.** Hands, thighs, and feet flatten where they press. Ours barely do.
- **Uneven movement.** People move, stop, and adjust. Ours glides evenly. A yoga
  teacher must review the movement before it changes.
- **Uneven faces.** Real faces are relaxed and not symmetrical.

### Our own body

Her body below the neck is made in Blood from the inside out: joints, then
bones and muscles, then skin. What we learned:

- **Model what is underneath.** Bones and muscles are simple solid shapes that
  blend together. Collarbones, elbows, and tendons then appear in the right places.
- **Bare anatomy looks like wire.** Sink bones below the surface, then soften the
  skin. Hands and feet need less softening than the torso.
- **Sculpt in clay.** Clay pictures take seconds, and faults show without colour.
- **Keep skin fine.** A 3 mm mesh made hands lumpy. We use 1.6 mm.
- **Add flesh last.** Muscles looked like ropes and plates until we smoothed the
  skin by a set depth: about 16 mm on the torso and 2 mm on the hands. Small bumps
  fade and large forms stay. Smooth the copy that clothes are fitted to as well.
- **Check for holes.** Distances can read too large in flat areas, which left a hole
  in one hand. A test now looks for open edges.
- **Skin must follow its own side.** When 2% of one knee followed the other leg,
  a bump appeared in a wide stance.
- **Give joints room to bend.** A short handover between bones pinches the knee.
- **Fill behind the knee.** The back of a bent knee caves in. A small pad there helps.
- **Fit clothes to the real body.** Push cloth out wherever it is too close, then
  pull straps tight so they bridge hollows. Otherwise collarbones cut through.
- **Keep the body plain.** It is complete under the clothes, like a shop mannequin.
  Leave out intimate detail, and always show her dressed.

Still to do: our own head, a faint line at the neck join, and muscles that shift
as she moves.

### Ten common 3D techniques

The maintainer shared [a post](https://www.instagram.com/reel/DhnamMTxtlc/) listing
ten techniques for realistic 3D. Here is where each one stands:

| Technique | In our film |
|---|---|
| Shapes made by code | Yes: body, clothes, room, and plant |
| Many copies of one object | Only for dust. Nothing else repeats enough to need it |
| Physically based materials | Yes |
| Reflections | Yes, traced by the renderer |
| Inverse kinematics | Yes, to keep her feet planted |
| Particles | Yes: 90 fine specks of dust drift through the sunlight |
| Light scattering under skin | Yes |
| Light in the air | Yes, very faint haze. It added no measurable render time |
| Motion blur | Yes. The shutter stays open for half of each frame |
| Film-like colour | Yes, with AgX instead of the ACES the post names |

Two lessons: dust specks over about 1 mm look like lint on dark leggings, and fabric
fibres must use each point's place at rest, or they slide as she moves.

### Making close-ups hold up

- **Draw the hairline in the right place first.** Ours sat too far back at the
  temples, with no sideburns, and looked wrong however good the strands were. Add
  short, fine hairs along the edge, and keep hair off the ears.
- **Light hair as one surface.** Leaning each strand's normal towards the shape of
  the head removed most of the sparkle. Give each strand its own shade.
- **Show the hairstyle from the front.** With a low bun, she seemed to have a buzz
  cut when facing the camera. A high bun fixed it.
- **Use a little focus blur.** An f/2.8 lens softens the wall slightly and makes the
  picture look filmed.
- **Give skin relief, not just colour.** `skin.blood` bakes pores, creases, and lip
  lines into a normal map, and how shiny each area is into a second map. The
  slopes are worked out on her body, so no seams show.
- **Press the lips together.** A gap of under a millimetre shows as a black slit.
- **Shade the top of the eyeball** and keep irises dull. Bright, orange eyes look
  fake.
- **Round the hairline and sweep the hair.** A flat hairline with every strand
  running straight back looks like a cap. Ours peaks in the middle, falls from a
  soft parting, and fades out over about 2 cm.
- **Let skin shine a little.** At a roughness of 0.60 her face looked powdered.
  About 0.52, and 0.37 on the nose, looks alive. Keep freckles small and faint:
  a few large ones look like spots.
- **Thin out hair where it ends.** Brows need a soft start and tail, and lashes
  must stop short of the corners of the eye, or they clump into dark dots.
- **Give plain surfaces some life.** Faint variation in the wall's plaster, a
  speckled mat with printed lines, and folds in her eyelids all help.
- **Make leggings grip at the ankle** and keep them dull. Ours flared like trousers
  and shone like satin.
- **Sew the clothes.** Plain leggings looked painted on. Seams make them look
  made. Store each point's distance from the seam and paint from that, so lines
  stay sharp on a coarse mesh. The distance must change smoothly: taking the
  nearest of two seams breaks the line. One flat cut through the leg gives both.
- **Shape the top.** A straight hem and straight sides look like a box. Ours dips
  in front, curves up over the hips, and comes in at the waist. Run the coarse
  cage past the hem, or the edge turns ragged. The build stops if the leggings
  come through the top.
- **Match fabric to garment.** The top needs to fold easily. The leggings went
  lumpy with the same settings.
- **Put samples where the noise is.** Hair, eyes, and skin edges need about 64
  samples per pixel, but walls do not. With `adaptive_error: 0.02`, a still took 42
  seconds instead of 73 and looked nearly the same.

### Test 3: the same scene in Blender

In January 2027 we rebuilt the clip from scratch in
[Blender](https://www.blender.org/) 5.3.1, sharing only MakeHuman's open body data.
Its body below the neck is still MakeHuman's, and not [our own body](#our-own-body).
The code is in
[experiments/blender-instructor](../../experiments/blender-instructor/README.md).

| | Blender | Bloodshot studio version ([PR 10](https://github.com/Luen/OpenYoga/pull/10)) |
|---|---|---|
| Language | Python only | Blood |
| Whole body | Convincing | Convincing |
| Close up | Better: pores, fine hairs, and stitching hold up | Hair looks speckled; the face needs finer detail |
| Size and render time for 8 s | 1280×720, 102 minutes on a busy Mac. Frames took 10 to 16 seconds when it was free, so about 45 to 60 minutes is likely | 1920×1080, 87 minutes |
| Build time | About 80 seconds | A few seconds |

The sizes differ, so the times are not a like-for-like speed test. The comparison was
made before the Bloodshot work in [Making close-ups hold up](#making-close-ups-hold-up),
so the close-up result may no longer hold.

What worked:

- **Light matters more than detail at full-body distance.** Soft light from every
  side looked flat and computer-made. One window, little fill, and a hard patch of
  sun on the wall looked filmed.
- **Corrective Smooth** after the skeleton evens out hips, knees, and shoulders.
- **Real hair curves are affordable.** With tens of thousands of strands, a
  1280×720 frame still took 10 to 16 seconds.
- **24 samples with noise removal** looked the same as 96 in our stills.

Problems worth avoiding:

- **Jittery leggings:** cloth simulation failed behind the bent knee, where tight
  cloth is squeezed between two parts of the leg. Let leggings follow the skeleton,
  and add creases in the material. Simulate only loose clothes.
- **Green eyelids:** light scattering at full depth tints thin skin green. Reduce it
  around the eyes and ears.
- **Hair floating by the ears:** ears hide the side of the skull. Fill the gap from
  an oval head, which is narrower than it is long.
- **Busy Mac:** a frame took up to 17 minutes while another render was running, and
  twice as long as usual while other work filled the memory. Run one at a time.

Still to fix in the Blender clip: the front of the top slips under the leggings,
leaving small flaps at the sides. The `Rim` group in `clothes.py`, which keeps the
neckline off her skin, also pulls in the hem.

Still to improve in both: the face close up. A yoga teacher has not reviewed the
movement. Questions for them are in [the review sheet](../reviews/warrior-2.md).

Our own body with Bloodshot is the leading option, but no production tool has been
chosen. Blender now has a working test too. It was stronger close up than the earlier
Bloodshot film, but it needs Python. The maintainer decides which to use.
