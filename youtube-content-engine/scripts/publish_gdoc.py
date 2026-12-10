#!/usr/bin/env python3
"""Compile all scripts in a run folder into Markdown + color-coded HTML, upload as a native Google Doc, and update topic-history.json."""
import argparse
import datetime
import glob
import html
import json
import os
import re
import subprocess
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG = os.path.join(SKILL_DIR, "references", "sources-config.json")


def inline_md(text):
    s = html.escape(text)
    s = re.sub(r"`([^`]+)`", r'<code style="background:#f3f4f6;padding:1px 4px;border-radius:3px;font-family:Courier New,monospace;font-size:95%;">\1</code>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    s = re.sub(r"(\[(?:ON SCREEN|B-ROLL|RE-HOOK[^\]]*):?[^\]]*\])", r'<span style="color:#1d4ed8;font-weight:bold;">\1</span>', s)
    s = re.sub(r"(\[(?:SWAP FOR YOURS|RESULT|BOOKING LINK)[^\]]*\])", r'<span style="background:#fef3c7;color:#92400e;font-weight:bold;padding:1px 3px;">\1</span>', s)
    return s


def md_to_html(md_text):
    lines = md_text.splitlines()
    out, in_ul, in_table = [], False, False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    def close_table():
        nonlocal in_table
        if in_table:
            out.append("</tbody></table>")
            in_table = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            close_ul()
            close_table()
            continue
        if re.match(r"^-{3,}$", stripped):
            close_ul()
            close_table()
            out.append('<hr style="border:none;border-top:1px solid #d1d5db;margin:16px 0;">')
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            close_ul()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^:?-+:?$", c) for c in cells):
                continue
            if not in_table:
                out.append('<table style="border-collapse:collapse;width:100%;margin:10px 0;font-size:10pt;"><thead><tr>')
                for c in cells:
                    out.append(f'<th style="border:1px solid #d1d5db;background:#f3f4f6;padding:6px 8px;text-align:left;">{inline_md(c)}</th>')
                out.append("</tr></thead><tbody>")
                in_table = True
            else:
                out.append("<tr>")
                for c in cells:
                    out.append(f'<td style="border:1px solid #d1d5db;padding:5px 8px;vertical-align:top;">{inline_md(c)}</td>')
                out.append("</tr>")
            continue
        else:
            close_table()

        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            close_ul()
            lvl = len(hm.group(1))
            content = inline_md(hm.group(2))
            styles = {
                1: "color:#111827;font-size:20pt;margin-top:0;margin-bottom:10px;",
                2: "color:#1f2937;font-size:14pt;margin-top:18px;margin-bottom:8px;border-bottom:1px solid #e5e7eb;padding-bottom:4px;",
                3: "color:#1e3a8a;font-size:12pt;margin-top:14px;margin-bottom:6px;",
                4: "color:#374151;font-size:11pt;margin-top:10px;margin-bottom:4px;",
            }
            out.append(f'<h{lvl} style="{styles[lvl]}">{content}</h{lvl}>')
            continue

        bm = re.match(r"^[-*]\s+(.+)$", stripped)
        if bm:
            if not in_ul:
                out.append('<ul style="margin:6px 0 10px 20px;padding:0;">')
                in_ul = True
            item = re.sub(r"^\[ \]\s*", "☐ ", bm.group(1))
            item = re.sub(r"^\[x\]\s*", "☑ ", item, flags=re.I)
            out.append(f'<li style="margin-bottom:4px;">{inline_md(item)}</li>')
            continue
        else:
            close_ul()

        if stripped.startswith("> "):
            out.append(f'<blockquote style="border-left:3px solid #2563eb;margin:8px 0;padding:4px 12px;color:#374151;background:#f8fafc;">{inline_md(stripped[2:])}</blockquote>')
            continue

        out.append(f'<p style="margin:0 0 10px 0;line-height:1.55;">{inline_md(stripped)}</p>')

    close_ul()
    close_table()
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Compile scripts and upload to Google Docs via gdrive.")
    parser.add_argument("--run-dir", required=True, help="Run directory containing scripts/*.md")
    parser.add_argument("--run-date", default=datetime.date.today().isoformat(), help="YYYY-MM-DD run date")
    parser.add_argument("--doc-title", default="", help="Optional Google Doc title override")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="Path to sources-config.json")
    parser.add_argument("--no-upload", action="store_true", help="Compile Markdown/HTML locally without uploading to Drive")
    args = parser.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    scripts_dir = os.path.join(args.run_dir, "scripts")
    files = sorted(glob.glob(os.path.join(scripts_dir, "*.md")))
    if not files:
        print(f"ERROR: No scripts found in {scripts_dir}")
        sys.exit(1)

    doc_title = args.doc_title or f"YouTube Content Engine — {args.run_date} ({len(files)} Plain-English Scripts)"

    entries = []
    for p in files:
        txt = open(p, encoding="utf-8").read().strip()
        m = re.match(r"^#\s+(.+)$", txt, re.M)
        title = m.group(1).strip() if m else os.path.basename(p)
        pm = re.search(r"\*\*Pillar:\*\*\s*(.+)", txt)
        pillar = pm.group(1).strip() if pm else ""
        entries.append((os.path.basename(p), title, pillar, txt))

    # 1. Combined Markdown
    md_out = os.path.join(args.run_dir, "ALL-SCRIPTS-MASTER.md")
    md_parts = [f"# {doc_title}\n", "## Table of Contents\n"] + [f"- {t}\n" for _, t, _, _ in entries] + ["\n---\n"]
    for _, _, _, txt in entries:
        md_parts.append("\n" + txt + "\n\n---\n")
    with open(md_out, "w", encoding="utf-8") as f:
        f.write("\n".join(md_parts))

    # 2. Semantic HTML for Google Docs conversion
    html_parts = [
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(doc_title)}</title></head>',
        '<body style="font-family:Arial,Helvetica,sans-serif;font-size:11pt;color:#111827;max-width:800px;margin:0 auto;">',
        f'<h1 style="font-size:24pt;color:#111827;margin-bottom:8px;">{html.escape(doc_title)}</h1>',
        f'<p style="color:#4b5563;font-size:11pt;margin-bottom:14px;">Generated {args.run_date} by youtube-content-engine. Rewritten in natural, ESL-friendly conversational English with real technical terms preserved and explained simply on first use.</p>',
        '<p style="background:#fef3c7;padding:8px 12px;border-left:4px solid #d97706;font-size:10pt;"><strong>Color Key:</strong> <span style="color:#1d4ed8;font-weight:bold;">[ON SCREEN / B-ROLL]</span> = visual cue &nbsp;|&nbsp; <span style="background:#fef3c7;color:#92400e;font-weight:bold;">[SWAP FOR YOURS / RESULT / BOOKING LINK]</span> = personal detail or link to fill in before filming.</p>',
        f'<h2 style="font-size:15pt;color:#1f2937;margin-top:18px;">All {len(entries)} Scripts — Quick Index</h2><ol style="line-height:1.6;">',
    ]
    for _, t, _, _ in entries:
        html_parts.append(f"<li><strong>{html.escape(t)}</strong></li>")
    html_parts.append("</ol>")
    for _, _, _, txt in entries:
        html_parts.append('<div style="page-break-before:always;"></div>')
        html_parts.append(md_to_html(txt))
    html_parts.append("</body></html>")

    html_out = os.path.join(args.run_dir, f"{doc_title}.html")
    with open(html_out, "w", encoding="utf-8") as f:
        f.write("\n".join(html_parts))

    print(f"Compiled Markdown: {md_out}")
    if args.no_upload:
        print(f"Compiled HTML (no-upload): {html_out}")
        return

    # 3. Upload via gdrive CLI and convert to native Google Doc
    up = subprocess.run(
        ["gdrive", "mutate", "upload", html_out, "--mime-type", "application/vnd.google-apps.document"],
        capture_output=True, text=True,
    )
    if up.returncode != 0:
        print(f"ERROR uploading to Google Drive:\n{up.stdout}\n{up.stderr}")
        sys.exit(up.returncode)

    m_id = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", up.stdout)
    if not m_id:
        print(f"ERROR: Could not parse file ID from gdrive output:\n{up.stdout}")
        sys.exit(1)
    file_id = m_id.group(1)

    url_res = subprocess.run(["gdrive", "readonly", "url", file_id], capture_output=True, text=True)
    doc_url = url_res.stdout.strip() or f"https://docs.google.com/document/d/{file_id}/edit"

    # Remove temporary HTML file
    os.remove(html_out)

    # 4. Append new topics to topic-history.json so future runs never repeat them
    hist_path = cfg.get("topic_history_path")
    if hist_path:
        hist_path = os.path.expanduser(hist_path)
        os.makedirs(os.path.dirname(hist_path), exist_ok=True)
        hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {"runs": []}
        run_rec = {
            "run_date": args.run_date,
            "google_doc_url": doc_url,
            "script_count": len(entries),
            "topics": [
                {
                    "id": f"{args.run_date}-{idx:02d}",
                    "title": re.sub(r"^(?:Script|Video)\s+\d+:\s*", "", t),
                    "pillar": pillar,
                }
                for idx, (_, t, pillar, _) in enumerate(entries, 1)
            ],
        }
        hist.setdefault("runs", []).append(run_rec)
        hist["last_updated"] = args.run_date
        with open(hist_path, "w", encoding="utf-8") as f:
            json.dump(hist, f, indent=2)

    print(f"GOOGLE_DOC_ID={file_id}")
    print(f"GOOGLE_DOC_URL={doc_url}")


if __name__ == "__main__":
    main()
