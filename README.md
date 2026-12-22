<div align="center">

<sub>ADNAAN KHAN &nbsp; / &nbsp; CODEX SKILLS</sub>

# From first idea to final cut

Four skills I use to sharpen prompts, research YouTube videos, write short scripts, and review edits with sound.

[**Browse skills**](#the-skills) &nbsp; · &nbsp; [**Install**](#install-in-codex) &nbsp; · &nbsp; [**Try a prompt**](#one-idea-four-prompts)

</div>

---

## The skills

| Start with | Pick a skill | What you get |
| :--- | :--- | :--- |
| A vague ask | [**Delusional**](./delusional/SKILL.md) | Three rewrites of the same prompt at rising levels of ambition. Each one spells out how to check the result. |
| A YouTube channel | [**YouTube Content Engine**](./youtube-content-engine/SKILL.md) | A batch of 10–15 ideas based on unusually strong performers, a publishing calendar, and fact-checked scripts for Google Docs. |
| A voice note, link, or draft | [**ShortFormScriptWriter**](./ShortFormScriptWriter/SKILL.md) | Two or three hooks to choose from, then a script for a Reel, TikTok, or Short with pauses and editing cues. |
| A rough cut | [**Unslop Video**](./unslop-video/) | Timecoded notes on where to trim, where to hold, and how sound carries a cut. You can approve a plan for a separate revision. |

## Install in Codex

With Git and Node.js installed, run this in your terminal to add **Unslop Video** across projects.

```sh
npx skills add adukhan98/skills --skill unslop-video --agent codex --global
```

To install another skill, replace `unslop-video` with `delusional`, `youtube-content-engine`, or `ShortFormScriptWriter`. Open a new Codex session and type `$` followed by the skill name.

> [!NOTE]
> **YouTube Content Engine** is set up for my channel. Review the [sources, output paths, and budget](./youtube-content-engine/references/sources-config.json) before your first run. Live research uses paid `treg` calls. Google Docs export requires an authenticated `gdrive` CLI.

## One idea, four prompts

Imagine you’ve built an AI agent that books the same meeting twice. Here’s how I’d approach that story. Each prompt works on its own.

#### 01 &nbsp; / &nbsp; Raise the bar

> Use `$delusional` to rewrite “Explain why my AI agent booked the same meeting twice.” What would it take to prove the cause?

#### 02 &nbsp; / &nbsp; Find the angle

> Use `$youtube-content-engine` to research videos about AI agents failing in production. Which ones beat their channel’s usual views? Show me the evidence and pitch an angle those videos missed.

#### 03 &nbsp; / &nbsp; Write the opening

> Use `$ShortFormScriptWriter` to turn this into a 30-second Reel. I have a screen recording of two identical calendar invites. Give me three hooks before you write the script.

#### 04 &nbsp; / &nbsp; Check the reveal

> Use `$unslop-video` to watch the attached cut with sound. Can you spot the second invite before I say “twice”? Tell me exactly where to hold the shot or move the line.

---

<div align="center">

[Script examples](./ShortFormScriptWriter/examples/core_examples.md) &nbsp; · &nbsp; [Research protocol](./youtube-content-engine/references/deep-research-protocol.md) &nbsp; · &nbsp; [Editing guide](./unslop-video/README.md)

</div>
