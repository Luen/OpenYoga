# Testing

Once code exists, add tests with each behaviour change.

## Generator

Use Blood's property tests to cover many seeds and check:

- every transition is allowed;
- left and right sides are balanced where required;
- total time is within the documented tolerance;
- excluded poses never appear;
- the same inputs give the same output;
- impossible settings return a useful error.

## App

- **Playback:** test pause, resume, skip, and seek.
- **Interface:** test semantics, text scaling, and keyboard use.
- **Platforms:** build and run each affected platform. Passing `blood test` does
  not show that the Android, iOS, or web app works.

## Video

- Look at rendered frames at full size, including the most extreme pose.
- Watch the whole clip and each join.
- Measure foot sliding and key joint angles against the source movement.
- Review against [Realistic video](realistic-video.md).

## Commands

After the Blood workspace is created, run these from its root:

```sh
blood check
blood lint
blood test
```

Add exact platform commands here when the project is scaffolded.
