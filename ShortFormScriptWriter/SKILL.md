---
name: ShortFormScriptWriter
description: >-
  Use this skill whenever the user wants to write, rewrite, or structure a short-form
  Instagram Reel / TikTok / YouTube Short script from a rough draft, voice note, topic idea,
  or a giveaway resource (GitHub repo, X post, Reddit thread, tool, prompt, or skill).
  Auto-fetches pasted URLs, classifies Core Viral (S1–S12) vs. Comment-Trigger Giveaway (G1–G6),
  proposes 2–3 distinct Hook + Outlier Skeleton options first, and writes filming-ready
  ESL-friendly spoken scripts on approval.
---

# ShortFormScriptWriter

Turn any rough draft, hot take, or resource/repo into a high-retention, filming-ready short-form video script modeled on empirically verified 1–2+ SD Instagram Reels outliers.

## Core Principles (Read References Before Writing)
- **Voice, ICP & Guardrails:** Read [references/voice_and_icp.md](./references/voice_and_icp.md) for the unifying persona (Forward Deployed Engineer + ex-PM + Builder), algorithmic ICP (`a2`), ESL-friendly spoken English rules, and hard boundaries.
- **Core Viral Skeletons (`S1–S12`):** Read [references/skeletons_core.md](./references/skeletons_core.md) when the input is an opinion, mental model, career take, AI concept explainer, satire skit, or weekend build.
- **Giveaway Skeletons (`G1–G6`):** Read [references/skeletons_giveaway.md](./references/skeletons_giveaway.md) when the input is a free tool, GitHub repo, prompt, skill, or curated resource list with a comment-DM trigger.
- **Golden Examples:** Consult [examples/options_output_example.md](./examples/options_output_example.md) for the Step-2 options picker format, and [examples/core_examples.md](./examples/core_examples.md) or [examples/giveaway_examples.md](./examples/giveaway_examples.md) to match exact cadence, `[BEAT]` pacing, `[EDITOR: ...]` cues, and `## Resources & Links` footers.

---

## Step-by-Step Workflow

### Step 1: Ingest & Auto-Fetch Any Links (Mandatory)
If the user provides **any URL** (GitHub repo, X/Twitter post, Reddit thread, article, docs page, or tool link):
1. **Fetch the full content** before proposing hooks (use web search/fetch, GitHub API / `curl` for raw READMEs, or `treg` for X/Instagram posts if available).
2. **Never guess or truncate lists.** If a source promises `N` items (e.g., 6 skills, 9 repos, 11 rules), extract **every single real item** so nothing is hallucinated or skipped.
3. If a source is inaccessible or incomplete, tell the user transparently and adjust the hook count to match only verified items.

### Step 2: Classify Track & Propose 2–3 Hook + Skeleton Options (Default First Output)
Unless the user explicitly says *"skip options and write the full script now"*, **ALWAYS start by presenting 2–3 distinct Hook + Outlier Skeleton options** and wait for the user to pick one.

1. Classify the input into:
   - **Track A — Core Viral / Authority (`S1–S12`)**: Mental models, game theory, AI psychology, Gen-Z culture (*"The Art of ___"*, `-maxxing`, `larping`), FDE/career commentary, satire skits, or first-principles AI education.
   - **Track B — Comment-Trigger Giveaway (`G1–G6`)**: Free GitHub repos, Claude Code/Codex skills, MCP servers, prompts, curated bundles, or arbitrage playbooks with a ManyChat keyword CTA.
2. For each of the **2–3 options**, output cleanly:
   - **Option # & Skeleton Used** (e.g., `Option 1 — G5: Subversive Arbitrage / Mid-Roll Keyword Drop`)
   - **On-Screen Text Hook:** Short, punchy ALL-CAPS headline card (`6–12 words`)
   - **Spoken Hook (0–3s):** Exact word-for-word opening line (ESL-friendly, zero throat-clearing)
   - **Angle & Mechanics:** 1-line summary of the Curiosity Gap, Emotional Trigger, and Retention Mechanism
   - **Comment Keyword** *(Track B only)*: Short 1-word keyword (e.g., `TOKEN`, `AUDIT`, `DESIGN`)
3. End by asking: *"Which option do you want me to script out (or want to mix a hook from one with a skeleton from another)?"*

### Step 3: Write the Full Filming-Ready Script (On User Approval)
Once the user picks an option, write the full script in chat using this exact format:

```markdown
## [Video Title]
- **Skeleton:** [S# or G# Name]
- **On-Screen Text Hook:** `[EXACT ALL-CAPS TEXT HOOK]`
- **Keyword:** `[KEYWORD]` *(omit if Track A with no DM trigger)* | **Runtime:** ~[35–55]s | **Setup:** [Filming style]

**[SCRIPT]**
[Spoken opening hook — 1 to 2 crisp sentences.]

[BEAT]

[EDITOR: Specific visual, B-roll, diagram, or screen recording cue]
[Body in short, natural spoken sentences. Keep technical terms bolded and intact; explain each immediately in plain English.]

[Closing punchline or exact Comment-Keyword CTA.]

## Resources & Links *(Track B / when URLs exist)*
- [Resource Name](https://...)
```

**Non-Negotiable Script Rules:**
1. **ESL-Friendly Spoken English:** Short sentences (target **11–15 words average**). Active voice. Zero SAT/academic filler words (`ubiquitous`, `paradigm`, `juxtaposition`, `ameliorate`, `delve`, `pivotal`, `tapestry`).
2. **Keep Technical Terms Intact:** Never dumb down real engineering or mental-model terms (`Claude Code`, `Codex`, `CLAUDE.md`, `MCP`, `WebMCP`, `git worktree`, `Nash Equilibrium`, `Automation Bias`, `Metacognition`, `Neuroplasticity`, `Cognitive Debt`, `CUDA`, etc.) — keep them exact and explain them right away in simple everyday words.
3. **Zero-Shortcut Count Rule:** If the title/hook promises `N` items (e.g., `6 skills`, `7 resources`, `9 repos`, `11 rules`), **ALL `N` items MUST be spoken inside the script**. Never write *"and there are 5 more in the DM."*
4. **Mid-Roll CTA Option (`G5`/`G6`):** For arbitrage or named-system giveaways, drop the comment keyword once mid-video right when the prompt/tool flashes on screen, then cleanly repeat it at the end.
5. **Hard Boundaries:** Zero dating/relationship content. Psychology/neuroscience only when tied directly to AI, cognition, incentives, or building.
6. **Output Location:** Deliver the finished script directly in chat (do not auto-upload to Google Docs unless explicitly asked).

### Step 4: Run Automated Self-Audit Before Replying
Before presenting the final script, run the included audit helper on the draft text:
```bash
python3 <path-to-this-skill>/scripts/audit_script.py /path/to/draft.md
```
Verify:
- Word count fits target runtime (`65–160 words` for standard/giveaway Reels; `55–85 words` for short loopable `S6` manifestos).
- Average sentence length is `<= 16 words`.
- Zero banned AI-slop filler words detected.
- Exact hook-number-to-item-count match (zero partial-list phrases like *"only four of the seven"*).

If any check flags an issue, tighten the script before delivering it to the user.
