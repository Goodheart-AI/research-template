---
name: grill-with-docs
description: One-question-at-a-time grilling of a proposed plan against the project's already-decided anchors — CONTEXT.md, design_doc.md, paper.md, ADRs, codebase-patterns.md. Catches terminology drift, scope deviation, and silent re-litigation of decided questions. Like /interview, but for ACTIVE projects where anchors already exist.
when_to_use: You have a draft plan/spec/change AND existing anchors (docs/CONTEXT.md, docs/design_doc.md, docs/paper/paper.md, docs/adr/*, docs/codebase-patterns.md). Run before /spec-builder or /plan.
user-invocable: true
argument-hint: "[the proposed plan or change in 1-2 sentences]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
`/interview` is for new projects with no anchors. `/grill-with-docs` is for active projects where load-bearing decisions are already encoded — the design doc, the glossary, ADRs, codebase patterns. The risk in an active project is **silent drift**: terms re-defined, scope re-expanded, decisions re-litigated without anyone naming the deviation. The model doesn't know it just contradicted ADR 0004; the user doesn't notice it slipped a new failure mode into the spec. This skill grills the proposed change against the anchors, one question at a time. Catches drift before it becomes contamination.

# Workflow
1. Restate the proposed work in one sentence so the user can correct it.
2. **Load the anchors first** — before asking the first question:
   - `docs/CONTEXT.md` (glossary)
   - `docs/design_doc.md` (intent, methods, falsifier)
   - `docs/paper/paper.md` if present (publication target, claims)
   - `docs/adr/index.md` and the ADRs it points to (load-bearing decisions)
   - `docs/codebase-patterns.md` if present (from `/reverse-engineer-codebase`)
3. Walk the **6 questions in `references/grilling-protocol.md`** — one at a time, wait for the answer, ask the sharpening follow-up if it's mushy, then move on. Do not batch.
4. After all 6 are answered, **classify the proposal**:
   - **Aligned** — anchors hold. Proceed to `/spec-builder` or `/plan`.
   - **Deviation from anchors** — write an ADR via `/adr-write` first, THEN proceed.
   - **Reopens a settled question** — restart `/interview` for that branch. The proposal isn't a plan; it's a new direction.
5. Record the classification + the answers (one line each) in `docs/notes.md` so the next agent can audit the trace.

# Rules
- **One question at a time.** Pocock-style. The point is to surface what the user actually believes, not to feel productive. Batched questions get shallow answers and the contamination slips through.
- **Read the anchors before asking the first question.** Don't waste the user's time on a question whose answer is in `CONTEXT.md`. If the proposal already conflicts with the glossary, lead with that — Q1 just becomes "are you aware this redefines `<term>`?".
- **Q4 (AI-safety failure modes) is non-negotiable.** Skip it and you'll write reward hacking, capability uplift, or eval contamination into the spec. Every research change has a safety surface — small, but never zero.
- **Q5 (anti-cheat baseline) is non-negotiable.** Same-family review preserves the implementer's blind spots. The proposal must name reviewer/implementer families, or the answer is "I haven't thought about it" and you stop until they do.
- **Don't draft the spec/plan here.** This skill stops at "classified". Drafting is `/spec-builder`.
- **If the proposed change touches `docs/CONTEXT.md`, `docs/design_doc.md`, or `docs/adr/*`, that's a Tier-1 deviation** — require ADR before proceeding. No exceptions for "small wording tweaks".

# Read first
- `references/grilling-protocol.md` — the 6 questions in order.
- `docs/CONTEXT.md`, `docs/design_doc.md`, `docs/paper/paper.md`, `docs/adr/`, `docs/codebase-patterns.md` — the anchors. Load these before asking Q1.
- `docs/safety-patterns.md` — Q4 references the failure-mode taxonomy here.
- `docs/agent-roles.md` — Q5 references the anti-cheat invariant here.

# Anti-patterns
- **Asking all 6 questions in one message.** The user picks the easiest two and ignores the rest. Failure mode: the spec ships with three unanswered questions buried as plausibility.
- **Drafting the spec or plan before all 6 are answered.** Same failure as `/interview` — the model fills gaps with text the user never said, and now the spec contains fiction the next agent treats as ground truth.
- **Skipping Q4 because "this isn't really a safety change".** Eval-contamination surfaces, reward-hacking surfaces, and capability-uplift surfaces show up in changes that nobody flagged as safety-relevant. That's how they get through.
- **Letting the user redefine a `CONTEXT.md` term without writing an ADR.** Silent terminology drift = contamination at scale. The downstream code uses the new meaning; the paper uses the old one; the eval splits the difference badly.
- **Inferring alignment from "the user didn't push back".** Alignment is positive confirmation, not absence of objection. Get an explicit yes on each question before moving on.
- **Treating the anchors as suggestions when the proposal is exciting.** Excitement about a result is evidence of bullshit (the 80% Bug Rule); excitement about a plan that contradicts an ADR is the same energy aimed earlier in the pipeline.
