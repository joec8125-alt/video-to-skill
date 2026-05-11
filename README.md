# video-to-skill

A two-skill Claude Code plugin that turns a video into either a **Claude Code skill** or a **single-page HTML app mockup** — pick what the video teaches.

## Install

```bash
/plugin marketplace add https://github.com/joec8125-alt/video-to-skill
/plugin install video-to-skill
```

Then run the dependency installer once:

```bash
bash <plugin-path>/bin/install-deps.sh
```

This installs `ffmpeg`, `faster-whisper`, and `yt-dlp` for your platform (macOS / Linux / Windows).

## Use

The plugin is a **two-skill chain** — each step is callable on its own.

### Step 1 — distill the video into notes

```
/video-distill <video-file-or-url>
```

Produces:

```
notes/<slug>/
├── transcript.json        # full transcript with per-segment timestamps
├── frames/
│   ├── f01_<mmss>_<label>.jpg
│   └── ...
├── ANALYSIS.md            # course outline, framework breakdown, key insights
└── SUMMARY.md             # short human-readable overview
```

Frames are pulled **only at moments where the transcript references the screen** — never bulk scene detection. The pass is iterative: first-pass at the obvious moments, self-review, second pass to fill gaps.

### Step 2 — turn the notes into an artifact

```
/distill-to-artifact <slug>
```

Reads `notes/<slug>/`, classifies the source as **skill teaching** vs **app teaching**, then generates either:

- a working `.claude/skills/<derived>/SKILL.md` (with `scripts/`, `references/` if needed), OR
- a self-contained `mockup.html` (Tailwind CDN, no build step) plus `features.md`

You get a checkpoint to override the classification before any files are written.

## Why two skills, not one?

Modular and composable. You can:

- run `/video-distill` and just keep the notes (don't generate anything)
- run `/distill-to-artifact` again on the same notes to try the other output type
- pipe `/video-distill` from one video into `/distill-to-artifact` later, possibly on a different machine

This mirrors the AOS pattern where skills are short, single-purpose, and chained.

## Requirements

- Claude Code (Pro plan or higher)
- Python 3.9+
- ~1 GB free disk per ~2-hour video (audio + frames + model cache)
- CPU only is fine — `faster-whisper` "small" runs at roughly 3× real-time on a modern laptop

## What it produces — work sample

This plugin was built as a portfolio piece. The first canonical run was on Simon Scrapes' *"Creating Your Own Agentic OS"* (24 min) and Nate Herk's *"Build & Sell Claude Code Operating Systems"* (2h 33m). Output of that run is in `<repo>/work-sample/`.

## Limitations

- Transcripts are English-tuned by default; pass `--language fr` etc. (TODO)
- URL inputs require `yt-dlp`; if it can't fetch the URL (private video, paywall), download manually and pass the file path instead
- The HTML mockup is a single-page landing-page format — multi-page wireframe support is planned
- The classifier is heuristic; for genuinely hybrid videos you'll override at the checkpoint

## License

MIT.
