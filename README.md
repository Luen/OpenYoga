# OpenYoga

OpenYoga is an idea for an open-source, customizable home yoga practice
generator: choose your preferences and receive a coherent sequence with
synchronized audio and video guidance. The aim is the flexibility of an app
like Down Dog, built transparently with content the community can use and
improve.

**Status:** This repository is at the concept stage. There is no app to install
yet, and the ideas below are proposals, not implemented features.

## What should it do?

- Generate varied practices based on duration, experience, pace, and focus.
- Guide each practice with clear voice cues, a visual demonstration, and a
  predictable timer; offer modifications and allow users to skip or pause.
- Work without an account, respect privacy, and eventually work offline.
- Be accessible: captions, keyboard controls, readable layouts, and controls for
  audio and motion.
- Make sequences and content understandable, editable, and reproducible rather
  than hiding the rules behind a black box.

OpenYoga should complement, not replace, qualified instruction or medical
advice. Movement carries risk; users should be able to stop at any time and
choose options appropriate for their bodies. Yoga teachers and relevant domain
experts should review the content and sequencing rules before release.

## A practical starting point

Start with a **responsive web app**: it is easy to try, develop in the open,
and share across desktop and mobile devices. A progressive web app could add
offline use after the basic experience works; native apps can follow if there
is a clear need. This is a recommendation, not a platform decision already
made.

Keep the first release intentionally small:

1. Provide a teacher-reviewed library of foundational poses, variations,
   transitions, voice clips, and demonstration clips.
2. Let users choose a short practice length, a beginner-friendly level, and a
   small set of focus areas.
3. Generate a balanced practice with a warm-up, main section, and cool-down;
   show the sequence before playback.
4. Play synchronized guidance with pause, resume, skip, captions, and volume
   controls. Start with bundled content; add offline downloads later.

Camera-based pose feedback is **not** necessary for the first release. It adds
privacy, accessibility, and accuracy challenges and should be considered only
after the core guided-practice experience works well.

## How generation could work

Use curated building blocks rather than assembling arbitrary poses. Each
pose or transition can have a stable ID, category, difficulty, supported
variations, entry and exit positions, side, recommended duration range, and
links to reviewed cues and media. A practice template defines the sections and
their timing; compatible transitions connect blocks.

A first generator could:

1. Filter blocks by the chosen level and preferences, and select a suitable
   template.
2. Construct a sequence using explicit compatibility and sequencing rules,
   balancing left and right sides where applicable.
3. Fit durations within reviewed ranges and verify that the complete practice,
   including transitions, fits the requested length.
4. If no valid sequence fits, explain the limitation and ask the user to
   change a preference instead of silently producing an invalid sequence.
5. Save the settings and a random seed so a practice can be reproduced.

Teachers should review both the rules and representative generated practices.
Automated tests can check transition compatibility, side balance, timing, and
reproducibility, but cannot establish that a practice is safe for every person.

## Audio and video

Represent a generated practice as a timeline of pose, transition, cue, caption,
and media events. A single playback clock should drive the timer, audio, video,
and captions so pause, resume, and skip keep them in sync. Prototype this with
a small set of consistently recorded clips before investing in a large content
library. Background music, alternate voices, and more sophisticated blending
can come later.

All recordings, scripts, demonstrations, music, and images must have permission
for their intended use and distribution. Do not copy proprietary Down Dog
content. Track attribution and licensing alongside each asset, and prefer
formats and licenses compatible with redistribution and offline use.

## Suggested roadmap

1. **Validate the concept:** talk with practitioners and teachers, agree on
   accessibility and safety principles, and define the first practice.
2. **Build a vertical slice:** create a small reviewed content set, generate a
   complete practice, and play it end to end on the web.
3. **Test and refine:** test generation invariants and playback behavior;
   gather feedback on cue quality, transitions, accessibility, and timing.
4. **Expand carefully:** add preferences, content, offline support, and
   localization as the content and review process mature.

Other projects provide useful points of comparison: Inner Breeze offers
offline breathing, meditation, and guided Sun Salutations; Yoggis and
Yoga-Posture-Detection-WebApp explore camera-based pose feedback. OpenYoga's
initial focus would instead be generating and playing complete guided flows.

## Contributing

Ideas and discussion are welcome, especially from yoga teachers, practitioners,
accessibility specialists, designers, developers, and people experienced in
audio and video production. Useful early contributions include reviewing the
proposed scope, identifying safe sequencing constraints, designing the content
model, and prototyping playback.

No license has been selected in this repository yet. Choose a software license
and a separate content licensing policy before accepting code or media for
redistribution.
