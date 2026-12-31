# Audio and generated content

See "Making the content" in the
[README](../../README.md#making-the-content) for the plan and the reasons
behind it.

## All generated assets

- Ask before using a paid service, and never commit its API key.
- Generate assets in advance. The app must not call an AI service during a
  practice.
- Save the tool, model version, prompt or script, date, and terms with each
  asset. Keep any provenance metadata or watermark.
- Check the service's current terms before adding its output.
- Treat generated cues as `draft` until a qualified human reviews them.

## Voice

- Generate each cue once per voice, from the same reviewed script and cue ID.
  Regenerate it only when the script or voice changes.
- Store each clip's duration, and check that every voice has a complete set.
- Never clone a real person's voice without written consent.
- Do not commit ElevenLabs audio until the maintainer confirms that
  redistribution is allowed.

## Music

- Do not integrate Spotify or YouTube playback APIs. Let users play music in
  their own app alongside OpenYoga.
- Built-in music must allow redistribution and use with video. Use CC0 or CC BY,
  not NC or ND.
