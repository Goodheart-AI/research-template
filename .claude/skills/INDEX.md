# Skill Index

Single-file grid of every skill in this template. One line per skill, sorted by **criticality** (core → high → medium → low) then alphabetical.

When in doubt, the AGENTS.md "Pointers" block tells you which skill kicks off which workflow phase. `/research-rhythm` routes you if you're lost.

## Core (must-have)

| Skill | Domain | Project types | When to use (one line) |
|---|---|---|---|
| /quick-start | core | all | 30s zero-question setup; agent picks defaults (Mode A). Escape hatch to /init-project. |
| /init-project | core | all | 10-step grilled setup wizard (Mode B); calls /interview + /curate-template + /warm-start + /to-roadmap + /review-plan. |
| /interview | core | all | One-question-at-a-time research grilling — vague idea → design_doc + roadmap. |

## High

| Skill | Domain | Project types | When to use |
|---|---|---|---|
| /grill-with-docs | core | all | One-question-at-a-time anti-drift sweep of a plan against existing anchors (CONTEXT.md, design_doc, paper, ADRs). |
| /research-rhythm | core | all | The orchestrator. Detects current state, routes to next skill with exact command. Use when lost. |
| /to-roadmap | core | all | Take grilled design_doc → vertical-slice TDD roadmap + Vertical-0 TODO. End-to-end at low complexity first. |
| /review-plan | research-method | all | Send roadmap + TODO to a DIFFERENT model for principles review. Catches graceful fallbacks before code. |
| /tdd-loop | core | all | Test-first per vertical slice. Test-writer ≠ implementer ≠ reviewer. Prevents fake-test cheating. |
| /spec-builder | core | all | Clarified intent → handoff-ready research spec (objective, success, verification plan, risks). |
| /plan | core | all | Structured planning before implementation. Restate task, identify gaps, numbered steps + verification. |
| /derisk | research-method | all | Find the cheapest experiment that reduces uncertainty most. Notebook-mode vibe-coding is right here only. |
| /experiment | research-method | all | Shape an idea into a minimal viable experiment — one question, clear pass/fail, points to next decision. |
| /verify | research-method | all | Route between fast scoped checks, council-of-models, and manual inspection. Never claim verified without checking. |
| /warm-start | core | all | Clone 1-3 existing research codebases into references/, analyze for patterns to port. |

## Medium

| Skill | Domain | Project types | When to use |
|---|---|---|---|
| /adr-write | core | all | Record load-bearing architectural decisions. Includes Safety Implications + Revisit-If sections. |
| /anchor-paper-to-code | research-method | all | Check paper and codebase still agree. Discrepancy report; doesn't edit either. |
| /cross-verify | research-method | within-dist, novel | Council of models for a critical calc or surprising result. 2-of-3 agree → high confidence. |
| /curate-template | core | all | Slim .claude/skills/ + .claude/hooks/ to the project's domain. Archives non-matching to docs/skills-archive/. |
| /distill-context | lit | novel, within-dist | Wall of papers/threads/notes → structured prior-art memo in design_doc §Prior Art. |
| /golden-principles-audit | research-method | all | Periodic drift sweep. Reports, doesn't auto-fix. Five categories. |
| /handoff | core | all | Write docs/handoff.md at end of a TODO so a fresh agent resumes cold. |
| /literature-review | lit | novel, within-dist | Structured literature review / prior-art memo for a research question. |
| /reverse-engineer-codebase | core | pipeline, within-dist | First-touch on a forked codebase. Seeds CONTEXT.md + codebase-patterns.md. |
| /review | research-method | all | Adversarial second pass. Finds bugs, missing verification, wrong assumptions, overcomplication. |

## Low

| Skill | Domain | Project types | When to use |
|---|---|---|---|
| /skill-creator | core | all | Walk a researcher through creating their own domain-specific skill. The workshop "build your own skill" exercise. |

---

## How to use this index

- **First time on the template?** → `/quick-start` (Mode A, 30s) or `/init-project` (Mode B, 15 min).
- **Lost mid-project?** → `/research-rhythm` routes you to the next state.
- **Want to add a skill?** → `/skill-creator` (and see `docs/agent-skills-guide.md`).
- **The state contract** (transitions, anti-cheat per state) lives in `../WORKFLOW.md`.
- **The method** (80% Bug Rule, MVE, Graduation Pattern) lives in `../docs/research-workflow.md`.
