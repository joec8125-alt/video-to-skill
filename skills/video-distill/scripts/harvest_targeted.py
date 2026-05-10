"""Pull a single frame at each named timestamp using ffmpeg -ss seek.

Usage: python harvest_targeted.py <video_path> <out_dir> <targets_json>

`targets_json` shape:
  [
    {"timestamp": "mm:ss" | "h:mm:ss" | <seconds>, "label": "<snake_case>"},
    ...
  ]

Targeted only — never bulk scene detection. Writes one .jpg per target plus
an updated `targeted_frames.json` index in <out_dir>.

Env:
  FFMPEG_BIN  override the ffmpeg binary path (default: 'ffmpeg' from PATH)
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def parse_ts(s) -> float:
    if isinstance(s, (int, float)):
        return float(s)
    parts = str(s).split(":")
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    raise ValueError(f"unparseable timestamp: {s!r}")


def find_ffmpeg() -> str:
    binary = os.environ.get("FFMPEG_BIN") or shutil.which("ffmpeg")
    if not binary:
        print("ERROR: ffmpeg not found on PATH. Install it or set FFMPEG_BIN.", file=sys.stderr)
        sys.exit(2)
    return binary


def safe_label(s: str) -> str:
    return "".join(c if c.isalnum() or c in "_-" else "_" for c in s)[:40]


def main() -> None:
    if len(sys.argv) < 4:
        print("Usage: python harvest_targeted.py <video> <out_dir> <targets.json>", file=sys.stderr)
        sys.exit(2)

    video = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    targets_json = Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg = find_ffmpeg()
    targets = json.loads(targets_json.read_text(encoding="utf-8"))

    # Load existing index if present (so iterative gap-fill appends, doesn't overwrite)
    index_path = out_dir / "targeted_frames.json"
    written = []
    if index_path.exists():
        try:
            written = json.loads(index_path.read_text(encoding="utf-8"))
        except Exception:
            written = []
    start_index = len(written) + 1

    for offset, t in enumerate(targets):
        i = start_index + offset
        ts_str = str(t["timestamp"])
        label = safe_label(t.get("label", ""))
        secs = parse_ts(ts_str)
        ts_for_name = ts_str.replace(":", "m") if ":" in ts_str else f"{int(secs)}s"
        fname = f"f{i:02d}_{ts_for_name}_{label}.jpg"
        out = out_dir / fname

        cmd = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-ss", str(secs),
            "-i", str(video),
            "-frames:v", "1",
            "-q:v", "3",
            str(out),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[{i:2d}] FAIL {ts_str} {label}: {result.stderr.strip()}", flush=True)
            continue

        written.append(
            {"index": i, "timestamp": ts_str, "seconds": secs, "label": label, "filename": fname}
        )
        print(f"[{i:2d}] {ts_str}  ->  {fname}", flush=True)

    index_path.write_text(json.dumps(written, indent=2), encoding="utf-8")
    print(f"\nTotal frames in index: {len(written)} ({out_dir})", flush=True)


if __name__ == "__main__":
    main()
