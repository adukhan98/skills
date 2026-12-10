#!/usr/bin/env python3
"""Multi-source bi-weekly content discovery via treg + Hacker News Algolia API.

Pulls fresh signals from:
  1. Benchmark YouTube channels (latest 30 uploads -> median views & recent outliers)
  2. Broader YouTube search queries (small-channel outlier discovery)
  3. Reddit subreddits (hot/recent developer & AI builder threads)
  4. X / Twitter keyword searches
  5. Substack & research web queries
  6. Hacker News high-point stories from the last N days (free Algolia API)

Outputs:
  <out-dir>/data/discovery_digest.md
  <out-dir>/data/selected_transcripts.json
  <out-dir>/data/raw/*.json
"""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG = os.path.join(SKILL_DIR, "references", "sources-config.json")


def find_treg():
    for cand in (shutil.which("treg"), os.path.expanduser("~/.local/bin/treg")):
        if cand and os.path.exists(cand):
            return cand
    raise RuntimeError("treg CLI not found on PATH or at ~/.local/bin/treg")


def run_treg(treg_bin, args):
    cmd = [treg_bin, "--json"] + args
    res = subprocess.run(cmd, capture_output=True, text=True)
    try:
        parsed = json.loads(res.stdout)
        cost = (parsed.get("_treg", {}).get("charged_micro") or 0)
        status = parsed.get("_treg", {}).get("http_status", -1)
        return parsed, status, cost, ""
    except Exception as exc:
        return None, -1, 0, f"{exc} | stderr={res.stderr[:200]}"


def get_views(v):
    for k in ("viewCountInt", "viewCount", "views"):
        val = v.get(k)
        if isinstance(val, (int, float)):
            return int(val)
        if isinstance(val, str):
            digits = "".join(c for c in val if c.isdigit())
            if digits:
                return int(digits)
    return 0


