# Working with Blood

[Blood](https://github.com/anomalyco/blood) is new and changes quickly. Do not
rely on memory for its syntax or APIs.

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
