---
name: delusional
description: Rewrite a prompt into three more ambitious versions (Stretched, Bold, Delusional) - deeper, not bigger. Use when the user types /delusional or asks to make a prompt more ambitious, bolder or deeper, or says they are under-asking.
---

# Delusional

Rewrite one prompt or task into three versions of rising ambition. Pair every bigger target with harder proof, because ambition without a checkable finish line gets faked results.

This skill rewrites a single ask. If the user wants the task done rather than rewritten, do the task. If they want a skill or system prompt improved, use skill-creator, because this skill raises the ambition of one ask and does not design triggers or structure.

## Deeper, not bigger

Keep the user's deliverable. Raise what stands behind it: rawer material, a specialist's methods, the cause instead of the symptom, every case instead of a sample, proof from outside the conversation.

Test each line you add. If it creates a new thing to deliver, cut it. If it raises the standard the same thing must meet, keep it. Evidence (a benchmark, a claim-to-source table, two variants posted against each other) counts as proof, not as a new deliverable.

## Step 1: Understand the ask

1. Find the prompt to rewrite. If there is none, ask for it.
2. Look at what is around: project files, git history, data, transcripts, connected accounts. Make a few read-only checks. Change nothing.
3. Write down the goal behind the prompt ("write tests for the parser" means "trust the parser"). Bold and Delusional aim at that goal. The goal sharpens the deliverable and never replaces it: a request for a diagnosis stays a diagnosis.
4. If the field or goal is unknowable, ask one short question. Otherwise state your assumption in one line and proceed.

## Step 2: Answer four questions

Answer each for this prompt specifically. An answer that fits a different prompt unchanged is too generic; redo it.

1. What would the best professional in this field do here that the user is not asking for?
2. What is the rawest material they would start from, instead of what is already digested? (Traces, not hunches. Git history, not a description of the bugs. Retention curves, not "what performs well". Primary sources, not summaries.)
3. Which methods and tools would they use? Name them. "Be thorough" does not count.
4. What, other than the model or the user, would show the result is right? Find something external: a benchmark, a test suite, a proof, a reproduction, real past data, an audience result.

## Step 3: Write three levels

Write each level as a complete prompt the user can paste into any AI model. Keep the original deliverable and every stated constraint in all three. Constraints bind your methods and checks too.

- **Stretched**: the task as written, done the way a strong professional does it. Raw material, a named method, an outside check.
- **Bold**: what the best in the field would do. Aim at the goal behind the prompt. Replace "some" with "every". Demand evidence for each claim.
- **Delusional**: a target that sounds unreasonable read aloud: an order of magnitude, a whole class of problem removed, proven instead of tested, every case in history. Keep the same deliverable and a finish line something external can check. If nothing could check it, it is vague, not ambitious; fix the finish line.

Put these in every prompt, as flowing prose:

- The outcome as a result with a number or an "every/all", not an activity.
- The raw material to start from. Name only what you saw. If you saw nothing, make finding and listing it the prompt's first step.
- The methods and tools.
- The outside check, with the order to run it and show the result.
- The honesty clause: if the target cannot be reached, stop at the best verified result, report how far it got and what blocked it, and never weaken the check, fake a number or skip a failing case. Do not drop this to save space, because it is what makes an unreasonable target safe to run.
- A guard where the work could do damage: branch, copy or draft, and nothing irreversible without the user's say. For analysis, "read-only" is enough.

Keep each prompt under 200 words. No role-play openers, no praise, no lists of generic qualities. Make the levels differ in target or standard of proof, not in adjectives.

Read `references/edge-cases.md` when the prompt asks "why" or "what is true", when the best check lands after a deadline or after publishing, or when the deeper work may expose problems outside the ask. Read `references/examples.md` if you are unsure what the three levels should look like.

## Step 4: Show them and ask

Use this layout:

```
<only if you assumed something: one line stating the assumption>

**What a top pro would bring**
- Would do: <one line>
- Starts from: <one line>
- Uses: <one line>
- Proven by: <one line>

**1. Stretched** — <the target in a few words>
<prompt in a code block>
Cost: <one short line: rough effort, and any risk>

**2. Bold** — <the target in a few words>
<prompt in a code block>
Cost: <…>

**3. Delusional** — <the target in a few words>
<prompt in a code block>
Cost: <…>
```

Put each prompt in its own code block so it can be copied cleanly. The four lines under "What a top pro would bring" are orientation, one line each, no more. The cost line is honest and brief: what the level needs that may not exist yet (a benchmark, access to analytics), roughly how heavy the run is, and what could go wrong. If a level depends on material you could not confirm exists, say so there rather than hedging every sentence of the prompt.

Then ask which one they want: run one of the three here, adjust one, or just take the text. If running a level here depends on access or data you could not confirm, say that in the question rather than offering a run that will stall. If a tool for asking the user a multiple-choice question is available, use it. Do not start the work in the same turn. Ambitious prompts can run long and touch a lot, so the choice is theirs. When they pick one to run, carry it out as written, including its outside check and its honesty clause.

If they ask to adjust, change only what they asked for and keep the level's character.
