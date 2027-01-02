# AGENTS.md

Start here if you are an AI coding agent. This file is an index: it holds the
rules that always apply and points to a guide for each topic. Read the guides
that match your task before you start. See [README.md](README.md) for the
product vision and roadmap.

## Current state

This repository contains documentation and two 3D instructor experiments: one in
[Blood](experiments/realistic-instructor/README.md), with its own tests, and one in
[Blender](experiments/blender-instructor/README.md). There is no app, app build, or CI yet. Check that a path or command exists before relying on it, and never
describe planned work as finished.

## Find the right guide

| If you are working on | Read |
|---|---|
| Blood code, packages, or the compiler | [Working with Blood](docs/agents/blood.md) |
| App structure, the generator, or playback | [Architecture](docs/agents/architecture.md) |
| Instructors, 3D scenes, animation, or video | [Realistic video](docs/agents/realistic-video.md) |
| Choosing or adding a 3D person | [Human models](docs/agents/human-models.md) |
| Voice, music, or any generated asset | [Audio and generated content](docs/agents/content.md) |
| A long, visual, or open-ended task | [Working on big tasks](docs/agents/big-tasks.md) |
| Tests or checking your work | [Testing](docs/agents/testing.md) |
| Dependencies, tools, or new releases | [Updates and upgrades](docs/agents/updates.md) |
| Past research, open ideas, or what to do next | [Research and ideas](docs/research.md) |

## Always

1. **Make people look realistic.** Instructors must look and move like real
   people. Stylised or cartoon figures are for technical tests only.
2. **Keep work original.** Down Dog is a reference for general features. Create
   our own instructors, clothing, poses, sequences, scripts, voices, music, and
   artwork, using Blood where possible. Use openly licensed material only when we
   cannot yet make our own well enough, and plan to replace it.
3. **Write everything in Blood.** This includes tools, scripts, tests, and
   experiments, not just the app. Ask the maintainer before committing code in
   any other language. The maintainer accepts Blood's pre-alpha risks. See
   [Working with Blood](docs/agents/blood.md) for the few exceptions.
4. **Stay current.** Check for new releases regularly and upgrade when one is
   available. Follow [Updates and upgrades](docs/agents/updates.md).
5. **Record licences.** Do not add media, models, fonts, music, or data without
   a source, creator, and redistribution licence.
6. **Do not choose the project licence.** That is the maintainer's decision.
7. **Never invent expert review.** New yoga content starts as `draft`. Only a
   named, qualified human reviewer can change that status.
8. **Make no medical claims.** Do not say that a pose treats, cures, or is safe
   for a condition.
9. **Protect privacy.** Practice history and health data stay on the device
   unless the user opts in. Never commit secrets or signing keys.
10. **Keep to scope.** Build for the current roadmap phase. Add no backend,
    account, or analytics unless explicitly requested.

## Working style

- Keep changes small and focused. Explain any new dependency.
- Work on a branch and open a pull request; do not push to `main`.
- Say what changed, how it was tested, and what was not tested. State which
  platforms you actually ran.
- Ask the maintainer before making decisions listed under "Open questions" in
  the README.
- Update the matching guide when you learn something that will help the next
  agent. Keep this file short: put detail in a guide and link to it here.
