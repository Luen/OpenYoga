# Architecture

Follow the proposed layout in the [README](../../README.md#proposed-structure)
when creating code.

- **Generator:** pure Blood, with no UI, network, or storage access. Pass in the
  seed; do not read the clock or use unseeded randomness.
- **Reproducibility:** identical settings, seed, content version, and generator
  version must give an identical practice. Changing the voice may adjust cue
  timing, but not the poses or their order.
- **Content:** poses and rules are data, not hard-coded in the interface. Use
  stable IDs, and do not reuse or rename a published ID.
- **Playback:** one clock drives video, voice, captions, and timer.
- **Media:** use native players (AVPlayer, Media3, and HTML video) behind one
  shared interface. Do not write a video decoder.
- **Failure:** if no valid practice exists, return a clear reason. Never
  silently break a sequencing rule.
- **Platforms:** keep platform-specific code behind small interfaces, and
  consider Android, iOS, and web in every change.
- **Text:** put user-facing text in localisation files, not directly in
  interface code.
