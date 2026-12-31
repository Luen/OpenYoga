# AGENTS.md

Guidance for AI coding agents working on OpenYoga. Read [README.md](README.md)
first for the product vision and roadmap.

## Current state

This repository contains documentation only. There is no Blood project, build,
test suite, or CI yet. The README's structure and features are proposals:
check that a path or command exists before relying on it, and never describe
planned work as finished.

## Project direction

- Free yoga practice generator for Android, iOS, and the web.
- **Blood is the chosen language.** The maintainer accepts its pre-alpha risks.
  Do not switch to Flutter or another stack unless the maintainer asks.
- Swift or Objective-C, Kotlin or Java, C, and JavaScript are allowed only in
  thin platform code that Blood cannot handle.
- Build for the current roadmap phase. Do not add later-phase features early.
- No backend, account, or analytics unless explicitly requested.

## Working with Blood

Blood is new and changes quickly, so do not rely on memory for its syntax or
APIs.

- Use the compiler version pinned in `workspace.blood`. If none is pinned yet,
  pin one when scaffolding.
- Read `blood guide`, `blood guide <topic>`, and `blood guide traps` for the
  installed version. The
  [official repository](https://github.com/anomalyco/blood) is the reference;
  check docs at the matching release tag.
- Run `blood pkg search <query>` before writing a reusable helper.
- Limit each package's access with `caps`. The generator should use `caps: []`.
- Upgrade the compiler in its own pull request, never alongside a feature.
- If you suspect a compiler bug, make a small reproduction and tell the
  maintainer. Do not post upstream without permission.
- Do not claim that Blood supports something until you have compiled and run it
  on the target platform.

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

## Generated content

Follow "Making the content" in the README.

- Ask before using a paid service, and never commit its API key.
- Generate music and voice in advance. The app must not call an AI service
  during a practice.
- Generate each voice cue once per voice, from the same reviewed script and cue
  ID. Regenerate it only when the script or voice changes. Store its duration,
  and check that every voice has a complete set of cues.
- Save the tool, model version, prompt or script, date, and terms with each
  asset. Keep any provenance metadata or watermark.
- Check the service's current terms before adding its output. Do not commit
  ElevenLabs audio until the maintainer confirms that redistribution is allowed.
- Do not integrate Spotify or YouTube playback APIs. Let users play music in
  their own app alongside OpenYoga.
- Design original instructors. Never imitate a real person's face or voice
  without written consent, or model one on another app's instructor.
- Keep Blender source files and scripts so clips can be rendered again. Clips
  that join must share the same pose, camera, and lighting at the join.
- Treat generated movement and cues as `draft` until a qualified human reviews
  them.

## Architecture

Follow the proposed layout in the README when creating code.

- **Generator:** pure Blood, with no UI, network, or storage access.
  Pass in the seed; do not read the clock or use unseeded randomness.
- **Reproducibility:** identical settings, seed, content version, and generator
  version must give an identical practice. Changing the voice may adjust cue
  timing, but not the poses or their order.
- **Content:** poses and rules are data, not hard-coded in the interface. Use stable
  IDs and do not reuse or rename a published ID.
- **Playback:** one clock drives video, voice, captions, and timer.
- **Media:** use native players (AVPlayer, Media3, and HTML video) behind one
  shared interface. Do not write a video decoder.
- **Failure:** if no valid practice exists, return a clear reason. Never
  silently break a sequencing rule.
- **Platforms:** keep platform-specific code behind small interfaces, and
  consider Android, iOS, and web in every change.

## Testing

Once code exists, add tests with each behaviour change. Use Blood's
property tests to cover many generator seeds and check:

- every transition is allowed;
- left and right sides are balanced where required;
- total time is within the documented tolerance;
- excluded poses never appear;
- the same inputs give the same output;
- impossible settings return a useful error.

Test pause, resume, skip, and seek for playback changes. Test semantics, text
scaling, and keyboard use for UI changes.

After the Blood workspace is created, run these from its root:

```sh
blood check
blood test
```

Also build and run each affected platform. Passing `blood test` does not show
that the Android, iOS, or web app works. Update this section with exact
platform commands when the project is scaffolded.

## Working style

- Keep changes small and focused. Explain any new dependency.
- Put user-facing text in localisation files, not directly in interface code.
- Update the docs when behaviour, structure, or commands change.
- Work on a branch and open a pull request; do not push to `main`.
- In the pull request, say what changed, how it was tested, and what was not
  tested. State which platforms you actually ran.
- Ask the maintainer before making decisions listed under "Open questions" in
  the README.
