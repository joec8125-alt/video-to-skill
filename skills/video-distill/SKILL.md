---
name: video-distill
description: Use when the user wants to turn a video into structured notes — transcribe, identify the moments where the screen matters, capture targeted frames, and produce ANALYSIS.md + SUMMARY.md. Trigger on "/video-distill", "distill this video", "transcribe and analyze this video", "extract notes from this video", or any request to learn from / break down a tutorial or course video. ONE invocation = ONE notes/<slug>/ folder.
---

> The first half of a two-skill chain. Pairs with `distill-to-artifact`, which turns these notes into a skill or HTML app mockup.

## What this skill does

Takes a video (file path or URL) and produces a notes folder you (or the next skill) can read end-to-end without re-watching the video. Output:

```
notes/<slug>/
├── transcript.json          # full transcript with per-segment timestamps
├── frames/
│   ├── f01_<mmss>_<label>.jpg
│   ├── ...
│   └── _targets.json
├── ANALYSIS.md              # course outline, screen-reference list, key insights
└── SUMMARY.md               # short top-of-funnel summary for humans
```

Frames are pulled **on demand at transcript-identified moments only** — never bulk scene detection. The pass is iterative: first-pass at the obvious screen moments, self-review, then a second pass at remaining gaps.

## Inputs

- `<video>` — local file path OR URL (YouTube, Vimeo, etc.)
- Optional: `<output-dir>` — where to write `notes/<slug>/`. Default: `./notes/<slug>/` in the current working directory.
- The `<slug>` is auto-derived from the filename or URL (lowercase, hyphens, max 60 chars).

## Workflow

### Step 1: Verify dependencies

Check that `ffmpeg`, `ffprobe`, and Python's `faster-whisper` are installed. If `<video>` is a URL, also check `yt-dlp`. If anything is missing, run `bin/install-deps.sh` (or platform equivalent) and stop with a clear "install these and re-run" message — don't try to limp along.

### Step 2: Acquire audio

- Local file: probe with `ffprobe`. If it has an audio stream, use it directly. If video-only, extract to a temp `.m4a`.
- URL: download with `yt-dlp -x --audio-format m4a -o '<tmp>/<slug>.m4a' <url>`.

### Step 3: Transcribe

Run `scripts/transcribe.py <audio> <out>/transcript.json`. Uses `faster-whisper` "small" on CPU with int8 (good accuracy, ~3x real-time). Writes per-segment `start`, `end`, `text`. **Do not** use `tiny` or `base` — accuracy drops too much for technical content.

### Step 4: Read the transcript with bidirectional chunking

Read `transcript.json` end-to-end — but when you find an interesting moment (named tool, file structure, framework, on-screen reference), read the segments BEFORE and AFTER it too, not just the hit. The lead-in often states intent and the follow-through gives the example. Linear reading misses both.

For long transcripts (>1500 segments), spawn a sub-agent with the full file path and a tight report spec (course outline, screen-reference timestamps, key concepts, surprises). See `references/transcript-analysis-prompt.md` for the prompt template that has been tuned for this.

### Step 5: Identify screen-reference timestamps

Build a list of **at most 20** timestamps where on-screen content is essential to understanding the lesson. Prioritize:
- Folder/file structure walkthroughs
- Specific code, config, or markdown shown on screen
- Architecture diagrams
- Live demos of running commands or workflows
- Anything where the speaker says "look at this", "as you can see", "I'm going to show you", "let me pull up"

Skip: talking-head shots, generic intro slides, repeated content, "B-roll".

Save the list as `<out>/frames/_targets.json` — array of `{ "timestamp": "mm:ss", "label": "<snake_case>" }`.

### Step 6: Harvest first-pass frames

Run `scripts/harvest_targeted.py <video> <out>/frames <out>/frames/_targets.json`. This calls `ffmpeg -ss <secs> -frames:v 1` for each target. **Targeted only — never `select=gt(scene, X)` bulk extraction.**

### Step 7: Self-review for gaps

View 5–8 of the most critical frames. For each, ask: "Do I now understand what was on screen at this moment?" If a frame is unclear, blurry, mis-timed (frame caught a transition rather than the subject), or shows the wrong content (e.g. talking head when you wanted a file tree), add a corrected timestamp to a gap-fill batch.

Common gap types:
- Speaker said "this file" but frame caught the previous slide → bump timestamp +3 to +8 seconds
- Frame shows half a diagram → pull adjacent frames at ±2 seconds
- Talking head when you wanted a screen → search ±10 seconds for the actual screen content

### Step 8: Gap-fill (iterate)

Re-run `harvest_targeted.py` with the gap batch only. Append to `_targets.json` (don't overwrite — preserve the first pass). Repeat self-review → gap-fill loop **at most 2 more times**, then stop and accept what you have.

### Step 9: Write ANALYSIS.md

Long-form structured analysis. Sections:
1. **Course outline** — section headings with start timestamps
2. **Concrete artifacts** — file/folder names, tool names, command examples mentioned
3. **Frameworks / mental models** — the named frameworks the speaker teaches (e.g. "The 4 Cs", "The 3 Ms")
4. **Top 3 non-obvious insights** — surprises, counterintuitive advice, gotchas
5. **Frame inventory** — every frame in `frames/` with timestamp + one-line description of what's visible

Cite timestamps as `[mm:ss]` throughout. Don't quote long passages — paraphrase tightly. See `references/analysis-template.md` for the canonical structure.

### Step 10: Write SUMMARY.md

Short (under 600 words) human-friendly version with the headline up top:
- The single most important takeaway in one sentence
- The 3-5 sub-points that support it
- Embedded references to `frames/<file>` for the most important visuals
- A "next step" link: "Run `/distill-to-artifact <slug>` to generate a skill or app mockup from these notes."

## Outputs

`notes/<slug>/` containing `transcript.json`, `frames/`, `_targets.json`, `ANALYSIS.md`, `SUMMARY.md`.

## When NOT to use this skill

- The video is under 5 minutes — just watch it
- The video is non-instructional (entertainment, vlog, talking head with no screen content) — output will be empty/useless
- You only need a transcript — use `faster-whisper` directly without the frame pipeline

## See also

- `distill-to-artifact` — the second skill in the chain. Reads `notes/<slug>/` and produces either a Claude Code skill or an HTML mockup.
- `references/transcript-analysis-prompt.md` — sub-agent prompt template
- `references/analysis-template.md` — ANALYSIS.md structure
- `scripts/transcribe.py`, `scripts/harvest_targeted.py` — the helper scripts (loaded on-demand)
