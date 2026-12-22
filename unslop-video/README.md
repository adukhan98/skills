# Unslop Video

Unslop Video is a Codex skill that reviews rough cuts with sound and gives you a timecoded plan for what to trim, what to hold, and what to leave alone. It compares both sides of a cut to see where the viewer is looking, what they expect next, and whether the sound helps them follow the action.

## Install in Codex

With [Node.js and npm](https://nodejs.org/) and [Git](https://git-scm.com/downloads) installed, run this command in your terminal.

```sh
npx --yes skills add adukhan98/skills --skill unslop-video --agent codex --global --yes
```

The [Skills CLI](https://github.com/vercel-labs/skills) installs only Unslop Video for your user account across projects. Open a new Codex session, attach a video or point to a local file, and mention `$unslop-video`.

## What you get

- **Pacing and story.** Find repeated steps, protect a pause that changes the meaning of a line, and give a reveal time to land.
- **Motion and focus.** Check where the eye lands across a cut. Decide whether a zoom, transition or color change helps the viewer see something important.
- **Sound.** Check whether an action lands on the beat, a cue leads into the next shot, or one continuous movement sounds like several separate events.

A typical note looks like this.

> **00:02.000 · Keep the picture. Move the click.** The button depresses at 2.000 s, but the click arrives at 2.200 s. Move just the click six frames earlier at 30 fps. Leave the confirmation chime on the result.

**You control the edit.** A review gives you notes only. An edit request starts with a timecoded plan and waits for your approval. Once you approve, or explicitly ask to render right away, Codex can make a separate cut and check the export when the necessary tools and media are available.

## Example prompts

**Review a reel**

> Use $unslop-video to watch this reel with sound. Give me the three cuts you'd change first, with timestamps. Which pause would you keep, and why?

**Tighten a product demo**

> Use $unslop-video to plan a 15-second cut of demo.mp4. Make sure someone watching on mute can see what changed. Flag any zooms or captions that compete with the result.

**Fix sound across a scene**

> Use $unslop-video to review the car pass at 00:12–00:18. It sounds like the car arrives three times. Show me where the sound should start, peak and fade across the three angles.

**Study a reference**

> Use $unslop-video to break down the transition at 00:23. What pulls my eye into the next shot? What would I lose if I removed the effect, and when would a straight cut work better?

**Render an approved plan**

> Use $unslop-video to apply only the two timing fixes I approved. Save a separate MP4 at the original resolution and frame rate. Check both edits with sound and report the new timestamps.

## Inside the skill

The [16 editing studies](references/choices.md) include timestamped source examples, why each choice works, and when to skip it. The optional [timing inspector](scripts/inspect_cut.py) uses Python 3, FFmpeg and FFprobe to check local frame timestamps and audio peaks. For the complete workflow, see [SKILL.md](SKILL.md).
