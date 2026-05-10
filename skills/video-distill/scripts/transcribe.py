"""Transcribe an audio file with faster-whisper. Writes JSON segments.

Usage: python transcribe.py <audio_path> <output_json>

Env:
  FASTER_WHISPER_MODEL   default 'small'  ('tiny','base','small','medium','large-v3')
  FASTER_WHISPER_DEVICE  default 'cpu'    ('cpu','cuda')
  FASTER_WHISPER_COMPUTE default 'int8'   ('int8','float16','float32')
"""
import json
import os
import sys
import time
from pathlib import Path

from faster_whisper import WhisperModel


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python transcribe.py <audio_path> <output_json>", file=sys.stderr)
        sys.exit(2)

    audio = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)

    model_name = os.environ.get("FASTER_WHISPER_MODEL", "small")
    device = os.environ.get("FASTER_WHISPER_DEVICE", "cpu")
    compute = os.environ.get("FASTER_WHISPER_COMPUTE", "int8")

    print(f"Loading {model_name} on {device} ({compute})…", flush=True)
    model = WhisperModel(model_name, device=device, compute_type=compute)

    print(f"Transcribing {audio.name}…", flush=True)
    t0 = time.time()
    segments, info = model.transcribe(
        str(audio),
        beam_size=5,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
    )

    print(f"Detected: {info.language} (p={info.language_probability:.2f}), {info.duration:.0f}s", flush=True)

    out_segments = []
    for seg in segments:
        out_segments.append({"start": seg.start, "end": seg.end, "text": seg.text.strip()})
        if len(out_segments) % 20 == 0 and info.duration:
            elapsed = time.time() - t0
            pct = (seg.end / info.duration) * 100
            print(
                f"  [{seg.end:7.1f}s / {info.duration:.0f}s {pct:5.1f}%] "
                f"elapsed {elapsed:.0f}s segments={len(out_segments)}",
                flush=True,
            )

    payload = {
        "audio": str(audio),
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "wall_time_seconds": time.time() - t0,
        "model": model_name,
        "segments": out_segments,
    }
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done. {len(out_segments)} segments. Wrote {out}.", flush=True)


if __name__ == "__main__":
    main()
