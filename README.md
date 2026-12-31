# OpenYoga

A free, open-source yoga app that builds a new guided practice every time you
step on the mat. OpenYoga aims to be a full alternative to
[Down Dog](https://www.downdogapp.com/) on **Android, iOS, and the web**, with
no subscription, ads, or required account.

**Status:** concept stage. There is no app to install yet. Everything below is
a plan, not a list of working features.

## The idea

Choose how long you have, your level, and what you want to work on. OpenYoga
generates a complete sequence and guides you through it with video, voice,
captions, and music. Change a setting, or just start again, and you get a
different practice.

We want to match what makes Down Dog useful, while using our own name, visual
design, code, sequences, scripts, recordings, and music. See
[Originality and licensing](#originality-and-licensing).

## Planned features

Phases refer to the [roadmap](#roadmap).

### Build a practice

| Feature | Idea | Phase |
|---|---|---|
| Length | From a few minutes to a long class | 1 |
| Level | Beginner to advanced | 1 |
| Style | Start with Hatha or Vinyasa; add Gentle, Restorative, and Yin | 1–2 |
| Focus | Emphasise one or two areas, such as hips, back, or core | 1–2 |
| Pace | Adjust transition speed and hold length | 2 |
| Instruction | Full guidance or fewer cues | 2 |
| Warm-up and cool-down | Normal or extended | 2 |
| Pose preferences | Like, dislike, or exclude individual poses | 2 |
| Voice and music | Choose a voice and music style, or turn music off | 2 |
| Presets | Save favourite combinations of settings | 2 |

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

- pin the exact compiler version and upgrade in separate pull requests;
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
```

The first versions need no backend. Generation runs on the device, and media
can come from the app bundle or static hosting. Add a server only when a
feature such as optional sync needs one.

## How generation could work

The generator uses reviewed building blocks and explicit rules. It does not
string together random poses or ask an AI model to invent a class.

1. Filter poses by level, style, and exclusions.
2. Pick a template, such as warm-up, standing, floor, and cool-down.
3. Fill each section using allowed transitions, weighted by focus and pose
   preferences, and balance left and right sides.
4. Fit hold and transition times to the requested length.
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

### Playback

The generator outputs a timeline of poses, transitions, cues, captions, and
media. A single clock drives everything, so pausing or skipping cannot leave
voice, video, and captions out of step. Each platform's media player follows
that clock through the same small interface.

## Roadmap

0. **Test the foundation.** A Blood app on Android, iOS, and the web that plays
   three placeholder clips in a row with voice, captions, and pause.
   *Done when it runs on a real Android phone, a real iPhone, and current
   desktop browsers, with no visible gap between clips.*
1. **Prove it.** One style, one level, a small reviewed pose set, and basic
   playback on all three platforms.
   *Done when someone can generate and complete a 10-minute practice on each
   platform.*
2. **Make it a daily app.** More styles and levels, pace, pose preferences,
   voices, music, presets, history, favourites, and offline downloads.
   *Done when it can replace a paid app for regular home practice.*
3. **Reach further.** Casting, health integrations, translations, optional
   sync, and app store releases.
4. **Expand.** New practice types, led by contributors with the right
   expertise.

Camera-based pose feedback is out of scope for now because of its privacy,
accuracy, and accessibility challenges.

## Safety and accessibility

- Qualified yoga teachers review poses, transitions, and sample practices
  before release. Automated tests cannot prove a practice is safe for everyone.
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

- Should demonstrations use filmed teachers, 3D animation, or illustrations?
- Which style and level should come first?
- Who will review the content, and how will reviews be recorded?
- How will media hosting and app store fees be funded?

## Contributing

Ideas are welcome from yoga teachers, practitioners, designers, developers,
translators, accessibility specialists, and audio or video producers. Open an
[issue](https://github.com/Luen/OpenYoga/issues) to discuss one. Please hold
code and media contributions until the licences are chosen.

Working with an AI coding agent? Start with [AGENTS.md](AGENTS.md).
