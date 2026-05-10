# Sub-agent prompt template — long transcript analysis

Use this when the transcript has more than ~1500 segments. Spawn a `general-purpose` agent with this prompt (substitute `<TRANSCRIPT_PATH>`, `<EXISTING_CONTEXT>`).

---

Read the JSON transcript at `<TRANSCRIPT_PATH>`. It has N segments from a YouTube/course video.

I need you to produce a structured analysis I can use to (a) understand the content, and (b) decide which specific timestamps need a screenshot.

**Context I already have:** <EXISTING_CONTEXT — paste any prior knowledge: companion videos already analyzed, the speaker's framework, related concepts. If none, write "none" so the agent doesn't fabricate connections.>

**Produce this report (under 1500 words total):**

## 1. Course outline
A list of sections/chapters with their start timestamp `[mm:ss]` and a one-line description. Look for natural transitions ("now let's talk about", "section X", "moving on", "first/second/third"), big topic shifts, and structural cues.

## 2. What's new vs. what I already had
What concepts, components, file names, tools, or techniques does this video teach that my existing context did NOT cover? Be specific — concrete file names, tool names, command examples, folder names. If "EXISTING_CONTEXT" was "none", skip this section.

## 3. Screen-reference timestamps to capture (max 20)
List **at most 20** specific timestamps where the speaker clearly references on-screen content I'd need to see. For each: `[mm:ss] — what's on screen, why I need it`. Prioritize:
- Folder/file structure walkthroughs
- Specific code, config, or markdown shown on screen
- Architecture diagrams
- Live demos of running commands or workflows
- Anything where the speaker says "look at this", "as you can see", "I'm going to show you", "let me pull up"

DO NOT list 50+ moments — be ruthless. Skip moments that are just talking-head shots, generic slides, or repeated content.

## 4. Concrete artifacts mentioned
List specific tools, file paths, MCPs, libraries, services the speaker references (e.g. "Mem0", "Claude Mem", "GitHub", specific scripts, etc.)

## 5. Frameworks / mental models
Named frameworks the speaker introduces (e.g. "The 4 Cs", "The 3 Ms", "9-component pattern"). For each, give the components and a one-line explanation of how they relate.

## 6. Top 3 surprises / non-obvious insights
Things that aren't predictable from the topic — original ideas, counterintuitive advice, specific gotchas.

Cap the report at 1500 words. Cite timestamps as `[mm:ss]` throughout. Don't quote long passages — paraphrase tightly.

**Important: read with bidirectional chunking.** When you find an interesting moment, read the segments BEFORE and AFTER it too — not just the hit. Lead-in often states intent; follow-through gives the example. Linear reading misses both.
