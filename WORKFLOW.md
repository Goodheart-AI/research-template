# WORKFLOW.md — The dev loop as a contract

> **What this file owns**: the state-machine contract (transitions, artifacts, anti-cheat per state). Read by `/research-rhythm`. Keep terse and table-heavy. The method "why" lives in [docs/research-workflow.md](docs/research-workflow.md). The workshop runbook lives in [docs/workshop-workflow.md](docs/workshop-workflow.md).

This file is the executable definition of the research rhythm. `AGENTS.md` is
the map; `WORKFLOW.md` is the state machine. If a state, transition, or
multi-model rule isn't here, it doesn't exist. The orchestrating skill
(`/research-rhythm`) reads this file to decide what's next.

## States

A TODO (or, for a multi-TODO objective, a roadmap line) moves through:

  Idea → Derisk → Spec → Plan → Implement → Review → Verify → Done

Loop freely within {Derisk, Spec, Plan}. A TODO MUST pass through Review and
Verify (with multi-model routing) before Done. A failed Verify returns to
Implement (small fix) or Spec (rethink). `/cross-verify` escalates from
Review/Verify when a result is load-bearing or a critical path was touched.

## Transitions

| From → To                       | Trigger skill                       | Required artifact                                                            | Model role                                                                       |
|---------------------------------|-------------------------------------|------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| Idea → Idea (stubbed)           | `/quick-start`                      | stub `docs/design_doc.md` + `docs/TODO.md`. 30s zero-question stub. Generalist defaults: novel R&D, core domain, `RESEARCH_GUARD` off. Escape hatch to `/init-project` for the full grilled flow. | `tasks.implement` (fast_operator)                                                |
| Idea → Derisk (new project)     | `/interview`                        | `docs/design_doc.md` + `docs/roadmap.md`                                     | `tasks.interview` (supervisor)                                                   |
| Idea → Derisk (forked codebase) | `/reverse-engineer-codebase`        | `docs/CONTEXT.md` + `docs/codebase-patterns.md`                              | `tasks.implement` (fast_operator) for inventory; `tasks.plan` (supervisor) for distill |
| Derisk → Spec                   | `/derisk` then `/spec-builder`      | `experiments/YYMMDD_*/hypothesis.md` row in `experiments/_index.md` → `docs/spec-N.md` | `tasks.derisk` (fast_operator) → `tasks.plan` (supervisor)                       |
| Spec uncertainty                | `/grill-with-docs` BEFORE `/plan`   | hardened spec; optionally a new `docs/adr/NNNN-*.md` via `/adr-write`        | `tasks.plan` (supervisor)                                                        |
| Spec → Plan                     | `/plan`                             | `docs/plan.md` + rows in `docs/TODO.md` — **vertical slices only** (no horizontal phases) | `tasks.plan` (supervisor)                                                        |
| Plan → Test-first (per slice)   | `/tdd-loop` (step 1: red)           | `tests/test_X.py` with a failing assertion that encodes the slice's success | `tasks.test_writer` (anti_cheat) — family ≠ implementer                          |
| Test → Implement                | `/tdd-loop` (step 2: green)         | code that turns the failing test green; nothing else regresses               | `tasks.implement` (fast_operator) — family ≠ test_writer                          |
| Implement → Review              | `/tdd-loop` (step 3: test-quality) + `/review` | review confirms test fails without the change (revert-and-check)             | `tasks.review` (anti_cheat) — family ≠ implementer AND ≠ test_writer             |
| Implement → Review              | `/review`                           | review comment block on the commit/PR                                        | `tasks.review` (anti_cheat) — family ≠ implementer                               |
| Review → Verify                 | `/verify`                           | `./scripts/verify.sh` green + test logs                                      | `tasks.review` family (anti_cheat) — family ≠ implementer                        |
| Critical-path touch (any state) | `auto_route_review.py` recommends `/cross-verify` | `.coordinator/council_*.json` (3-family vote per `config/critical_paths.json`) | `tasks.cross_verify` council (anthropic + openai + google)                       |
| Verify → Done                   | `/handoff`                          | `docs/handoff.md` + `CHANGELOG.md` entry                                     | `tasks.handoff_writer` (fast_operator)                                           |
| Periodic (any state)            | `/golden-principles-audit`          | `docs/agent-learnings/YYYY-MM-DD-*-audit.md`                                 | local script + skill                                                             |
| Paper drift signal              | `/anchor-paper-to-code`             | drift report under `docs/paper/`                                             | `tasks.anchor_paper_to_code` (supervisor, fresh_session)                         |
| New domain workflow             | `/skill-creator`                    | `.claude/skills/<name>/SKILL.md`                                             | `tasks.plan` (supervisor)                                                        |
| Prior-art needed                | `/literature-review`                | review memo under `docs/paper/` or `docs/notes.md`                           | `tasks.literature_review` (deep_research)                                        |
| Designing an experiment         | `/experiment`                       | `experiments/YYMMDD_*/README.md` + row in `experiments/_index.md`            | `tasks.derisk` (fast_operator)                                                   |

