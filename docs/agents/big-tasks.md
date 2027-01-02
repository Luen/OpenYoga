# Working on big tasks

Read this before long or visual work, such as a new instructor, film, or screen.
It adapts [six tips from Anthropic](https://www.instagram.com/p/Dha5JJeoOyv/) for
working with Claude, shared by the maintainer. They suit any AI agent.

## How to work

1. **Start from a short idea.** Write the goal in one or two sentences. If you
   can't, ask the maintainer what they want.
2. **Know what will be looked at.** List the details that would make the result
   look wrong. For our films, these are the face, hands, knees, skin, hair, and
   how the clothes move.
3. **Agree how to work together.** Find out whether the maintainer wants to give
   notes along the way or see it at the end. When a small question comes up, make
   your best choice and flag it for review. Still ask first wherever
   [AGENTS.md](../../AGENTS.md) says to.
4. **Make a rough version, then keep looking.** Study the real thing first. After
   every change, zoom in, compare, fix what looks wrong, and look again.
5. **Get a second opinion.** It is easy to be too kind to your own work. Treat
   "finished" as a first draft. Show someone with fresh eyes what was asked for and
   what was made, and ask what needs the most work. This can be the maintainer or
   a new AI chat. Then do another full pass.
6. **Say what is still rough.** At the end, list what still looks wrong, what you
   could not check, and where the maintainer should look first.

## What this project has taught us

- **The maintainer's eye is the real test.** An early film passed every automatic
  check, and the maintainer still said it didn't look real.
- **Look at the newest files.** A build once stopped halfway, and we judged
  pictures that mixed old and new parts. Stop when a build fails.
- **Look from every side.** Her back and seat had faults that the front view hid.
- **Use quick previews.** Clay pictures take about 5 seconds and a full film takes
  hours. Fix the shape before rendering.
- **A still is not a film.** Watch the whole clip before calling movement good.
- **References are for learning.** Don't copy, trace, or import them. See
  [Realistic video](realistic-video.md).

## A starting prompt

The maintainer can adapt this for a new task:

> [Your idea in a sentence or two.]
>
> I will look closely at [the details that matter most]. Work on your own, make
> sensible choices, and list them for me at the end.
>
> Study how the real thing looks, then make a rough version. Zoom in, compare, fix
> what looks wrong, and repeat. When you think it is finished, treat it as a first
> draft: I will bring notes for another pass.
>
> Finish by telling me what still looks rough and what you could not check.
