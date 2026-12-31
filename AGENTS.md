# AGENTS.md

Guidance for AI coding agents working on OpenYoga. Read [README.md](README.md)
first for the product vision and roadmap.

## Current state

This repository contains documentation only. There is no Flutter project, build,
test suite, or CI yet. The README's structure and features are proposals:
check that a path or command exists before relying on it, and never describe
planned work as finished.

## Project direction

- Free yoga practice generator for Android, iOS, and the web.
- Flutter and Dart are the proposed stack. Do not introduce another language or
  framework, including Blood or Rattle, unless the maintainer asks.
- Build for the current roadmap phase. Do not add later-phase features early.
- No backend, account, or analytics unless explicitly requested.

## Hard rules

1. **Original work only.** Down Dog is a reference for general features. Never
   copy, extract, or closely imitate its code, branding, artwork, screen
   designs, text, media, or sequence data. Do not decompile or scrape its apps.
2. **Record licences.** Do not add media, fonts, music, or data without a
   source, creator, and redistribution licence.
3. **Do not choose the project licence.** That is the maintainer's decision.
4. **Never invent expert review.** New yoga content starts as `draft`. Only a
   named, qualified human reviewer can change that status.
5. **No medical claims.** Do not say that a pose treats, cures, or is safe for a
   condition.
6. **Protect privacy.** Practice history and health data stay on the device
   unless the user opts in. Never commit secrets or signing keys.

## Architecture

Follow the proposed layout in the README when creating code.

- **Generator:** pure Dart, with no Flutter, network, or storage dependencies.
  Pass in the seed; do not read the clock or use unseeded randomness.
- **Reproducibility:** identical settings, seed, content version, and generator
  version must give an identical practice.
- **Content:** poses and rules are data, not hard-coded in widgets. Use stable
  IDs and do not reuse or rename a published ID.
- **Playback:** one clock drives video, voice, captions, and timer.
- **Failure:** if no valid practice exists, return a clear reason. Never
  silently break a sequencing rule.
- **Platforms:** keep platform-specific code behind small interfaces, and
  consider Android, iOS, and web in every change.

## Testing

Once code exists, add tests with each behaviour change. Generator tests should
cover many seeds and check:

- every transition is allowed;
- left and right sides are balanced where required;
- total time is within the documented tolerance;
- excluded poses never appear;
- the same inputs give the same output;
- impossible settings return a useful error.

Test pause, resume, skip, and seek for playback changes. Test semantics, text
scaling, and keyboard use for UI changes.

After the Flutter project is created, run these from the relevant package:

```sh
dart format .
flutter analyze
flutter test
```

For pure Dart packages, use `dart analyze` and `dart test`. Update this section
with exact commands when the project is scaffolded.

## Working style

- Keep changes small and focused. Explain any new dependency.
- Put user-facing text in localisation files, not directly in widgets.
- Update the docs when behaviour, structure, or commands change.
- Work on a branch and open a pull request; do not push to `main`.
- In the pull request, say what changed, how it was tested, and what was not
  tested. State which platforms you actually ran.
- Ask the maintainer before making decisions listed under "Open questions" in
  the README.
