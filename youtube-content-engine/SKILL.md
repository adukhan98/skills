---
name: youtube-content-engine
description: >-
  Run Adnaan's bi-weekly end-to-end YouTube content research, outlier analysis,
  multi-agent deep research fact-checking, 10-to-15 video idea discovery,
  calendar planning, plain-English ESL-friendly scriptwriting, automated
  readability audit, and Google Docs publishing pipeline using treg and gdrive.
  Use whenever the user asks to run the YouTube content engine, refresh video
  ideas from YouTube/X/Reddit/HN/Substack, do bi-weekly channel/outlier
  research, or generate a new batch of filming-ready scripts in Google Docs.
---

# YouTube Content Engine (Bi-Weekly Discovery → Verified Plain-English Scripts → Google Doc)

A repeatable, zero-input-required content pipeline for Adnaan's **"Production-Grade, Anti-Hype AI Engineer"** YouTube channel. Every run discovers **10 to 15 fresh, non-duplicate video ideas** (default **12**) from live YouTube, X, Reddit, Hacker News, and Substack/paper signals, verifies every claim against primary sources, writes complete filming-ready scripts in natural ESL-friendly spoken English, audits every script automatically, and uploads a formatted Google Doc.

## Reference Files (Read Before Generating Content)
- **Sources & Config:** [sources-config.json](./references/sources-config.json) — 15 benchmark YouTube channels, Reddit subreddits, X/YouTube/Substack queries, output root, topic history path, and `treg` budget cap (\$1.00/run; typical spend ~\$0.10–\$0.20).
- **Voice, Hooks & Plain-English Rules:** [voice-and-style-guide.md](./references/voice-and-style-guide.md) — exact v3.0 Hook/Body/Ending rules, banned jargon list, and first-use technical-term gloss rules.
- **Fact-Check Workflow:** [deep-research-protocol.md](./references/deep-research-protocol.md) — parallel multi-agent primary-source verification rules.

---

## Execution Pipeline (7 Steps)

Set `RUN_DATE=$(date +%Y-%m-%d)` and `RUN_DIR="$HOME/Desktop/Content Research/runs/$RUN_DATE"` (or override if the user requests a different path).

### Step 1: Pre-Flight Checks & History Load
1. Check `treg balance` (`~/.local/bin/treg balance`) and verify `gdrive --version` is available and signed in.
2. Read [sources-config.json](./references/sources-config.json) and load the persistent topic registry at `~/Desktop/Content Research/topic-history.json`. Note every past title/angle so zero ideas are repeated.
3. Unless the user specifies a count between 10 and 15, target **12 fresh videos** split cleanly across the 4 pillars:
   - **Pillar 1 — Production AI Workflows & Builds (4 videos)**
   - **Pillar 2 — Evidence-Backed AI & Mind Essays (3 videos)**
   - **Pillar 3 — Live Experiments, Audits & Stories (3 videos)**
   - **Pillar 4 — Career Reality & Builder Roadmaps (2 videos)**

### Step 2: Live Multi-Source Discovery via `treg` (~$0.05–$0.08)
Run the discovery helper to pull fresh uploads from all 15 benchmark channels, broader YouTube outlier searches, Reddit, X, Substack/web, and Hacker News (free):

```bash
python3 ~/.gemini/config/skills/youtube-content-engine/scripts/discover_all.py \
  --out-dir "$RUN_DIR" --days 14 --transcripts-per-channel 1 --max-transcripts 20
```

Read `$RUN_DIR/data/discovery_digest.md` to spot surging tools, viral builder debates, fresh studies, and high-multiplier YouTube breakouts.

### Step 3: Pull & Analyze Verbatim Breakout Transcripts (~$0.03–$0.05)
Fetch timed transcripts for the highest-multiplier recent videos queued in Step 2 and extract 0:00–0:30 spoken hooks, bridges, speaking pace (WPM), and endings:

```bash
python3 ~/.gemini/config/skills/youtube-content-engine/scripts/fetch_transcripts.py \
  --out-dir "$RUN_DIR"
```

Read `$RUN_DIR/data/transcripts_digest.md` and write `$RUN_DIR/01-TREND-AND-HOOK-ANALYSIS.md` summarizing the top fresh outliers across YouTube, X, Reddit, HN, and Substack plus any new hook/packaging shifts.

### Step 4: Invent & Deduplicate the 10–15 Video Slate
Compare fresh signals from Steps 2–3 against `topic-history.json`:
- Discard any topic that overlaps a previously scripted angle (unless a major verified new chapter justifies an explicit update).
- Draft **12 fresh candidate videos** (or 10–15 as requested) balancing small-channel breakout packaging (countdowns, live stress-tests, named studies, borrowed-authority teardowns) with Adnaan's anti-hype production-engineer edge.
- Save the prioritized slate and filming order in `$RUN_DIR/03-CALENDAR-AND-IDEA-SLATE.md`.

### Step 5: Parallel Multi-Agent Deep Research Fact-Check
Follow [deep-research-protocol.md](./references/deep-research-protocol.md):
- Spawn **3 to 4 parallel `research` subagents** covering the technical releases, primary academic papers, labor/business data, and Reddit/HN counter-arguments needed for the 12 selected videos.
- Synthesize all verified findings (with clickable primary URLs and an explicit **Unresolved & Caveats** section) into `$RUN_DIR/02-DEEP-RESEARCH-EVIDENCE-DOSSIER.md`.
- Cut or adjust any candidate idea whose core claim turns out to be unverified or debunked.

### Step 6: Write All 10–15 Plain-English Filming-Ready Scripts
Follow [voice-and-style-guide.md](./references/voice-and-style-guide.md) strictly:
- Spawn **2 to 3 parallel `self` subagents** (4–6 scripts each) to write complete word-for-word spoken scripts into `$RUN_DIR/scripts/01-<slug>.md` … `12-<slug>.md`.
- Every script MUST use calm, everyday conversational English (10–18 words avg sentence length, zero semicolons, zero em-dashes, zero SAT jargon/tricky idioms), keep every real technical term with a 5–8 word plain-English gloss on first use, tag personal receipts with `[SWAP FOR YOURS: ...]` and unmeasured test results with `[RESULT: fill in after filming]`, rotate opening hook archetypes, include one bare `"Subscribe for more."` at ~30–35%, and omit any commercial offer on sensitive health/mental-health topics.

### Step 7: Automated Audit, Google Doc Publish & Final Report
1. **Run the mandatory quality gate** (must exit 0 — fix any failing script before publishing):
   ```bash
   python3 ~/.gemini/config/skills/youtube-content-engine/scripts/audit_scripts.py \
     --scripts-dir "$RUN_DIR/scripts"
   ```
2. **Compile, upload to Google Docs, and update `topic-history.json`:**
   ```bash
   python3 ~/.gemini/config/skills/youtube-content-engine/scripts/publish_gdoc.py \
     --run-dir "$RUN_DIR" --run-date "$RUN_DATE"
   ```
3. Write `$RUN_DIR/00-RUN-SUMMARY.md` and report to the user:
   - Direct clickable **Google Doc link**
   - Top 3 time-sensitive videos to film first this week
   - Local run folder links (`01`, `02`, `03`, `scripts/`)
   - Exact `treg` spend for the run and remaining `treg balance`.

---

## Customizing Sources Over Time
To add/remove benchmark YouTube channels, subreddits, or X/Substack search queries, edit [sources-config.json](./references/sources-config.json) directly—no code changes required.
