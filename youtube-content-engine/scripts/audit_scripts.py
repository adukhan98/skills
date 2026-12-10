#!/usr/bin/env python3
"""Automated quality gate verifying plain-English ESL readability, zero jargon, and v3.0 Hook & Ending rules."""
import argparse
import glob
import os
import re
import sys

BANNED_JARGON = [
    "neurosis", "whiplash", "caveat", "attenuate", "paradigm", "ubiquitous",
    "exacerbate", "dichotomy", "methodology", "inflection point", "proliferation",
    "attrition", "corroborate", "skin in the game", "hand-waving", "invariants",
    "probabilistic", "tramples", "impostor syndrome", "commoditized", "de novo",
    "prodromal", "grandiose", "persecutory", "homogenization", "arbitrage",
    "credentialism", "dogma", "falsifiable", "epistemological", "masquerades",
    "excruciating", "neutering", "verbatim", "asymmetry", "corpora", "unilateral",
    "brittle", "frictionless",
]
BANNED_OUTROS = [
    "thanks for watching", "thank you for watching", "to wrap up",
    "that's the whole", "don't forget to like",
]


def strip_non_spoken(text):
    t = re.sub(r"^#+\s+.*$", "", text, flags=re.M)
    t = re.sub(r"^\*\([^)]+\)\*\s*$", "", t, flags=re.M)
    t = re.sub(r"\[[^\]]+\]", "", t)
    t = re.sub(r"[*_`]", "", t)
    return t.strip()


def audit_file(path):
    name = os.path.basename(path)
    txt = open(path, encoding="utf-8").read()
    errs = []

    if "## Metadata" not in txt and "**Title:**" not in txt:
        errs.append("missing metadata block ('## Metadata' or '**Title:**')")
    for req in ("## Before You Film", "## Full Spoken Script", "## Hook & Ending Scorecard"):
        if req not in txt:
            errs.append(f"missing section '{req}'")

    m = re.search(r"## Full Spoken Script(.*?)(?:## Hook & Ending Scorecard|\Z)", txt, re.S)
    if not m:
        return name, 0, 0, errs

    body = m.group(1)
    cleaned = strip_non_spoken(body)
    words = len(cleaned.split())
    sents = [s.strip() for s in re.split(r"[.!?]+", cleaned) if len(s.strip().split()) >= 2]
    avg_sent = sum(len(s.split()) for s in sents) / max(1, len(sents))

    is_letter = bool(re.search(r"raw.*letter|single-take letter|6–7 min", txt, re.I))
    min_w = 900 if is_letter else 1150
    max_w = 1550
    if words < min_w or words > max_w:
        errs.append(f"spoken words={words} outside [{min_w}, {max_w}]")
    if avg_sent < 9.5 or avg_sent > 18.5:
        errs.append(f"avg sentence length={avg_sent:.1f}w outside [9.5, 18.5]")

    em_dashes = cleaned.count("—")
    semis = cleaned.count(";")
    if semis > 0:
        errs.append(f"contains {semis} semicolon(s) in spoken text")
    if em_dashes > 0:
        errs.append(f"contains {em_dashes} em-dash(es) in spoken text")

    low = cleaned.lower()
    jargon_hits = [w for w in BANNED_JARGON if re.search(r"\b" + re.escape(w) + r"\b", low)]
    if jargon_hits:
        errs.append(f"banned jargon: {jargon_hits}")

    outro_hits = [w for w in BANNED_OUTROS if w in low]
    if outro_hits:
        errs.append(f"banned outro phrases: {outro_hits}")

    sub_count = len(re.findall(r"subscribe for more\.?", low))
    if sub_count != 1:
        errs.append(f"expected exactly 1 bare 'Subscribe for more.', found {sub_count}")

    # Check hook length if heading matches
    hm = re.search(r"### Intro Hook.*?\n(.*?)(?=\n### |\Z)", body, re.S)
    if hm:
        hw = len(strip_non_spoken(hm.group(1)).split())
        if hw < 65 or hw > 118:
            errs.append(f"intro hook words={hw} outside [65, 118]")

    # Check ending length if heading matches
    em = re.search(r"### Ending.*?\n(.*?)(?=\n### |\Z)", body, re.S)
    if em:
        ew = len(strip_non_spoken(em.group(1)).split())
        if ew < 70 or ew > 125:
            errs.append(f"ending words={ew} outside [70, 125]")

    # Sensitive mental-health safeguard
    if re.search(r"psychosis|suicide|mental health", name, re.I) and "[BOOKING LINK]" in body:
        errs.append("sensitive mental-health script MUST NOT contain [BOOKING LINK]")

    return name, words, avg_sent, errs


def main():
    parser = argparse.ArgumentParser(description="Audit all scripts in a run folder.")
    parser.add_argument("--scripts-dir", required=True, help="Directory containing script .md files")
    parser.add_argument("--allow-em-dashes", action="store_true", help="Warn instead of failing on em-dashes")
    args = parser.parse_args()

    files = sorted(glob.glob(os.path.join(args.scripts_dir, "*.md")))
    if not files:
        print(f"ERROR: No .md scripts found in {args.scripts_dir}")
        sys.exit(1)

    total_words = 0
    failed = 0
    for p in files:
        name, words, avg_s, errs = audit_file(p)
        if args.allow_em_dashes:
            errs = [e for e in errs if not e.startswith("contains ") or "em-dash" not in e]
        total_words += words
        status = "PASS" if not errs else "FAIL"
        if errs:
            failed += 1
        print(f"{name:50s} | words={words:4d} | avg_sent={avg_s:4.1f}w | {status}")
        for e in errs:
            print(f"   -> {e}")

    print(f"\nAUDITED {len(files)} SCRIPTS | TOTAL SPOKEN WORDS: {total_words:,} | FAILURES: {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
