# Examples

These show the shape. Write fresh prompts for the ask in front of you; do not adapt these. They assume the material they name was confirmed to exist. When it was not, make finding it the prompt's first step.

## Code

**Original:** "make the dashboard load faster"

- **Stretched:** "Profile the dashboard's load in the browser and on the server, find the three biggest costs from the traces (not from reading the code), fix them, and show before/after timings from the same profile run on the same data. If a fix does not show up in the numbers, revert it."
- **Bold:** "Get the dashboard's load under one second at the 95th percentile on the largest real account. Start from production traces and query logs, build a repeatable benchmark first, then work down the flame graph until the target is met. Every change must show its gain on the benchmark and pass the existing tests. If you stall above one second, stop and report the remaining costs and what each would take."
- **Delusional:** "Make the dashboard load 100x faster on the largest real account. Build a repeatable benchmark first and treat it as the only judge. Question the architecture, not just the queries: what is computed on load that could be computed once? Work on a branch; all existing tests must pass. Report the benchmark after each change. If 100x is out of reach, stop at the best verified number and say exactly what stands between it and 100x. Do not change the benchmark to hit the target."

## Content

**Original:** "write a hook for my reel about AI resume tools"

- **Stretched:** "Write five hooks for my reel on AI resume tools. Before writing, read the transcripts of my last ten reels and their retention at 3 seconds, and say what the best three openers had in common. Each hook must be sayable in under 3 seconds and you must name which past pattern it uses."
- **Bold:** "Find the hook most likely to hold viewers past 3 seconds on my reel about AI resume tools. Start from the raw retention curves and comments of every reel I have posted, plus the top 20 reels on this topic from other creators. Work out what the openers that held viewers share and what the ones that lost them share. Write ten hooks, score each against those findings, and give me the top two to post as an A/B pair so the audience decides."
- **Delusional:** "Give me a hook for this reel that beats the 3-second retention of every reel I have ever posted. Start from every retention curve and comment on my account and the top 50 reels on this topic. Build a written model of why people stay or leave in the first 3 seconds, test it by checking it would have ranked my past reels correctly, and only then write hooks. Give me two versions to post against each other; the retention numbers decide, not you or me. If my past data cannot support a model, say so and say what data would."

## Research

**Original:** "summarise the research on creatine and cognition"

- **Bold:** "Tell me what the evidence actually supports about creatine and cognition. Work from the primary trials, not from reviews or articles: list every randomised trial you can find, with sample size, dose, duration, population, outcome measured, and effect size. Separate sleep-deprived or older subjects from healthy rested adults. For each claim in your summary, cite the trials behind it and state how confident the evidence allows us to be. Then check your conclusions against the two most recent meta-analyses and explain any disagreement. Where you could not read a full paper, say so."