def fetch_hn(queries, days=14):
    since_ts = int(time.time()) - days * 86400
    seen = {}
    for q in queries:
        url = (
            "https://hn.algolia.com/api/v1/search_by_date?"
            + urllib.parse.urlencode({
                "query": q,
                "tags": "story",
                "numericFilters": f"created_at_i>{since_ts},points>40",
                "hitsPerPage": 12,
            })
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "youtube-content-engine/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for h in data.get("hits", []):
                    oid = h.get("objectID")
                    if oid and oid not in seen:
                        seen[oid] = {
                            "title": h.get("title", ""),
                            "url": h.get("url") or f"https://news.ycombinator.com/item?id={oid}",
                            "hn_url": f"https://news.ycombinator.com/item?id={oid}",
                            "points": h.get("points", 0),
                            "comments": h.get("num_comments", 0),
                            "created_at": h.get("created_at", ""),
                        }
        except Exception:
            continue
    return sorted(seen.values(), key=lambda x: x["points"], reverse=True)[:25]


def main():
    parser = argparse.ArgumentParser(description="Run multi-source content discovery.")
    parser.add_argument("--out-dir", required=True, help="Run output directory (e.g., runs/2026-12-23)")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="Path to sources-config.json")
    parser.add_argument("--days", type=int, default=14, help="Lookback window for HN/freshness notes")
    parser.add_argument("--transcripts-per-channel", type=int, default=1, help="Top recent breakouts per channel to pull transcripts for (default 1-2)")
    parser.add_argument("--max-transcripts", type=int, default=22, help="Max total transcripts to queue")
    parser.add_argument("--dry-run", action="store_true", help="Print planned calls and estimated cost without calling treg")
    args = parser.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    if args.dry_run:
        n_ch = len(cfg["youtube_channels"])
        n_yt = len(cfg["youtube_outlier_search_queries"])
        n_rd = len(cfg["reddit_subreddits"])
        n_x = len(cfg["x_search_queries"])
        n_web = len(cfg["web_substack_queries"])
        est = n_ch * 0.00188 + n_yt * 0.0015 + n_rd * 0.0012 + n_x * 0.001 + n_web * 0.001
        print(f"DRY RUN OK | config={args.config}")
        print(f"Planned calls: {n_ch} YT channels, {n_yt} YT searches, {n_rd} subreddits, {n_x} X queries, {n_web} web/Substack queries, {len(cfg['hn_queries'])} HN queries (free)")
        print(f"Estimated discovery treg cost: ~${est:.4f} (plus ~${args.max_transcripts * 0.00165:.4f} for up to {args.max_transcripts} transcripts)")
        return

    treg_bin = find_treg()
    data_dir = os.path.join(args.out_dir, "data")
    raw_dir = os.path.join(data_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    total_micro = 0
    digest = [f"# Multi-Source Content Discovery Digest\n"]

    # 1. Benchmark YouTube Channels (latest 30 uploads each)
    def fetch_channel(ch):
        parsed, status, cost, err = run_treg(
            treg_bin,
            [
                "call", "scrapecreators.x.v1-youtube-channel-videos",
                "--query", f"{ch['param']}={ch['value']}",
                "--query", "sort=latest",
            ],
        )
        if parsed:
            with open(os.path.join(raw_dir, f"yt_ch_{ch['key']}.json"), "w") as f:
                json.dump(parsed, f)
        return ch, parsed, status, cost, err

    channel_summaries = []
    transcript_candidates = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        for ch, parsed, status, cost, err in ex.map(fetch_channel, cfg["youtube_channels"]):
            total_micro += cost
            vids = (parsed or {}).get("result", {}).get("videos", [])
            views_list = [get_views(v) for v in vids if get_views(v) > 0]
            median_v = int(statistics.median(views_list)) if views_list else 1
            ch_name = ch["key"]
            if vids:
                v0 = vids[0]
                if isinstance(v0.get("channel"), dict):
                    ch_name = v0["channel"].get("title") or v0["channel"].get("name") or ch["key"]
                elif v0.get("channelTitle"):
                    ch_name = v0["channelTitle"]
            scored = []
            for v in vids:
                vid = v.get("id") or v.get("videoId")
                if not vid:
                    continue
                vw = get_views(v)
                mult = round(vw / median_v, 2) if median_v else 0
                scored.append({
                    "channel_key": ch["key"],
                    "channel_name": ch_name,
                    "id": vid,
                    "url": v.get("url") or f"https://www.youtube.com/watch?v={vid}",
                    "title": v.get("title", ""),
                    "views": vw,
                    "median_views": median_v,
                    "multiplier": mult,
                    "published": v.get("publishedTimeText") or v.get("publishedTime") or v.get("publishDate") or "",
                    "length": v.get("lengthText") or v.get("duration") or "",
                })
            # Rank recent breakouts (top 12 newest uploads sorted by multiplier)
            recent_pool = scored[:12]
            top_recent = sorted(recent_pool, key=lambda x: x["multiplier"], reverse=True)
            channel_summaries.append((ch_name, ch["key"], median_v, top_recent[:4], status, err))
            for item in top_recent[: args.transcripts_per_channel]:
                transcript_candidates.append(item)
            print(f"[YT-CH] {ch['key']:26s} status={status} vids={len(vids):2d} median={median_v:8,d} cost=${cost/1e6:.5f}", flush=True)

    digest.append("## 1. Benchmark YouTube Channels — Fresh Recent Breakouts (Top 12 Latest Uploads Scored)\n")
    for ch_name, ch_key, median_v, top_v, status, err in channel_summaries:
        digest.append(f"### {ch_name} (`@{ch_key}` | median latest: {median_v:,})")
        if not top_v:
            digest.append(f"- *(no videos returned: status={status} {err})*")
        for v in top_v:
            digest.append(f"- **{v['multiplier']}x** ({v['views']:,} views | {v['published']} | {v['length']}) — [{v['title']}]({v['url']})")
        digest.append("")

    # 2. Broader YouTube Outlier Search
    def fetch_yt_search(q):
        parsed, status, cost, err = run_treg(
            treg_bin,
            [
                "call", "treg.youtube.search.videos",
                "--method", "POST",
                "--header", "X-Treg-Route-Max-Cost: 0.05",
                "--data", json.dumps({"q": q}),
            ],
        )
        return q, parsed, status, cost, err

    digest.append("## 2. Broader YouTube Search (Small-Channel & Topic Pulse)\n")
    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, (q, parsed, status, cost, err) in enumerate(ex.map(fetch_yt_search, cfg["youtube_outlier_search_queries"])):
            total_micro += cost
            if parsed:
                with open(os.path.join(raw_dir, f"yt_search_{idx}.json"), "w") as f:
                    json.dump(parsed, f)
            out = (parsed or {}).get("result", {}).get("output", {})
            vids = out.get("videos", []) if isinstance(out, dict) else []
            digest.append(f"### Query: `{q}`")
            for v in vids[:8]:
                title = v.get("title") or v.get("name") or ""
                url = v.get("url") or (f"https://www.youtube.com/watch?v={v.get('id')}" if v.get("id") else "")
                vw = v.get("views") or v.get("view_count") or v.get("viewCountText") or ""
                ch_t = v.get("channel") or v.get("channel_name") or v.get("author") or ""
                if isinstance(ch_t, dict):
                    ch_t = ch_t.get("name") or ch_t.get("title") or ""
                pub = v.get("published") or v.get("published_at") or v.get("publishedTimeText") or ""
                digest.append(f"- [{title}]({url}) — {ch_t} | {vw} | {pub}")
            digest.append("")
            print(f"[YT-Q]  {q[:40]:40s} status={status} hits={len(vids):2d} cost=${cost/1e6:.5f}", flush=True)

    # 3. Reddit Subreddits
    def fetch_reddit(sub):
        parsed, status, cost, err = run_treg(
            treg_bin,
            [
                "call", "treg.reddit.subreddit.posts",
                "--method", "POST",
                "--header", "X-Treg-Route-Max-Cost: 0.05",
                "--data", json.dumps({"subreddit": sub}),
            ],
        )
        return sub, parsed, status, cost, err

    digest.append("## 3. Reddit Developer & AI Builder Pulse\n")
    with ThreadPoolExecutor(max_workers=4) as ex:
        for sub, parsed, status, cost, err in ex.map(fetch_reddit, cfg["reddit_subreddits"]):
            total_micro += cost
            if parsed:
                with open(os.path.join(raw_dir, f"reddit_{sub}.json"), "w") as f:
                    json.dump(parsed, f)
            out = (parsed or {}).get("result", {}).get("output", {})
            posts = out.get("posts", []) if isinstance(out, dict) else []
            digest.append(f"### r/{sub}")
            for p in posts[:8]:
                title = p.get("title", "")
                url = p.get("url") or p.get("permalink") or ""
                if url.startswith("/r/"):
                    url = "https://www.reddit.com" + url
                score = p.get("score") or p.get("ups") or ""
                cmts = p.get("num_comments") or p.get("comments") or ""
                digest.append(f"- [{title}]({url}) (score: {score}, comments: {cmts})")
            digest.append("")
            print(f"[REDDIT] r/{sub:20s} status={status} posts={len(posts):2d} cost=${cost/1e6:.5f}", flush=True)

    # 4. X / Twitter Search
    def fetch_x(q):
        parsed, status, cost, err = run_treg(
            treg_bin,
            [
                "call", "treg.x.search.posts",
                "--method", "POST",
                "--header", "X-Treg-Route-Max-Cost: 0.05",
                "--data", json.dumps({"q": q}),
            ],
        )
        return q, parsed, status, cost, err

    digest.append("## 4. X / Twitter AI Builder Pulse\n")
    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, (q, parsed, status, cost, err) in enumerate(ex.map(fetch_x, cfg["x_search_queries"])):
            total_micro += cost
            if parsed:
                with open(os.path.join(raw_dir, f"x_search_{idx}.json"), "w") as f:
                    json.dump(parsed, f)
            out = (parsed or {}).get("result", {}).get("output", {})
            posts = out.get("posts", []) if isinstance(out, dict) else []
            digest.append(f"### X Query: `{q}`")
            for p in posts[:8]:
                txt = (p.get("text") or p.get("full_text") or "").replace("\n", " ")[:220]
                author = p.get("author") or p.get("username") or p.get("user") or ""
                if isinstance(author, dict):
                    author = author.get("username") or author.get("screen_name") or author.get("name") or ""
                url = p.get("url") or ""
                likes = p.get("likes") or p.get("favorite_count") or ""
                digest.append(f"- **@{author}** (likes: {likes}): {txt} {url}")
            digest.append("")
            print(f"[X]     {q[:40]:40s} status={status} posts={len(posts):2d} cost=${cost/1e6:.5f}", flush=True)

    # 5. Substack & Research Web Queries
    def fetch_web(q):
        parsed, status, cost, err = run_treg(
            treg_bin,
            [
                "call", "treg.web.search",
                "--method", "POST",
                "--header", "X-Treg-Route-Max-Cost: 0.05",
                "--data", json.dumps({"q": q, "limit": 8}),
            ],
        )
        return q, parsed, status, cost, err

    digest.append("## 5. Substack, Papers & Industry News Pulse\n")
    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, (q, parsed, status, cost, err) in enumerate(ex.map(fetch_web, cfg["web_substack_queries"])):
            total_micro += cost
            if parsed:
                with open(os.path.join(raw_dir, f"web_{idx}.json"), "w") as f:
                    json.dump(parsed, f)
            out = (parsed or {}).get("result", {}).get("output", {})
            results = out.get("results", []) if isinstance(out, dict) else []
            digest.append(f"### Web Query: `{q}`")
            for r in results[:8]:
                title = r.get("title", "")
                url = r.get("url") or r.get("link") or ""
                snip = (r.get("snippet") or r.get("description") or "").replace("\n", " ")[:180]
                digest.append(f"- [{title}]({url}) — {snip}")
            digest.append("")
            print(f"[WEB]   {q[:40]:40s} status={status} hits={len(results):2d} cost=${cost/1e6:.5f}", flush=True)

    # 6. Hacker News (Free Algolia API)
    hn_hits = fetch_hn(cfg["hn_queries"], days=args.days)
    with open(os.path.join(raw_dir, "hn_stories.json"), "w") as f:
        json.dump(hn_hits, f, indent=2)
    digest.append(f"## 6. Hacker News High-Signal Stories (Last {args.days} Days)\n")
    for h in hn_hits[:20]:
        digest.append(f"- **({h['points']} pts, {h['comments']} cmts)** [{h['title']}]({h['url']}) ([HN]({h['hn_url']}))")
    digest.append("")
    print(f"[HN]    {len(hn_hits)} stories fetched (free)", flush=True)

    # Deduplicate and sort transcript queue by multiplier
    seen_ids = set()
    selected = []
    for c in sorted(transcript_candidates, key=lambda x: x["multiplier"], reverse=True):
        if c["id"] not in seen_ids:
            seen_ids.add(c["id"])
            selected.append(c)
        if len(selected) >= args.max_transcripts:
            break

    with open(os.path.join(data_dir, "selected_transcripts.json"), "w") as f:
        json.dump(selected, f, indent=2)

    digest.append(f"---\n**Total discovery `treg` cost:** `${total_micro/1_000_000:.6f}` | **Queued for transcripts:** {len(selected)} videos\n")
    digest_path = os.path.join(data_dir, "discovery_digest.md")
    with open(digest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(digest))

    print(f"\nDISCOVERY COMPLETE | digest={digest_path} | transcripts_queued={len(selected)} | total_treg_usd=${total_micro/1e6:.6f}")


if __name__ == "__main__":
    main()
