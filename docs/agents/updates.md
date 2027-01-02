# Updates and upgrades

Our tools are young and improve quickly. Check for releases regularly, and
upgrade when a new one is available.

## When to check

- At the start of each development session that uses the tool.
- At least once a week while the project is active.
- Before working around a bug or missing feature: it may already be fixed.

## What to check

| Tool | Last reviewed | Check |
|---|---|---|
| [Blood](https://github.com/anomalyco/blood/releases) | v0.0.30 | `blood update --check` |
| Blood agent skill | v0.0.30 | Compare with `skills/blood` at the pinned tag |
| [Bloodshot](https://github.com/anomalyco/bloodshot/releases) | v0.1.2 | `bloodshot update --check` |
| Bloodshot agent skill | v0.1.2 | Compare with `skills/bloodshot` at the matching tag |
| [MakeHuman / MPFB](https://github.com/makehumancommunity/mpfb2/releases) | v2.0.18, data files only | GitHub releases |
| [Blender](https://www.blender.org/download/) | 5.3.1, experiment only | `brew outdated --cask blender` |
| Other packages and platform tools | Not in use | Their release pages |

Bloodshot builds films with its own pinned Blood version, which can be older
than ours. Do not force them to match.

## How to upgrade

1. Read the release notes and list breaking changes that affect us.
2. Upgrade one tool at a time, on its own branch and in its own pull request.
   Never mix an upgrade with a feature.
3. Update the pinned version. For Blood, preview the migration with
   `blood rewrite --to X.Y.Z` before adding `--apply`, and update the agent
   skill to the same version. Before the pin changes, prefix these commands with
   `BLOOD_TOOLCHAIN=local`, and run `blood pkg update` to move the packages too.
4. Run every check in [Testing](testing.md). For Bloodshot, render the same
   stills before and after and compare them.
5. Update the table above and any guide the release makes out of date. Remove
   workarounds that are no longer needed.
6. Open a pull request. If something breaks, stay on the working version and
   record the problem there.

Do not use nightly or development builds unless the maintainer asks. Re-check
licences and service terms when upgrading, because they can change too.
