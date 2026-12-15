#!/usr/bin/env python3
"""
Audit a short-form Reel script for:
1. Spoken word count & estimated runtime (~150 WPM / 2.5 words/sec)
2. ESL readability (average sentence length <= 16 words)
3. Banned AI-slop filler words/phrases
4. Partial-list shortcut phrases (Zero-Shortcut Count Rule)

Usage:
    python3 audit_script.py /path/to/script.md
"""
import re
import statistics
import sys
from pathlib import Path

BANNED_PHRASES = [
    "delve", "tapestry", "pivotal", "crucial", "robust", "seamless",
    "realm", "ubiquitous", "paradigm", "juxtaposition", "ameliorate",
    "in today's fast-paced", "here's the thing", "hope this helps",
    "after careful consideration",
]

PARTIAL_LIST_RE = re.compile(
    r"(?:only \w+ of|more inside|more in the|more repos|rest of the list|remaining \d+|here are (?:two|three|four|five) of)",
    re.I,
)

def audit(text: str) -> int:
    m = re.search(r"\*\*\[SCRIPT\]\*\*\n(.*?)(?:\n##\s|\Z)", text, flags=re.S)
    script = m.group(1) if m else text

    clean = re.sub(r"\[(?:EDITOR:[^\]]+|BEAT[^\]]*)\]", "", script)
    clean = re.sub(r"\*\*(?:FDE|Founder|Manager|Engineer)[^:]*:\*\*", "", clean)
    clean = re.sub(r"[*`#>-]", "", clean)

    words = re.findall(r"[A-Za-z0-9'$-]+", clean)
    sents = [s.strip() for s in re.split(r"[.!?]+", clean) if len(s.strip().split()) >= 2]

    wc = len(words)
    est_sec = round(wc / 2.5)
    asl = statistics.mean([len(s.split()) for s in sents]) if sents else 0.0
    long_sents = [s.replace("\n", " ") for s in sents if len(s.split()) > 26]

    slop_hits = [p for p in BANNED_PHRASES if re.search(r"\b" + re.escape(p) + r"\b", clean, re.I)]
    partial_hits = [m.group(0) for m in PARTIAL_LIST_RE.finditer(clean)]

    issues = []
    if wc < 50 or wc > 185:
        issues.append(f"Word count {wc} (~{est_sec}s) outside ideal 50–185 word Reel window.")
    if asl > 16.5:
        issues.append(f"Average sentence length {asl:.1f} words exceeds ESL target (<=16.5).")
    if slop_hits:
        issues.append(f"Banned AI-slop phrases found: {slop_hits}")
    if partial_hits:
        issues.append(f"Partial-list shortcut detected (Zero-Shortcut Rule): {partial_hits}")

    print(f"Words: {wc} (~{est_sec}s) | Avg sentence len: {asl:.1f} words | Long (>26w): {len(long_sents)}")
    if long_sents:
        for ls in long_sents:
            print(f"  [LONG] ({len(ls.split())}w) {ls[:100]}...")
    if issues:
        print("STATUS: NEEDS TIGHTENING")
        for iss in issues:
            print(f"  - {iss}")
        return 1
    print("STATUS: PASS (ESL-friendly, clean pacing, zero slop, zero list shortcuts)")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit_script.py <script.md>")
        sys.exit(2)
    sys.exit(audit(Path(sys.argv[1]).read_text()))
