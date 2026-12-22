#!/usr/bin/env python3
"""Read-only local FFmpeg probe. Times are seconds from media start, not NLE timecode."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys


def run(*args):
    result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, errors="replace", timeout=90)
    if result.returncode:
        raise ValueError(result.stderr.strip()[-800:] or f"{args[0]} failed")
    return result.stdout


def rows(log):
    """Read timestamps emitted by FFmpeg, without inventing frame numbers from average fps."""
    current = None
    for line in log.splitlines():
        if line.startswith("frame:"):
            if current is not None:
                yield current
            m = re.search(r"pts_time:\s*(\S+)", line)
            if not m:
                raise ValueError("No presentation timestamp available")
            current = {"sec": float(m.group(1))}
        elif current is not None and line.startswith("lavfi."):
            name, _, val = line.partition("=")
            if name in {"lavfi.signalstats.YAVG", "lavfi.signalstats.YDIF",
                        "lavfi.astats.Overall.Peak_level"}:
                current[name.split(".")[-1]] = float(val)
    if current is not None:
        yield current


def inspect(path, at, radius):
    file = Path(path).expanduser().resolve(strict=True)
    if not file.is_file():
        raise ValueError("Expected a local media file")
    probe = json.loads(run("ffprobe", "-v", "error", "-protocol_whitelist", "file",
                           "-show_streams", "-show_format", "-of", "json", str(file)))
    streams = probe.get("streams", [])
    picture = [s for s in streams if s["codec_type"] == "video"
               and not s.get("disposition", {}).get("attached_pic")]
    sound = [s for s in streams if s["codec_type"] == "audio"]
    if not picture and not sound:
        raise ValueError("No video or audio stream found")
    keys = ("index", "codec_name", "width", "height", "avg_frame_rate", "sample_rate",
            "channels", "start_time", "duration")
    summary = {"duration_s": probe.get("format", {}).get("duration"),
               "container_start_s": probe.get("format", {}).get("start_time")}
    for name, group in (("video", picture), ("audio", sound)):
        summary[name] = [{k: s[k] for k in keys if k in s and
                          not (name == "audio" and k == "avg_frame_rate")} for s in group]
    print(json.dumps(summary, ensure_ascii=False))
    if at is None:
        return
    if not math.isfinite(at) or at < 0 or not (0 < radius <= 10):
        raise ValueError("Use nonnegative seconds and 0 < radius <= 10")
    start, end = max(0, round(at - radius, 6)), round(at + radius, 6)
    seek = max(0, start - 0.25)
    common = ("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-copyts", "-start_at_zero",
              "-ss", f"{seek:.8f}", "-t", f"{end-seek+.1:.8f}", "-protocol_whitelist",
              "file", "-i", str(file))
    def scan(group, flag, filt):
        return rows(run(*common, "-map", "0:" + str(group[0]["index"]), flag, filt,
                        "-f", "null", "-"))
    print(f"File-relative seconds [{start:.6f}, {end:.6f}). First stream of each type.")
    count = 0
    if picture:
        print("video_s     mean_Y   change_from_previous_Y   (small 8-bit proxy)")
        previous = False
        vf = "scale=192:192:flags=area,format=yuv420p,signalstats,metadata=mode=print:file=-"
        for row in scan(picture, "-vf", vf):
            if start <= row["sec"] < end:
                change = f"{row['YDIF']:.4f}" if previous else "unknown"
                print(f"{row['sec']:.6f}    {row['YAVG']:.3f}    {change}")
                count += 1
            previous = True
    if sound:
        print("audio_s     peak_dBFS   (window start, up to 10 ms, all channels)")
        af = (f"aresample=48000,atrim=start={start:.6f}:end={end:.6f},asetnsamples=n=480:p=0,"
              "astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=Peak_level,"
              "ametadata=mode=print:file=-")
        for row in scan(sound, "-af", af):
            if start <= row["sec"] < end:
                print(f"{row['sec']:.6f}    {row['Peak_level']:.2f}")
                count += 1
    if count == 0:
        raise ValueError("No samples in this window. Check file bounds and timestamps.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--at", type=float, help="center of inspection window in seconds")
    parser.add_argument("--radius", type=float, default=0.25, help="seconds on either side (default 0.25)")
    options = parser.parse_args()
    try:
        inspect(options.file, options.at, options.radius)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Inspection unavailable: {exc}")
