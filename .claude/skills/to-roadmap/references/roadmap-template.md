# `docs/roadmap.md` — skeleton

Use this as the literal output structure. Replace placeholders. Keep the order: smoke → adds-one-piece → adds-one-piece → ... → real eval. Do not flatten into phases.

---

```markdown
# Roadmap — <project name>

> Vertical-slice plan generated from `docs/design_doc.md` on <date>.
> Each vertical leaves the pipeline working end-to-end. Each adds one piece of complexity.
> TODO tasks for the **current** vertical only live in `docs/TODO.md`.

## Headline goal
<one sentence from design_doc.md — the thing the project exists to measure or build>

## MVE (minimal viable experiment)
<one sentence — the smallest experiment that would resolve the core hypothesis>

## Success criterion
<the headline number / claim / artifact the project will produce>

---

## Vertical 0 — smoke test (current)

**What it does.** <3–5 lines describing the end-to-end pipeline at its lowest possible complexity. Hardcoded paths fine. Ugly fine. The point is end-to-end, not pretty.>

**Acceptance criterion.** <one concrete thing — a script runs to completion, prints a number in a range, writes a file with expected schema. Must be checkable in < 60s.>

**Demonstrating test.** `tests/test_v0_smoke.py::<test_name>`

**Risk this resolves.** <what bug-class is this vertical surfacing? toolchain? data loading? model loading? eval logic?>

---

## Vertical 1 — <one-piece-added>

**What it does.** <how the pipeline differs from V0. Exactly one conceptual change.>

**Acceptance criterion.** <concrete pass/fail>

**Demonstrating test.** `tests/test_v1_<piece>.py::<test_name>`

**Risk this resolves.** <one sentence>

---

## Vertical 2 — <one-piece-added>

**What it does.** <one change from V1>

**Acceptance criterion.** <concrete>

**Demonstrating test.** `tests/test_v2_<piece>.py::<test_name>`

**Risk this resolves.** <one sentence>

---

## Vertical 3 — <one-piece-added>

<same shape>

---

## Vertical 4 — <one-piece-added>

<same shape>

---

## Vertical N — real eval / publication-ready artifact

**What it does.** <replace toy metric with the real benchmark, or produce the final figure>

**Acceptance criterion.** <produces the artifact named in design_doc.md's "deliverables">

**Demonstrating test.** `tests/test_vN_<piece>.py::<test_name>`

---

## Deferred / out of scope

- <thing the design_doc mentions but the roadmap intentionally does not cover yet — explain why deferred>
- <thing we considered but decided is not on the critical path to the success criterion>
- <thing that's clearly future work once V0–VN land>

## Assumptions that could break this order

- <assumption about hardware, data availability, library compatibility, etc.>
- <assumption about the scientific question itself — if X is wrong, the vertical order changes how>

## Notes for the next agent

- Why this vertical order: <1–2 sentences — usually "resolves the highest-risk uncertainty first" or "the smallest end-to-end path is also the cheapest to debug">
- What's NOT in TODO.md: only V0's tasks are decomposed. V1–VN appear here as descriptions; their TDD tasks get written when V0 lands green.
```

---

## Notes on filling the template

- **Test names matter.** `test_smoke_pipeline_produces_accuracy_in_range` is good — it tells the test-writer exactly what assertion to make. `test_v0` is bad — it tells the test-writer nothing.
- **Risk-this-resolves is load-bearing.** Each vertical should resolve a distinct risk. If two verticals resolve the same risk, collapse them.
- **Deferred section is real.** Things genuinely will be deferred — write them down so a future agent doesn't think they were forgotten.
- **Keep it under 200 lines.** The roadmap is a navigation aid, not a spec. The spec is `docs/design_doc.md`.
