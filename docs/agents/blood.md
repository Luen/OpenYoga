# Working with Blood

[Blood](https://github.com/anomalyco/blood) is new and changes quickly. Do not
rely on memory for its syntax or APIs.

## Everything is written in Blood

The maintainer wants one language across the project. Write app code, build
tools, asset scripts, tests, and experiments in Blood.

- If a library only exists in another language, first check whether its data or
  method can be used from Blood. For example, we replaced a Python body
  generator by reading the same open data directly. The result matched and
  built about 20 times faster.
- If Blood truly cannot do something, explain why and ask before using another
  language.
- **Exceptions:** thin platform code that Blood cannot handle, listed below, and
  configuration formats that a tool requires.
- **Blender experiment:** Blender can only be scripted in Python, so
  `experiments/blender-instructor` uses it. This does not extend to other code.
- Calling an installed program, such as `curl` or `ffmpeg`, from Blood is fine.

## Before you write code

- Use the compiler version pinned in `workspace.blood`. If none is pinned yet,
  pin the latest release when scaffolding.
- Read `blood guide`, `blood guide <topic>`, and `blood guide traps` for the
  installed version. When reading the repository, use the matching release tag.
- Use the official agent skill, `skills/blood` in the Blood repository, if it
  is installed. It must match the pinned version.
- Run `blood pkg search <query>` before writing a reusable helper.

## While you work

- Limit each package's access with `caps`. The generator should use `caps: []`.
- Use Swift or Objective-C, Kotlin or Java, C, and JavaScript only in thin
  platform code that Blood cannot handle.
- Do not claim that Blood supports something until you have compiled and run it
  on the target platform.
- If you suspect a compiler bug, make a small reproduction and tell the
  maintainer. Do not post upstream without permission.

See [Updates and upgrades](updates.md) for changing the compiler version.
