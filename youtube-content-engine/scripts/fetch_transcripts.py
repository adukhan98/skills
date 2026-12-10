#!/usr/bin/env python3
"""Fetch verbatim transcripts for queued breakout videos via treg and extract hook/structure digests."""
import argparse
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor


def find_treg():
    for cand in (shutil.which("treg"), os.path.expanduser("~/.local/bin/treg")):
        if cand and os.path.exists(cand):
            return cand
    raise RuntimeError("treg CLI not found on PATH or at ~/.local/bin/treg")


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def get_window(segs, start_s, end_s, full_text):
    if segs and isinstance(segs, list) and isinstance(segs[0], dict):
        sample = segs[0]
        if "start_s" in sample:
            return clean(" ".join(s.get("text", "") for s in segs if start_s <= float(s.get("start_s", 0)) < end_s))
        if "startMs" in sample:
            return clean(" ".join(s.get("text", "") for s in segs if start_s * 1000 <= float(s.get("startMs", 0)) < end_s * 1000))
        if "start" in sample:
            return clean(" ".join(s.get("text", "") for s in segs if start_s <= float(s.get("start", 0)) < end_s))
    words = clean(full_text).split()
    return " ".join(words[int(start_s * 2.7) : int(end_s * 2.7)])


def get_last_window(segs, last_sec, full_text):
    if segs and isinstance(segs, list) and isinstance(segs[0], dict):
        sample = segs[0]
        if "start_s" in sample:
            mx = max(float(s.get("start_s", 0)) for s in segs)
            return clean(" ".join(s.get("text", "") for s in segs if float(s.get("start_s", 0)) >= mx - last_sec)), mx
        if "startMs" in sample:
            mx = max(float(s.get("startMs", 0)) for s in segs) / 1000.0
            return clean(" ".join(s.get("text", "") for s in segs if float(s.get("startMs", 0)) / 1000.0 >= mx - last_sec)), mx
        if "start" in sample:
            mx = max(float(s.get("start", 0)) for s in segs)
            return clean(" ".join(s.get("text", "") for s in segs if float(s.get("start", 0)) >= mx - last_sec)), mx
    words = clean(full_text).split()
    return " ".join(words[-int(last_sec * 2.7) :]), len(words) / 2.7


