# Research, recommendations, and ideas

This records what we found while planning OpenYoga in December 2026, and what we
would do next. **Findings** were checked at the time and can go out of date.
**Recommendations and ideas** are suggestions from Claude, the AI agent that did
the research. They are not decisions until the maintainer agrees.

## The short version

1. **A realistic 3D instructor is possible with free, open tools.** Our
   second test looks like a real person at normal viewing distance.
2. **Movement is now the hardest part**, not appearance. Breathing, weight
   shifts, and correct alignment need a yoga teacher's input.
3. **Blood suits the generator and app logic.** Playing media on all three
   platforms is its biggest unproven risk.
4. **Let people play their own music app** instead of connecting accounts.
5. **Generate voices once** and ship them as files.

## Findings

### App language

| Option | Finding |
|---|---|
| **[Blood](https://github.com/anomalyco/blood)** (chosen) | UI hosts for Android, iOS, and web. Early pre-alpha, with no backward compatibility before 1.0. No video playback package found in v0.0.28. This comes from reading its repository; we have built a tool with it, but not an app |
| **[Flutter](https://flutter.dev/)** (fallback) | Mature, with established media plugins |
| **[Rattle](https://github.com/anthropics/rattle)** (rejected) | Unmaintained, and only supports x86-64 Linux |

### 3D tools

Bloodshot and Blender were tested. The others were compared from their documentation,
source code, and issue trackers.

| Tool | Finding |
|---|---|
| **[Bloodshot](https://github.com/anomalyco/bloodshot)** (leading) | Film tool written in Blood. Good skin, light, and cloth rendering. Cannot yet import animated characters, but our workaround succeeds |
| **[Blender](https://www.blender.org/)** (fallback) | Most complete choice for people, clothing, hair, and motion capture. [Our test](agents/realistic-video.md#test-3-the-same-scene-in-blender) looked better close up than the first Bloodshot studio film, but needs Python. It has not been compared with the newer one |
| **[Sculta](https://github.com/wrong-nebula/sculta)** | Modelling for AI agents. Suited to solid objects such as props, not people. [Forma](https://github.com/Maathony/forma-rust-blender-) is its old name, and [RayCodes_Forma](https://github.com/47thtechcorner/RayCodes_Forma) is a tutorial |
| **[BoneDry](https://github.com/wrong-nebula/bonedry) and [Jolteon](https://github.com/wrong-nebula/jolteon)** | Rigging and rendering tools from Sculta's author. Very new, and include no realistic person |
| **[Vork](https://github.com/voyager-so/vork)** | The only other renderer here worth testing. Path tracing on Apple Silicon, with skin scattering, hair, animated characters, and motion blur. MIT or Apache-2.0. Written in Rust, so using it needs the maintainer's approval. Its guide warns that heavy scenes can fail on a Mac |
| **[Marmor](https://github.com/AndreaDev3D/Marmor)** | A version of Sculta with more materials. GPL-3.0. For objects, not people. In its own blind test, judges preferred Blender's models 31 times out of 36 |
| **[blender-blood](https://github.com/codejunkie99/blender-blood)** | Very early, with no licence detected |
| **MetaHuman** | Possibly the most realistic, but [its hardware guide](https://dev.epicgames.com/documentation/metahuman/metahuman-hardware-requirements-in-unreal-engine) asks for more than our 16 GB M2 test Mac. Its licence page could not be read |

### Other projects written in Blood

The maintainer suggested these on 2 January 2027. We read their documentation,
licences, and some source files. We ran only Retake. All are less than two weeks
old, and the claims about them are their own.

| Project | Licence | Use to us |
|---|---|---|
| **[Retake](https://github.com/nodetool-ai/retake)** | GPL-3.0, with AGPL-3.0 strings | **Works for music.** Songs are written as code, and it exports WAV. Has a singing bowl, handpan, gong, bamboo flute, and piano |
| **[Plasma](https://github.com/guapdad4000/plasma)** | MIT for code; some assets reserved | **Learn from.** Bends joints by blending rotations, so knees and elbows keep their width. Its [joint guide](https://github.com/guapdad4000/plasma/blob/HEAD/JOINT-SHAPE.md) is also a good checklist |
| **[Bleedner](https://github.com/Poligoning/bleedner)** | MIT | **Learn from.** Describes an animation in words and reports sliding feet, twitching joints, wrong bends, and poor balance. Its people suit games, not realism |
| **[BloodRig](https://github.com/Eliasdevai/bloodrig)** | AGPL-3.0; its output is free to use | Stylised game characters. Ideas only: do not copy its code |
| **[Blood Blender](https://github.com/lassejlv/blood-blender)** | GPL-3.0 | Watch. A port of Blender that reports 65% of features done, but only 41% of rendering |
| **[Bloodyframes](https://github.com/tuancookiez-hub/bloodyframes)**, **[Arteria](https://github.com/regueiroangel/arteria)**, **[Scar](https://github.com/OxFrancesco/scar)** | MIT | Perhaps later, for titles, captions, and a trailer |
| **[Bloodmotion](https://github.com/bikinmotion/bloodmotion)** | Apache-2.0 | The same |
| **[Vessel](https://github.com/mubarakmarafa/vessel)** | MIT | Abstract visuals that follow music. Perhaps later, for a meditation screen |
| **[Basalt](https://github.com/osfv/basalt)** | MIT | Landscapes. Perhaps later, for outdoor backgrounds. Its download is for Windows only |
| **[Sculptis](https://github.com/QromaDigital/sculptis)** | MIT | Solid objects. Could make props |
| **[Scalpta](https://github.com/jhsu/scalpta)** | GPL-3.0 | The same |
| **[Bloodpose](https://github.com/machillef/bloodpose)** | MIT | Checks 3D models in a browser, on Linux only. We don't export models |
| **[Blood Dungeon 3D](https://github.com/omd01/blood-dungeon-3d)** | MIT | A Windows game. Nothing we need |

Before using Retake, note:

- Its example songs include over 1,100 sound files in a folder named after Suno, an AI
  music service. Their rights are unclear, so use only its code-made instruments.
- Avoid its AGPL-3.0 strings (Cremona) until the project licence is chosen.
- At least its handpan and flute derive from a project called CHIMERAX, whose
  licence we could not find. Check this before publishing any music.
- Keep it as a separate tool. Copying its code into the app would bring in the GPL.

We also looked through a [list of apps like Blender](https://bugsinside.com/search/?q=blender).
The rest are modelling, landscape, building, or game tools, judged only from their
short descriptions. None offers a realistic person. Two could help if we ever sculpt
by hand: [OxyBrush](https://github.com/crisprintsstuff/OxyBrush) and
[Rust3D](https://github.com/eedali/Rust3D), both Apache-2.0 and written in Rust.

BoneDry, listed above, also describes ways to bend joints without losing width.

### Realistic people

CC0 MakeHuman body data, read by our own Blood code, was the best starting point
and did not need Blender. We have since made our own body, skin, clothes, eyes,
brows, lashes, and hair. Only the head is still MakeHuman's. See
[Human models](agents/human-models.md) for every model considered, and [Realistic video](agents/realistic-video.md) for both tests, the
method, and the problems we solved. You can
[rebuild the realistic test](../experiments/realistic-instructor/README.md)
yourself.

The most important licence finding: **a pack labelled CC0 can contain files that
say otherwise.** Several MakeHuman hair and skin files said AGPL3 or CC BY. We
left those out and generated the hair ourselves. Our first skin had no licence
text of its own, so we replaced it with one we painted in code.

### Music and voice

- [Spotify's policy](https://developer.spotify.com/policy) bans syncing its music
  to video and overlapping it with other audio. No official YouTube Music
  playback API was found.
- Google's [Lyria 4](https://aistudio.google.com/docs/music-generation) can create
  instrumental tracks for $0.10 per request.
- Google's speech service is the simplest place to start for voices.
  [ElevenLabs](https://elevenlabs.io/creative-terms) restricts some standalone
  sharing of files, so it needs written confirmation first.
- [Retake](https://github.com/nodetool-ai/retake) v0.1.1 made a 65-second test track
  on the M2 Mac in about 15 seconds, at no cost. We wrote the notes and used its
  strings, singing bowl, handpan, and bamboo flute. The maintainer has not judged it
  yet, and it is not in the repository. To render without opening the app, run
  `build/renderers/starter/render SONG OUT`, which writes one sound file per
  instrument. We mixed them with FFmpeg.
- No voice has been generated yet.

### Render time

On an Apple M2 with 16 GB, a realistic 1280×720 frame takes about 2.8 seconds at
16 samples per pixel. One minute of video at 30 frames per second would take
about 84 minutes.

The sunlit studio film is 1920×1080 at 24 samples per pixel. Its 240 frames took
87 minutes, or about 22 seconds each. One minute of video would take about 11
hours.

## Recommendations

1. **Keep our Blood body code with Bloodshot** for the next tests. Return to Blender only if
   clothing, hair, or deep poses cannot be made convincing.
2. **Involve a yoga teacher now**, before making more poses. Ask them to review
   Warrior II, then record reference movement for a short flow.
3. **Prefer motion capture for transitions.** Scripted movement can hold exact
   angles but looks stiff. Use captured movement for timing and weight, then
   correct key joint angles to the teacher's targets.
4. **Test the hardest poses early:** Downward-Facing Dog, a deep forward fold,
   and a seated twist. They will reveal problems with hips, shoulders, and
   clothing that Warrior II hides.
5. **Test media playback in Blood before building a pose library.** Rendered
   clips have little value if they cannot join smoothly on each platform.
6. **Choose licences soon.** Our suggestion is MPL-2.0 for code, which keeps
   changes to its files open while allowing app store releases, and CC BY 4.0
   for content. This is the maintainer's decision, and not legal advice.

## Ideas

### Making video affordable

- **Render breathing loops, not long holds.** Render each transition once, plus a
  short, seamless breathing loop for each pose. The app repeats the loop for as
  long as the hold lasts, so any hold length uses the same small file.
- **Mirror clips for the other side.** This could almost halve the work for
  one-sided poses. Avoid text or uneven clothing on the instructor.
- **Use a few hub poses.** If most transitions begin or end in poses such as
  Mountain or Downward-Facing Dog, far fewer transition clips are needed.
- **Keep one skeleton for every instructor.** The same movement could then be
  rendered with different bodies, though contact points will need checking.

As a rough example, 100 transitions of 4 seconds and 60 breathing loops of 6
seconds make 760 seconds of video. That is about 18 hours of rendering for one
instructor and camera angle at 720p on the test Mac. At the studio film's 1080p
settings it would be about 140 hours, so a faster computer or cheaper settings
will matter.

### Making the instructor more convincing

- Time her breathing to the voice cues. Breathing in the ribs, belly, and
  shoulders is done for Warrior II.
- Add natural eye movement. Small balance corrections, blinks, and relaxed
  fingers are done for Warrior II.
- Improve the fabric in closer views. The top now folds and hangs, and the
  leggings crease at the hips and knees.
- Add loose hairs and a softer hairline for closer views.
- Press hands and feet slightly into the mat.

### Checking quality automatically

- Compare joint angles with ranges set by a teacher.
- Fail a clip if a planted foot slides or a limb passes through the body.
- Compare the first and last frames of clips that are meant to join.
- Save reference stills, and compare them after every tool upgrade.

These checks find technical errors. They do not replace a teacher's review.

### Making OpenYoga stand out

- Let people choose an instructor whose body is closer to their own, and show
  modifications as normal options rather than lesser ones.
- Offer extra camera angles for complex poses. 3D makes this possible without
  filming again.
- Explain why each pose was chosen.
- Add an audio-only mode with fuller descriptions, which would also help blind
  and low-vision users.
- Tell users clearly that instructors and voices are computer-generated.

## Suggested next steps

1. Have a yoga teacher review the Warrior II clip, using
   [the review sheet](reviews/warrior-2.md). Make no new poses until then.
2. Apply their changes.
3. Make three short clips that join: Mountain, Warrior II, and the transition
   between them.
4. Play them in a small Blood app on Android, iOS, and the web, with one voice
   and captions.
5. Decide whether to continue with 3D, add motion capture, or film teachers.
