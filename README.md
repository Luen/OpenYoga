# OpenYoga

A free, open-source yoga and stretching app that builds a new guided practice
every time you step on the mat. OpenYoga aims to be a full alternative to
[Down Dog](https://www.downdogapp.com/) on **Android, iOS, and the web**, with
no subscription, ads, or required account.

**Status:** concept stage. There is no app to install yet. Everything below is
a plan, not a list of working features.

## The idea

Choose yoga or stretching, how long you have, your level, and what you want to
work on. OpenYoga generates a complete sequence and guides you through it with
video, voice, captions, and music. Change a setting, or just start again, and
you get a different practice.

We want to match what makes Down Dog useful, while using our own name, visual
design, code, sequences, scripts, recordings, and music. See
[Originality and licensing](#originality-and-licensing).

## Planned features

Phases refer to the [roadmap](#roadmap).

### Build a practice

| Feature | Idea | Phase |
|---|---|---|
| Session type | Yoga first, then stretching | 1–2 |
| Length | From a few minutes to a long class | 1 |
| Level | Beginner to advanced | 1 |
| Yoga style | Start with Hatha or Vinyasa; add more [styles](#session-types) | 1–4 |
| Stretching type | Start with static and dynamic; add more [types](#session-types) | 2–4 |
| Focus | Emphasise one or two areas, such as hips, back, or core | 1–2 |
| Pace | Adjust transition speed and hold length | 2 |
| Instruction | Full guidance or fewer cues | 2 |
| Warm-up and cool-down | Normal or extended | 2 |
| Pose preferences | Like, dislike, or exclude individual poses | 2 |
| Voice | One voice at first, then several to choose from | 1–2 |
| Music | Play your own music app, use OpenYoga's free music, or turn it off | 1–2 |
| Presets | Save favourite combinations of settings | 2 |

### Session types

Yoga and stretching share the same instructors, player, voices, and settings.
Each has its own styles or types, templates, and cues.

**Yoga styles**

| Style | What it is like | Phase |
|---|---|---|
| Hatha | Steady pace, with time to settle into each pose | 1 or 2 |
| Vinyasa | Flowing movement linked to the breath | 1 or 2 |
| Gentle | Slower and simpler, with more modifications | 2 |
| Restorative | Few poses, fully supported by props and held for a long time | 2 |
| Yin | Long, still holds, mostly on the floor | 2 |
| Power | Faster and more strength-focused | 4 |
| Chair | Seated, or standing with a chair for support | 4 |

Phase 1 ships either Hatha or Vinyasa, and the other follows in phase 2. Which
comes first is still an [open question](#open-questions).

**Stretching types**

| Type | What it is like | Phase |
|---|---|---|
| Static | Move into a stretch and hold it still | 2 |
| Dynamic | Controlled, repeated movement, such as leg swings | 2 |
| Active | Hold a position using your own muscles, without support | 4 |
| Contract-relax (PNF) | Tense a muscle, relax it, then stretch further | 4 |

People could also start from a ready-made stretching session, such as morning,
desk break, before exercise, after exercise, or before bed. Each one is a saved
combination of type, length, and focus, not separate content.

### Follow a practice

- Pose demonstrations synchronised with voice cues and captions.
- Pause, resume, skip, and jump to a pose on a timeline.
- Separate voice and music volume, and mirrored video.
- Preview of the whole sequence before starting.
- Chromecast and AirPlay (phase 3).

### Keep a practice going

- History, favourites, and replaying an exact practice.
- Optional statistics, goals, and reminders, without guilt-driven streaks.
- Shareable practice links.
- Apple Health and Android Health Connect, both opt-in (phase 3).

### Later possibilities

Prenatal yoga, meditation, breathing exercises, Pilates, barre, and HIIT. Each
needs its own content and expert review. Prenatal content especially must not
ship without review by a suitably qualified professional.

### Where OpenYoga can go further

- **Everything free:** no locked levels, voices, or styles.
- **Properly offline:** openly licensed music can be downloaded too.
- **Private by default:** history stays on the device; sync is optional.
- **Explainable:** see why a pose was chosen and which rules shaped a practice.
- **Community-built:** teachers can contribute poses, sequences, voices, and
  translations.

## Technology

**Chosen language: [Blood](https://github.com/anomalyco/blood).** It compiles
to native code and WebAssembly, and its UI library has hosts for Android, iOS,
and the browser. That lets one codebase hold the generator, app logic, and most
of the interface.

Blood is early pre-alpha and promises no backward compatibility before 1.0. We
accept that risk because we expect the language to last and want to grow with
it. In practice, that means we:

- pin the exact compiler version, check regularly for releases, and upgrade in
  separate pull requests;
- expect breaking changes, missing features, and compiler bugs;
- keep platform code thin, and keep content in plain data files that would
  survive a change of language;
- report problems upstream, with small reproductions.

### What Blood covers, and what we need to add

Checked against Blood v0.0.28 in December 2026:

| Area | Situation | Plan |
|---|---|---|
| Generator and app logic | General-purpose language with built-in property testing | Write in Blood |
| Interface | UI hosts for Android (API 28+), iOS (17.4+), and web | Share Blood UI; add small native app shells |
| Video | No video playback package found | Use AVPlayer on iOS, Media3 on Android, and HTML video on the web |
| Voice and music | The audio package focuses on processing; no mobile or web playback found | Use each platform's audio player |
| Casting and health | No packages found | Add native integrations in phase 3 |

Media is the biggest technical risk, so test it first. If joined clips cannot
play smoothly beneath a Blood interface on all three platforms, revisit the
design before building more.

### Alternatives considered

- **[Flutter](https://flutter.dev/):** more mature, with established media
  plugins. It is the fallback if the phase 0 prototype fails.
- **[Rattle](https://github.com/anthropics/rattle):** an unmaintained research
  preview that only supports x86-64 Linux, so it cannot target phones or
  browsers.

### Proposed structure

```text
workspace.blood       Workspace members and pinned compiler version
packages/generator/   Practice generator, with no UI or platform access
packages/content/     Content models, loading, and validation
packages/app/         Shared Blood interface and app logic
platforms/android/    Android shell and media player
platforms/ios/        iOS shell and media player
platforms/web/        Browser shell and media player
content/              Poses, transitions, templates, cues, and licences
site/                 Static public website
docs/                 Design decisions and contributor guides
experiments/          Technical tests that are not part of the app
```

The first versions need no backend. Generation runs on the device, and media
can come from the app bundle or static hosting. Add a server only when a
feature such as optional sync needs one.

## How generation could work

The generator uses reviewed building blocks and explicit rules. It does not
string together random poses or ask an AI model to invent a class.

1. Filter poses and stretches by session type, style or stretching type, level,
   and exclusions.
2. Pick a template for that session type. A yoga class might use warm-up,
   standing, floor, and cool-down; a stretching session might work through the
   body from neck to ankles.
3. Fill each section using allowed transitions, weighted by focus and pose
   preferences, and balance left and right sides.
4. Fit hold times, repetitions, and transitions to the requested length.
5. Validate the result. If nothing fits, explain which setting to change.

The same settings, seed, content version, and generator version must always
produce the same practice. That makes replay, sharing, and testing possible.

An illustrative pose record (the format is not final):

```yaml
id: low-lunge
names: { en: Low Lunge, sa: Anjaneyasana }
level: beginner
sided: true
focus: [hips, quads]
hold_seconds: { min: 15, max: 60 }
transitions_to: [downward-facing-dog, half-split]
modifications: [blanket-under-knee]
media: { video: low-lunge-01 }
review: { status: draft }
```

Yoga poses and stretches can share a record and video when the position is the
same, while keeping separate names and cues. Dynamic stretches also need a
repetition count and tempo in place of a hold time.

### Playback

The generator outputs a timeline of poses, transitions, cues, captions, and
media. A single clock drives everything, so pausing or skipping cannot leave
voice, video, and captions out of step. Each platform's media player follows
that clock through the same small interface.

## Making the content

AI tools can help a small project produce a large library. People still direct
the work, check it, and approve it. The service details below were checked in
December 2026 and can change, so check them again before relying on them.

### Music

1. **Your own music.** Start a playlist in Spotify, YouTube Music, Apple Music,
   or any other app, then start a practice. On phones, OpenYoga plays its voice
   alongside that music and asks the system to lower the music during cues
   where supported. No account connection is needed. Test this with each major
   app, because some may pause instead.
2. **OpenYoga music.** A small built-in library for everyone else, available
   offline. Use Creative Commons music that allows redistribution and use with
   video: CC0 or CC BY. Avoid NC and ND licences.
3. **AI-generated music.** Fill gaps in the library with instrumental tracks
   made in advance using Google's
   [Lyria 4](https://aistudio.google.com/docs/music-generation), which cost
   $0.10 per request when checked. Tracks can match the arc of a class, from
   warm-up to rest. Label them as AI-generated and keep their provenance
   metadata.

**Why not connect accounts directly?** It is a good idea in principle, but the
services restrict it:

- [Spotify's developer policy](https://developer.spotify.com/policy) prohibits
  synchronising its music with video and overlapping it with other audio. A
  guided class does both. Playback also requires Premium, and wider API access
  needs Spotify's approval.
- No official YouTube Music playback API was found.
  [YouTube's policies](https://developers.google.com/youtube/terms/developer-policies)
  also restrict hidden players and separating audio from video.

Playing music in the user's own app avoids building on those APIs. Consider a
direct connection only with written permission from the service.

### Video

Create realistic 3D demonstrations and render them as short video clips.
**Instructors must look and move like real people**, not cartoons. 3D suits a
generator well: every clip can start and end in an exactly matching position,
with the same lighting and camera, so clips join cleanly. It also makes it
practical to offer different instructors, body types, camera angles, and
modifications.

Proposed pipeline:

1. **Character:** design original, realistic instructors with our own body and skin.
   Until we make our own head, it comes from MakeHuman's CC0 data. See
   [Human models](docs/agents/human-models.md).
2. **Movement:** begin with key poses, then animate the transitions. Use motion
   capture from a consenting yoga teacher where hand animation looks wrong.
3. **Claude's role:** write and run scripts for scenes, cameras, poses,
   batch rendering, and checks for errors such as feet sliding or limbs
   intersecting.
4. **Review:** a qualified teacher checks alignment, weight, breathing, and
   timing before a clip is used.
5. **Export:** render each clip in sizes suited to phones and larger screens.

The 3D tool is not final. The leading option is
[Bloodshot](https://github.com/anomalyco/bloodshot), which is written in Blood,
with a body made by our own Blood code and a head
shaped from open [MakeHuman](https://github.com/makehumancommunity/mpfb2) data. A test clip of a
realistic instructor in Warrior II looked promising. [Blender](https://www.blender.org/) is
the fallback. See [Realistic video](docs/agents/realistic-video.md) for what
we learned.

Convincing human movement, skin, clothing, and floor contact are hard, and
Claude may not reach that quality alone. Test one short flow first. If it looks
unnatural, use more motion capture or filmed teachers.

### Voice

Generate each cue once, in advance, and ship it as an audio file. This keeps
practices offline, consistent, and free of per-use costs. Store every script as
text so that cues can be reviewed, captioned, and translated. Only regenerate a
cue when its script or voice changes.

Offer several voices, with a mix of tones and accents:

- Start with one voice in phase 1, then aim for three or four in phase 2.
- Record every voice from the same reviewed scripts and cue IDs, so changing
  voice never changes the practice.
- Cue lengths differ between voices, so store each clip's duration and fit the
  timeline to the chosen voice.
- Bundle one default voice and make the others optional downloads.
- Only offer a voice when its set of cues is complete.

| Option | Notes |
|---|---|
| **[Google Gemini speech](https://aistudio.google.com/docs/speech-generation)** | Start here. Google does not claim ownership of output, and no ban on sharing the files was found. |
| **[ElevenLabs](https://elevenlabs.io/terms-of-use)** | Include in listening tests. Commercial use needs a paid plan, and some of its [terms](https://elevenlabs.io/creative-terms) restrict sharing output as standalone files. Get written confirmation before putting clips in an open repository. |
| **Human recordings** | Welcome from contributors, with written consent. |

Compare the same calm, slow script in each and let yoga practitioners choose.
Pay particular attention to pacing and Sanskrit pronunciation. Never clone a
real person's voice without written consent, and tell users when a voice is
AI-generated.

### Asset records

Record the tool, model version, prompt or script, date, applicable terms, and
human reviewer for every generated asset. Whether AI output can be protected by
copyright varies by country, so confirm how to license it before release.

## Roadmap

0. **Test the foundation.** A Blood app on Android, iOS, and the web that plays
   three short 3D test clips in a row with voice, captions, and pause, while
   music plays in another app.
   *Done when it runs on a real Android phone, a real iPhone, and current
   desktop browsers, with no visible gap between clips, and a yoga teacher
   finds the movement believable.*
1. **Prove it.** One style, one level, a small reviewed pose set, and basic
   playback on all three platforms.
   *Done when someone can generate and complete a 10-minute practice on each
   platform.*
2. **Make it a daily app.** More yoga styles and levels, static and dynamic
   stretching sessions, pace, pose preferences, voices, music, presets, history,
   favourites, and offline downloads.
   *Done when it can replace a paid app for regular home practice, and someone
   can generate and complete a 10-minute stretching session on each platform.*
3. **Reach further.** Casting, health integrations, translations, optional
   sync, and app store releases.
4. **Expand.** More yoga styles, active and contract-relax stretching, and
   other practice types, led by contributors with the right expertise.

Camera-based pose feedback is out of scope for now because of its privacy,
accuracy, and accessibility challenges.

## Safety and accessibility

- Qualified yoga teachers review poses, transitions, and sample practices
  before release. Stretching content needs review by someone qualified to teach
  it, such as a suitably trained fitness professional. Automated tests cannot
  prove a practice is safe for everyone.
- Offer modifications, and make it easy to skip or stop.
- Support captions, screen readers, keyboard control, large text, and reduced
  motion from the start.
- OpenYoga does not provide medical advice or replace qualified instruction.

## Originality and licensing

OpenYoga is independent and is not affiliated with or endorsed by Down Dog.
General features and traditional poses can inspire us, but contributors must
not copy Down Dog's code, branding, artwork, screen designs, text, video,
voice recordings, music, or sequence data.

Every asset needs a recorded source, creator, and licence that allows
redistribution. People who are filmed or recorded must give written consent.

**No licence has been chosen yet**, so this repository is not technically open
source today. Choose one before accepting outside contributions. Options:

- **Code:** MPL-2.0 or Apache-2.0. GPL-family licences offer stronger copyleft,
  but check their compatibility with app store terms first.
- **Content:** CC BY 4.0, or CC BY-SA 4.0 to keep adaptations open.

## Open questions

See [Research, recommendations, and ideas](docs/research.md) for what we have
learned so far and suggested next steps.

- Can 3D instructors move naturally enough, or do we need more motion capture or
  filming?
- Which AI voice sounds best, and do its terms allow open redistribution?
- Which yoga style and level should come first?
- Are static and dynamic the right stretching types to start with?
- Who will review the yoga and stretching content, and how will reviews be
  recorded?
- How will media hosting and app store fees be funded?

## Contributing

Ideas are welcome from yoga and stretching teachers, practitioners, designers,
developers, translators, accessibility specialists, and audio or video
producers. Open an [issue](https://github.com/Luen/OpenYoga/issues) to discuss
one. Please hold code and media contributions until the licences are chosen.

Working with an AI coding agent? Start with [AGENTS.md](AGENTS.md).
