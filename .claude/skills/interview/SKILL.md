---
name: interview
description: One-question-at-a-time research grilling that turns a vague idea into a design doc and roadmap before any code.
when_to_use: A new research direction, a vague hypothesis, or any task where the research question, the success/failure signal, or the project type is not yet pinned down.
user-invocable: true
argument-hint: "[research question or idea]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: core
---

# Purpose
This is `/grill-me` for research. Research code is not production code: the highest-leverage human time is spent *before* implementation — sharpening the question, the falsifier, and the minimal experiment. A bad line of research produces thousands of bad lines of code. Surface the missing pieces by interview, not by guessing.

# Workflow
1. Restate the idea in one sentence so the user can correct it.
2. Walk the **10-question sequence** in `references/question-sequence.md` — **one question at a time**, wait for the answer, ask a follow-up if it is mushy, then move on. Do not batch. Q1–Q8 are always asked; Q9 (management surface) is always asked; Q10 (constitution) and Q11 (tools/infra) are asked for `within-dist` and `novel` projects, and offered as optional for `pipeline`.
3. Only after the questions are answered, draft `docs/design_doc.md` (question, positive/negative result, MVE, prior art, hypothesis + falsifier, feared failure mode, codebase shape, project type, management-surface comment, optional Constitution + Tools/Infra sections) and `docs/roadmap.md` (the phased plan, ordered by what most reduces uncertainty — not by hours).
4. Show both files. Iterate with the user until they say it's right.
   - If you have a reference repo to warm-start from, mention it now — running `/reverse-engineer-codebase <path>` right after this skill seeds `docs/CONTEXT.md` + `docs/codebase-patterns.md` so the inferred conventions are in context for `/derisk` and `/spec-builder`.
   - If you don't have one, that's fine — expect more rounds in `/derisk` to constrain the generation space.
5. Commit them as the first two commits (e.g. `docs: design doc` then `docs: roadmap`) — these are the project's first savegames.

# Rules
- One question at a time. The point is to surface what the user actually knows, not to feel productive.
- Do not draft the design doc or roadmap before the questions are answered. If you draft early, the model fills the gaps with plausible-sounding text and the design doc is now contaminated with fiction the user never said.
- Never skip question 5's "what would change your mind?" — a hypothesis with no falsifier is not a hypothesis.
- Project type (question 8) gates everything downstream: novel R&D wants a lot more grilling/lit-review before any code than within-distribution variation does. Get it right.
- The management-surface answer (Q9) lands as an HTML comment in `docs/design_doc.md` (e.g. `<!-- mgmt-surface: TODO.md -->`) so `/to-roadmap` reads it later. Don't bury it inside prose.
- Do not start implementation. Do not even sketch code.
- If the user is unsure on a question, offer 2–3 plausible answers with tradeoffs and let them pick.

# Read first
- `references/question-sequence.md` (the 10 questions, in order)
- `docs/research-workflow.md` (De-risk → Specify → Implement → Verify)
- `docs/project-types.md` (pipeline-automation vs within-distribution-variation vs novel-R&D)

# Anti-patterns
- Asking all questions in one message — the user answers shallowly and you've learned nothing.
- Drafting `design_doc.md` or `roadmap.md` before the last applicable question is answered — the gaps get filled with plausibility.
- Skipping the falsifier ("what would change your mind?") — you'll confirm the hypothesis no matter what the data says.
- Treating the design doc as final on the first pass — iterate until the user pushes back on nothing.
- Auto-defaulting to TODO.md without asking Q9 — `/to-roadmap` will then write to the wrong surface and the user has to redo it.
