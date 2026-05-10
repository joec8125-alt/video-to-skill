# Canonical SKILL.md template

Use this exact structure when generating a skill from a distilled video.

```markdown
---
name: <kebab-case-name>
description: Use when <trigger conditions — be specific>. <One-line outcome.> Trigger on "<phrase 1>", "<phrase 2>", "/<slash-command>". <ONE invocation = ONE concrete deliverable>.
---

> *Adapted from "<source video title>" by <speaker> ([source link if known]).*

## What this skill does

<one paragraph: the outcome. What does the user have AFTER running it that they didn't have before?>

## Inputs

- `<input 1>` — <description>
- Optional: `<input 2>` — <description with default>

## Workflow

### Step 1: <imperative verb — what to do>

<details. Include any specific commands, tools, or files. Cite source timestamps `[mm:ss]` where the source video shows the step.>

### Step 2: <next action>

<details>

### Step N: ...

## Outputs

<what files/state the skill produces. Be specific about paths and shape.>

## When NOT to use this skill

- <case 1 — be honest about limitations>
- <case 2>

## See also

- <related skill 1>
- <related reference doc>
- <scripts the skill loads on demand>
```

## Frontmatter rules

- **`name`**: kebab-case, max ~30 chars, matches the folder name
- **`description`**: one paragraph. MUST include trigger phrases the user might say. Loaded into context at startup (~100 tokens), so be tight but specific.
- A vague description means the skill won't trigger. A too-broad description means it triggers when it shouldn't.

## Body rules

- **Steps are imperative**: "Verify dependencies", not "We verify dependencies".
- **Cite source timestamps** when describing a workflow step that came from the source video.
- **Don't invent steps** the source video didn't cover. If the source was vague on a step, write `<TODO: source video doesn't specify; ask user or default to X>`.
- **Reference scripts/refs by relative path** from the skill folder: `scripts/foo.py`, `references/bar.md`.
- **Progressive disclosure**: aim for the body under 200 lines (~1k–3k tokens). Push detailed examples / API references / templates into `references/` (load-on-demand).

## Self-check before shipping

- Every cited timestamp exists in the source `transcript.json`
- Every script path mentioned exists
- The "What this skill does" paragraph is true if you read only the description + that paragraph
- A new user could follow Step 1 → Step N without watching the source video
