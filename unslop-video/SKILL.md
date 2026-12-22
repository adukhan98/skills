---
name: unslop-video
description: Review rough cuts with sound, plan precise video edits and execute approved revisions. Use when a reel, demo, essay or cinematic sequence drags, feels overedited, loses the eye or sounds out of sync, or for cut-by-cut reference analysis. Covers timing, story, transitions and sound. Skip for transcription alone, format conversion or unrelated script copy.
---

# Unslop Video

Decide what the viewer should notice, understand or feel next. Prefer the smallest change that gets them there. A face thinking, a readable product state or a sound dying away can be the action. If the cut already works, say what to protect.

## Choose the right deliverable

- **Review or reference study.** Give findings only. For each requested example, compare both sides, identify what draws us across, explain why it works, what removal costs, when to skip it and the symptom to look for elsewhere. Flag inaccessible items individually and continue. Distinguish a demonstrated choice from your adaptation.
- **Edit request.** Inspect first. Present a timecoded plan and **stop for approval** before changing a timeline, mixing new assets or rendering anything, including previews and A/B variants. “Edit this”, urgency and creative discretion still call for a plan. Ask one focused question about proceeding. Read-only playback, frame inspection and measurement are fine.
- **Approved changes or explicit “render now / skip the plan”.** Carry out that scope directly. Do not ask again. If only part was approved, limit work to it. Preserve originals and deliver a separate revision. If execution is unavailable, state the obstacle and give the usable decisions.
- **Script, board or notes only.** Work in named beats or supplied times. Label proposed timing. Never manufacture source frames, shot coverage, audience reactions or listening results.

## Read the sequence before fixing a cut

1. Play the requested span at normal speed with sound where possible. For long pieces map the story turns, then inspect joins with their setup and aftermath. For every-cut requests account for every boundary. Distinguish continuous playback, sampled frames, heard audio and transcript-only evidence. A visible waveform cannot tell you how something sounds.
2. Identify the promise, turn and payoff. If the payoff is missing, fix shot selection or order first. In a reel, preserve the speaker's thought and the listener's response. In a demo, show the initial problem, action and verifiable changed state. In a scene, protect viewpoint, geography and when we learn something. Never fabricate a reaction, product result, causal link or comparison.
3. At each relevant join, find **A’s last useful change → B’s first useful change**. What does A make the viewer expect? Where are their eyes in each frame? Check position, size, screen direction and travel over equal time. Listen for the cue, attack, strongest moment and tail. Can a sound from B draw us in early (J-cut), or A finish over B (L-cut), without changing who said or did what?
4. Test removal in context. Imagine the plain join, then compare with and without the choice when available and authorized. Match listening levels. Would we lose meaning, orientation, an audible event or time to read? Does a pause change the line? Separate predictions from tests performed. Never claim an A/B from a single version.

## Decide what earns a change

Choose the relevant example in [the 16 editing studies](references/choices.md) when diagnosing a problem. Each includes the reference, a transferable test and an exception. No need to open external links to apply them.

- **Pacing and story, 01–05.** Compress repeated work. Time the action's arrival. Break an established rhythm for a joke. Protect a meaningful pause. Make one feature motivate the next.
- **Motion and focus, 06–11.** Motivate the look. Match an eye target. Carry velocity before settling for type. Protect detail in light. Verify identity. Separate distracting color from brightness.
- **Sound, 12–16.** Test effects alone when stems exist. Let location sound take over. Keep a pulse for decorative accents. Let the tail ring. Count physical events across angles.

When choices compete, protect truth and intelligibility, then attention and physical sync, then style. Try a hold, subtraction, trim, reordering or sound adjustment before adding motion. Require a specific reason for a push, caption animation, flash, overlay or hit. If the subject already moves or the audience is reading, leave the frame quiet unless a change guides them to something they would miss. Avoid repeating a treatment just because another beat used it.

## Make the notes executable

Lead with the highest-impact decision. For a short plan, a compact list works. For dense edits, use a table with **source time / A → B / keep or change / picture and sound / reason and check**. Include the proposed runtime when known. Identify essential fixes and good holds. Group routine repetitions unless the user wants each cut. No quota of changes.

- Name the timebase once, usually elapsed source time from file start. Separate source and revised times after trims. Respect locked tracks, natural speech, available handles and downstream captions. If a shot needs six frames of preparation, start it six frames before the accent only if the outgoing information survives. Consider a split edit. If the reveal itself is the accent, cut on it.
- Use measured timestamps for variable frame rate. Give frame numbers only with a known origin and frame mapping. State the convention for exact trims, e.g. zero-based, start included and end excluded. With a mixed master, identify a suspect sound and what to test. Do not promise isolated control of overlapping sources.
- For an uncertain local seam, optionally run `python3 scripts/inspect_cut.py "clip.mp4" --at 12.40 --radius 0.3` from this skill folder, with FFmpeg and FFprobe installed. Omit the time for stream metadata. It prints file-relative frame times, proxy brightness changes and 10 ms audio peaks for the first picture and audio streams. Confirm candidates by looking and listening. A peak need not be the onset. Do not use a proxy as proof of a color grade.

## Verify an approved edit

Decode the delivered file. Check requested duration, dimensions, frame rate or cadence, tracks and sync. Inspect both sides of changed joins, the final frame and audio tail. Replay in context at normal speed with sound. Check muted readability for demos and count events audio-only when relevant. Check first and last cues after ripple changes. Compare with the approved plan, correct deviations within scope, then report what changed, what was checked and any limitations. Only provide a render link when the file exists.