## The anti-cheat rule (load-bearing)

The model that writes the code does not review or verify it. Configured in
`config/models.json:anti_cheat_routing`. Reviewer / verifier / test-writer
are picked from `fallback_order` excluding the implementer's provider family.

- Single-provider `.env`: rule degrades to "different conversation, same
  model" — weaker but still useful. The router prints the chosen model in
  every review/verify output so the degradation is visible.
- Anti-cheat tasks: `review`, `test_writer`, `cross_verify`
  (`anti_cheat_routing.applies_to_tasks`).
- `auto_route_review.py` injects routing recommendations on every `/review`
  and `/verify` prompt; touches to paths in `config/critical_paths.json`
  auto-recommend `/cross-verify` before merge.

## Artifacts per state

| State        | Artifact                                                                            |
|--------------|-------------------------------------------------------------------------------------|
| Idea         | `docs/design_doc.md` (+ `docs/CONTEXT.md` and `docs/codebase-patterns.md` if forked) |
| Derisk       | `experiments/YYMMDD_<name>/hypothesis.md` + row in `experiments/_index.md`          |
| Spec         | `docs/spec-N.md` (optional ADR on deviation: `docs/adr/NNNN-*.md`)                  |
| Plan         | `docs/plan.md` + rows in `docs/TODO.md`                                             |
| Implement    | code + tests + commits (each TODO = one commit)                                     |
| Review       | review comment block in PR or commit message                                        |
| Verify       | test logs + `./scripts/verify.sh` green trace                                       |
| Cross-verify | `.coordinator/council_*.json` (3-family vote)                                       |
| Done         | `docs/handoff.md` + `CHANGELOG.md` entry                                            |

## Control plane

**Default:** markdown TODOs in `docs/TODO.md`. Each row = one commit; each
commit references the row. The agent picks the next unchecked TODO whose
preconditions are met. The repo is the system of record.

**Optional:** Linear (or Symphony-style) integration. With a tracker key in
`.env`, an orchestrator mirrors TODO rows to issues and lets the agent grab
the next one. The tracker is a *view*; markdown is the source of truth.
Diverge from the markdown and you lose the agent.

## Escalations

| Signal                                  | Path                                                                              |
|-----------------------------------------|-----------------------------------------------------------------------------------|
| Reviewer rejects                        | back to Plan (or Implement if minor)                                              |
| Verify fails                            | back to Implement (Spec if the spec was wrong)                                    |
| Council split on `/cross-verify`        | human adjudicates → record decision in `docs/adr/NNNN-*.md` via `/adr-write`      |
| `/golden-principles-audit` finds P0     | open a TODO to fix; do NOT silently paper over with a code change                  |
| Stuck or "what's next?"                 | `/research-rhythm` reads repo signals and routes you                              |
| Same workflow gap hit twice             | update this file + the relevant skill (the ratchet, per `docs/research-workflow.md`) |

## When NOT to use the full workflow

| Project type                  | Cut path                                                       |
|-------------------------------|----------------------------------------------------------------|
| Pipeline automation           | Idea → Derisk → Implement → Verify (skip Spec/Plan)            |
| Within-distribution variation | Idea → Derisk → Spec → Implement → Verify (skip Plan)          |
| Novel R&D                     | Full workflow. 70–80% of the project lives in Derisk.          |

See `docs/project-types.md`. The project type is recorded in
`docs/design_doc.md` after `/interview`.

## How to extend

When a workflow gap shows up twice: add the rule to this file (state,
transition, or escalation row); if it's a workflow, fold it into the
relevant `.claude/skills/<name>/SKILL.md` (or create one via
`/skill-creator`). Don't create a parallel `WORKFLOW-X.md` — there's
exactly one.

## Pointers

- Method (*why*): `docs/research-workflow.md`. Map: `AGENTS.md`.
- Roles: `docs/agent-roles.md`. Routing: `config/models.json`.
- Critical paths: `config/critical_paths.json`. Safety: `docs/safety-patterns.md`.
- Project types: `docs/project-types.md`. Orchestrator: `.claude/skills/research-rhythm/`.