def main():
    parser = argparse.ArgumentParser(description="Fetch verbatim transcripts and extract spoken hook/ending digest.")
    parser.add_argument("--out-dir", required=True, help="Run output directory containing data/selected_transcripts.json")
    parser.add_argument("--dry-run", action="store_true", help="Validate queue without calling treg")
    args = parser.parse_args()

    data_dir = os.path.join(args.out_dir, "data")
    sel_path = os.path.join(data_dir, "selected_transcripts.json")
    if args.dry_run:
        if os.path.exists(sel_path):
            sel = json.load(open(sel_path))
            print(f"DRY RUN OK | {len(sel)} videos queued | est cost ~${len(sel) * 0.00165:.4f}")
        else:
            print(f"DRY RUN OK | script syntax verified (queue file {sel_path} not yet created)")
        return

    treg_bin = find_treg()
    selected = json.load(open(sel_path, encoding="utf-8"))
    tr_dir = os.path.join(data_dir, "transcripts")
    os.makedirs(tr_dir, exist_ok=True)

    def fetch_one(item):
        vid = item["id"]
        ch = item["channel_key"]
        out_path = os.path.join(tr_dir, f"{ch}__{vid}.json")
        if os.path.exists(out_path):
            return item, out_path, "cached", 0
        cost = 0
        # Primary: crawl4ai ($0.00165/success)
        res = subprocess.run(
            [treg_bin, "--json", "call", "crawl4ai.youtube.video.captions", "--method", "POST", "--data", json.dumps({"video": vid, "language": "en"})],
            capture_output=True, text=True,
        )
        try:
            parsed = json.loads(res.stdout)
            cost += (parsed.get("_treg", {}).get("charged_micro") or 0)
            rows = parsed.get("result", {}).get("rows", [])
            if rows and rows[0].get("text"):
                payload = {"meta": item, "provider": "crawl4ai", "text": rows[0].get("text", ""), "segments": rows[0].get("segments", []), "charged_micro": cost}
                with open(out_path, "w") as f:
                    json.dump(payload, f)
                return item, out_path, "crawl4ai", cost
        except Exception:
            pass

        # Fallback: scrapecreators ($0.00188/call)
        res2 = subprocess.run(
            [treg_bin, "--json", "call", "scrapecreators.x.v1-youtube-video-transcript", "--query", f"url=https://www.youtube.com/watch?v={vid}"],
            capture_output=True, text=True,
        )
        try:
            parsed2 = json.loads(res2.stdout)
            cost += (parsed2.get("_treg", {}).get("charged_micro") or 0)
            r = parsed2.get("result", {})
            txt = r.get("transcript_only_text") or ""
            segs = r.get("transcript", [])
            if not txt and isinstance(segs, list):
                txt = " ".join(s.get("text", "") for s in segs if isinstance(s, dict))
            if txt:
                payload = {"meta": item, "provider": "scrapecreators", "text": txt, "segments": segs, "charged_micro": cost}
                with open(out_path, "w") as f:
                    json.dump(payload, f)
                return item, out_path, "scrapecreators", cost
        except Exception:
            pass
        return item, None, "miss", cost

    total_micro = 0
    lines = ["# Verbatim Breakout Transcripts — Hooks, Bridges & Endings\n"]
    wpm_list, w30_list = [], []

    with ThreadPoolExecutor(max_workers=6) as ex:
        for item, out_path, provider, cost in ex.map(fetch_one, selected):
            total_micro += cost
            print(f"[TR] {item['channel_key']:24s} {item['id']} via={provider:14s} cost=${cost/1e6:.5f}", flush=True)
            if not out_path:
                continue
            d = json.load(open(out_path, encoding="utf-8"))
            txt = clean(d.get("text", ""))
            segs = d.get("segments", [])
            total_w = len(txt.split())
            h0_30 = get_window(segs, 0, 30, txt)
            h30_60 = get_window(segs, 30, 60, txt)
            h60_120 = get_window(segs, 60, 120, txt)
            ending, max_s = get_last_window(segs, 60, txt)
            wpm = round(total_w / (max_s / 60.0)) if max_s > 30 else 0
            w30 = len(h0_30.split())
            if wpm > 80:
                wpm_list.append(wpm)
            if w30 > 20:
                w30_list.append(w30)
            lines.append(f"## {item['channel_name']} (`@{item['channel_key']}`) | {item['title']}")
            lines.append(f"- URL: {item['url']} | Views: {item['views']:,} ({item['multiplier']}x vs median {item['median_views']:,}) | {item['published']} | Len: {item['length']} | WPM: {wpm} | 0-30s words: {w30}")
            lines.append(f"- **0:00–0:30 SPOKEN HOOK:** {h0_30}")
            lines.append(f"- **0:30–1:00 BRIDGE/STAKE:** {h30_60}")
            lines.append(f"- **1:00–2:00 BODY ENTRY:** {h60_120[:400]}")
            lines.append(f"- **LAST 60s ENDING:** {ending}\n")

    avg_wpm = sum(wpm_list) / max(1, len(wpm_list))
    avg_w30 = sum(w30_list) / max(1, len(w30_list))
    lines.insert(1, f"> Avg speaking pace: **{avg_wpm:.1f} WPM** | Avg 0–30s spoken words: **{avg_w30:.1f}** | Total transcript `treg` cost: **${total_micro/1e6:.6f}**\n")
    digest_path = os.path.join(data_dir, "transcripts_digest.md")
    with open(digest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\nTRANSCRIPTS COMPLETE | digest={digest_path} | avg_wpm={avg_wpm:.1f} | total_treg_usd=${total_micro/1e6:.6f}")


if __name__ == "__main__":
    main()
