---
name: distill-to-artifact
description: Use when the user has already run `/video-distill` and now wants to convert the resulting notes/<slug>/ folder into a concrete deliverable — either a Claude Code skill (when the source video teaches a workflow / methodology) or a single-page HTML app mockup (when the source video walks through software). Trigger on "/distill-to-artifact", "build the artifact from this distill", "turn these notes into a skill", "make the mockup".
---

> The second half of a two-skill chain. Reads notes produced by `/video-distill` and emits the deliverable.

## What this skill does

Reads `notes/<slug>/ANALYSIS.md` (and supporting files), classifies the source video, then produces ONE of:

- **Skill output** — a working `.claude/skills/<derived>/SKILL.md` (plus optional `scripts/`, `references/`) that captures the workflow/methodology the video taught.
- **App-mockup output** — a single self-contained `mockup.html` (Tailwind CDN, no build step) plus a `features.md` describing each feature visible in the mockup.

The choice is **classification-driven**, but the user gets a checkpoint to override before any files are written.

## Inputs

- `<slug>` — the folder name under `notes/`, OR the full path to a `notes/<slug>/` directory.
- Optional: `<output-dir>` — where to write the artifact. Default:
  - Skill output → `.claude/skills/<derived>/` in the current project
  - App-mockup output → `./<slug>-mockup/` in the current working directory

## Workflow

### Step 1: Locate and read the distill

Find `notes/<slug>/ANALYSIS.md` and `SUMMARY.md`. If not found, stop with: "Run `/video-distill` first." Do NOT silently re-run it.

Read both files end-to-end. Apply bidirectional chunking on `transcript.json` for any moment ANALYSIS.md cites by timestamp — this is where you'll need detail to ground the artifact.

### Step 2: Classify the source video

Decide between **skill** and **app**:

- **Skill teaching** if the video describes: a repeatable workflow, a methodology, a process the speaker follows, a template/scaffold to clone, named frameworks (e.g. "The 4 Cs", "Three Ms"), or specific file/folder structures meant to be reused.
- **App teaching** if the video walks through: software the speaker built or is demoing, screens the user clicks through, features and use cases, or a product pitch.
- **Hybrid** (most common) → still pick one based on which output the user would actually USE. When in doubt, prefer **skill** — it's the more durable artifact.

Score with:
1. Count file/folder/skill names mentioned → high count favors skill
2. Count screen frames showing UI vs file editor → UI favors app, editor favors skill
3. Look for trigger phrases: "you can clone this", "use this prompt", "I built this app", "let me show you the dashboard"

### Step 3: Confirm with user

Show your classification + reasoning + the output path. Ask: "Generate a **skill** or an **app mockup**?" Accept override.

### Step 4a (Skill path): Generate the skill files

Derive a kebab-case skill name from the source title or main topic (max 30 chars). Create the folder layout:

```
.claude/skills/<derived>/
├── SKILL.md
├── scripts/                # only if the source video describes scripts
└── references/             # only if the source video describes reference docs
```

`SKILL.md` structure (mirrors the style at `references/skill-template.md`):

```markdown
---
name: <derived-name>
description: <one paragraph: when to use, what it does, trigger phrases — concrete and specific>
---

> *Adapted from <source-video-title> by <speaker> ([source link])*

## What this skill does

<one-paragraph outcome>

## Workflow

### Step 1: <action>
<details, citing source timestamps where helpful>

### Step 2: ...
```

Pull `Step N` content from ANALYSIS.md's `Course outline` + the relevant transcript moments. Do NOT invent steps the source video didn't cover.

If the source describes scripts (Python, bash) or template files, generate stub `scripts/<name>.py` or `references/<name>.md` — populate them with the structure shown in the source frames, with `# TODO` comments for parts the video skipped.

### Step 4b (App-mockup path): Generate the HTML

Single-page mockup. Self-contained:
- Tailwind CSS via CDN: `<script src="https://cdn.tailwindcss.com"></script>`
- No build step, no external assets except free CDN fonts/icons
- Hero / nav → feature cards → screenshots-or-mocks → CTA

For each feature visible in the source, create a card with:
- Icon (Heroicons via CDN or inline SVG)
- 3-6 word title
- 1-2 sentence description
- Optional inline mock (text, a small SVG, or a placeholder div with realistic copy)

For the screenshots section, **embed the captured frames** from `notes/<slug>/frames/` directly via `<img src="...">` — these are the proof the mockup is grounded in real source content, not invented.

Color palette: extract from the source frames if dominant colors are visible (look at the frame metadata, or eyeball it). Otherwise use a sensible default (slate + indigo or zinc + emerald).

Also write `<output-dir>/features.md`:
- Bullet list of features, each with a one-line description and the source timestamp(s) it came from
- "Out of scope" section listing things the video mentioned but didn't show enough detail on

### Step 5: Write a README in the output dir

Top of file: link back to `notes/<slug>/SUMMARY.md`. List what was generated. Include a one-line install/preview command:
- Skill output: "Drop this folder in your `.claude/skills/` and reload Claude Code"
- App-mockup output: "Open `mockup.html` in any browser"

### Step 6: Self-check

Before finishing, verify:
- Every cited source timestamp actually exists in `notes/<slug>/transcript.json`
- Every embedded frame exists in `notes/<slug>/frames/`
- The artifact's claims are supported by the source — no hallucinated features or skill steps

If any check fails, fix and re-verify. Don't ship a portfolio piece with broken citations.

## When NOT to use this skill

- `notes/<slug>/` doesn't exist → run `/video-distill` first
- The source video was non-instructional (entertainment) → there's nothing to convert
- The user wants something other than a skill or HTML mockup (e.g. a slide deck, a PDF) → out of scope; suggest they use the notes manually

## See also

- `video-distill` — the first skill in the chain
- `references/skill-template.md` — canonical SKILL.md structure
- `references/mockup-template.html` — starting point for the HTML output
