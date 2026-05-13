---
name: to-roadmap
description: Take the grilled design_doc.md and produce a vertical-slice TDD roadmap.md plus the first TODO.md. End-to-end pipeline at low complexity first; each subsequent vertical adds one piece. Each TODO is a TDD task (write failing test, make it pass).
when_to_use: After /interview has filled docs/design_doc.md. At project init (invoked by /init-project step 6). Or mid-project when scope shifts and you need to re-plan.
user-invocable: true
disable-model-invocation: true
argument-hint: "[optional: focus area or specific vertical to plan]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Convert a static design doc into a Kanban-shaped roadmap of **vertical slices**, where Vertical 0 is the embarrassingly minimal end-to-end pipeline and each later vertical adds exactly one piece of real complexity. Each TODO inside the current vertical is TDD-shaped: a failing test precedes any implementation. See `references/vertical-slice-pattern.md` for the full pattern and a worked example.

# Workflow
1. Read `docs/design_doc.md` and `docs/notes.md`. Surface in one paragraph: the goal, the MVE (minimal viable experiment), and the headline success criterion.
2. Identify **Vertical 0 — the smoke test**: the smallest path from input → output that produces SOMETHING. Even if it's a baseline. Even if it's wrong but loud. The point is to prove the pipeline runs end-to-end before adding real complexity.
3. Identify **N successive verticals** (typically 3–7). Each adds ONE conceptual piece (a better baseline, a real dataset, the actual method, a real eval, a sweep). Order by where uncertainty resolves fastest — not by which piece is "foundational".
4. For Vertical 0 only, decompose into TDD tasks. Each task is one of: `write failing test for X`, `make X test pass`, `refactor X (test stays green)`. Each task ≤ 20% of an agent's context window. Each = one commit.
5. Write `docs/roadmap.md` using `references/roadmap-template.md`: Vertical 0 (smoke), Vertical 1, ..., Vertical N. Each vertical block = 3–5 line description + acceptance criterion + name of the test that demonstrates it.
6. Write `docs/TODO.md` with **only Vertical 0's TDD tasks**. Do NOT preemptively decompose later verticals — that's premature. Mark which task is `current`.
7. Append a one-paragraph planning note to `docs/notes.md`: why this vertical order, what was deferred, what assumptions could break.
8. Commit: `plan(roadmap): vertical-slice plan from design_doc; vertical 0 TDD tasks staged in TODO.md`.

# Rules
- **Vertical 0 is allowed to be ugly.** Research code != production code. Hardcoded paths, no abstractions, a single function — fine. Its only job is to surface bugs end-to-end.
- **Fail loudly.** The smoke vertical must crash on any real bug, not silently fallback to synthetic data or default values. Silent fallbacks hide the bugs the smoke vertical exists to find.
- **TDD shape, no exceptions.** Every implementation task is preceded by a test-writing task. The test must be a behavior assertion (a number, a comparison, an invariant), not a shape check (`is not None`, `len > 0`). Anti-cheat routing in `config/models.json` ensures the test-writer and implementer are different families — see `/tdd-loop`.
- **80% Bug Rule.** Most surprises in research are bugs in code, data, hardware, or reference implementation — not discoveries. Vertical 0's job is to surface these early, while the pipeline is still small enough to debug.
- **Do not flat-phase plan.** A horizontal phase list ("week 1: data loader, week 2: model, week 3: training, week 4: eval") is the failure mode. If your output looks like that, restart. The user should reject any roadmap whose Vertical 0 is "set up the data pipeline" — that's not end-to-end.
- **3–7 verticals.** Fewer means each vertical changes too much. More means slices are too thin and you're papering over indecision.

# Read first
- `docs/design_doc.md` (the source of truth)
- `docs/notes.md` (prior discoveries that constrain the plan)
- `references/vertical-slice-pattern.md` (pattern + worked example + anti-patterns)
- `references/roadmap-template.md` (the output skeleton)

# Output
- `docs/roadmap.md` — full vertical list, acceptance criteria, test names.
- `docs/TODO.md` — Vertical 0's TDD tasks only, one marked `current`.
- One-paragraph append to `docs/notes.md`.
- One commit.
