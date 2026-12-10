# Multi-Agent Deep Research Verification Protocol

Adapted from Google Gemini's `demolab/skills/deep-research` workflow for bi-weekly YouTube content fact-checking.

## Workflow
1. **Decompose into 3–4 non-overlapping verification tracks** based on the newly discovered candidate video slate:
   - **Track A — Technical Tools, Releases & Benchmarks:** Verify exact release dates, pricing, changelogs, repo star/architecture facts, and real production failure modes for any tool/workflow videos in the slate.
   - **Track B — Primary Studies & Academic Papers:** Verify exact authors, year, sample size (`N`), methodology caveats, and primary URLs (arXiv, journals, lab blogs) for any cognition/learning/science/AI-behavior claims.
   - **Track C — Labor Market, Business & Industry News:** Verify official primary sources (Stanford, NY Fed, Indeed, SignalFire, court filings, earnings/index data) for any career, startup, or news-story videos.
   - **Track D — Community Sentiment & Counter-Arguments:** Check Reddit, Hacker News, and developer blogs for real user pain points, common myths, and what big YouTubers got wrong so Adnaan's anti-hype angle is razor-sharp.

2. **Spawn concurrent `research` subagents** (at most 3–4 in parallel; budget 8–12 web searches per track).

3. **Enforce Primary-Source Rules:**
   - Verify key numbers against primary sources (papers, official changelogs, government/university CSVs, court filings) rather than relying on tweets or secondary blog summaries.
   - Explicitly flag any claim that is **unverified**, **secondary-only**, **sample-limited**, or **debunked/staged** so it never leaks into a script.
   - Include clickable URLs for every verified source.

4. **Avoid Straggler Stalls:**
   - Read findings as tracks finish. If one track stalls after others finish, inspect its log or cancel it and run one tight follow-up lookup if critical gaps remain.

5. **Synthesize `02-DEEP-RESEARCH-EVIDENCE-DOSSIER.md`:**
   - Start with a crisp 2-sentence top-line summary.
   - Group verified facts clearly by track with inline clickable citations.
   - End with a mandatory **Unresolved & Caveats to Check Before Filming** section.
