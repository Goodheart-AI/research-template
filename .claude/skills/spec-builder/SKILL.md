---
name: spec-builder
description: Turn clarified intent into a handoff-ready research spec — objective, success criterion, constraints, files, outputs, verification plan, risks. The research /to-prd.
when_to_use: After de-risking and clarification, before major implementation. Use when you have a direction worth pursuing and need to write it down so a different model or human can execute it cold.
user-invocable: true
argument-hint: "[task or research direction]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
This is `/to-prd` for research. The spec is the contract: another agent — a *fresh* one, not the chat that planned this — will implement it. If the spec is mushy, the implementation is mushy, and the model fills the gaps with plausible-looking fiction. A good spec is something an outsider can execute without asking you anything.

Research code is not production code: the spec optimizes for *reproducibility and a clear success signal*, not extensibility. Don't spec a framework; spec the smallest thing that answers the question.

# Workflow
1. **Restate** the task in one sentence so the user can correct it.
2. **Check the gates.** Read `docs/design_doc.md` and `docs/paper/paper.md`. Does this work fit the stated research question, methods, and project type? If it would *deviate* — different method, different metric, scope outside the design doc — say so explicitly and ask whether to update the design doc first. Do not silently spec something the anchors don't sanction.
3. **Decide the depth.** Pipeline-automation / within-distribution work gets a thin spec. Novel R&D gets the full one. See `docs/project-types.md`.
4. **If intent is still fuzzy, drop into grilling mode** — one question at a time, wait for the answer, follow up if mushy, then move on. Keep going until the spec template below is filled with the user's actual answers, not your guesses. (`/interview` is the heavier version of this if the *research question itself* isn't pinned.)
5. **Write the spec** using the template. The verification plan is mandatory and must be concrete: which test, which baseline, which cross-model check.
6. **Show it. Iterate** until the user pushes back on nothing.
7. **Hand off to a different agent to implement.** Don't carry this planning conversation into the implementation context — start fresh with just the spec.

# Rules
- Handoff-ready or it's not done. The test: could someone who wasn't in this conversation execute it?
- Explicit steps over vague summaries. "Implement the eval" is not a step; "add `eval.py` computing top-1 accuracy on the held-out split, compare to the baseline in `experiments/_index.md`" is.
- Separate **implementation** from **verification**. The agent that writes the code does not get to declare it correct (see `/verify`, `/review`).
- **Implementation plan is vertically sliced.** Slice 1 is the MVE end-to-end pipeline (ugly, stubs OK, but every seam connects). Each subsequent slice adds one improvement and leaves the pipeline working. Never structure the plan as horizontal phases ("first build data, then model, then eval") — those defer the only signal that matters until the very end.
- **Per-slice test-first.** For every slice, the spec names the failing test (`tests/test_X.py::test_Y`) and the assertion that defines done. The test is written before the code by a different agent (`/tdd-loop`); the implementer's job is to turn it green. Tests written after the code by the same agent are almost always fake — they assert the function returns *something*, not the right thing.
- The success criterion is *one number or one observation* that decides the question — not a vibe. If you can't name it, the spec isn't ready.
- Minimal viable: prefer porting/reusing a reference repo over building from scratch; name the reference in the spec. Warm-starting from an existing pipeline gives you the seams for free — the cheapest possible MVE.
- Name the confounders up front (implementation bug, leakage, bad baseline, metric mismatch). The 80% Bug Rule means a surprising result is suspect until the confounders are ruled out — bake the checks for them into the verification plan.
- Don't add dependencies without justification in the spec.

# Read first
- `docs/design_doc.md` and `docs/paper/paper.md` (the anchors this spec must align with)
- `docs/research-workflow.md` (De-risk → Specify → Implement → Verify)
- `docs/project-types.md` (how much spec the project type warrants)
- `docs/style-guide.md`, `docs/tool-decision-framework.md`

# Output template
## Spec: [name]
- **Objective:** what we are building and why (one paragraph).
- **Success criterion:** the single number/observation that decides it. Threshold and source of truth.
- **Constraints:** what must hold (no new deps, runtime budget, must reuse module X, must not touch Y).
- **Inputs:** data, configs, model aliases (from `config/models.json` — never literal provider IDs), reference repos to clone/port.
- **Required files / libs / reference repos:** new files to create, libraries to use, `git clone <url> references/<name>` lines.
- **Expected outputs:** artifacts produced (a number, a table in `experiments/_index.md`, a figure, a checkpoint) and where they land.
- **Vertical-slice implementation plan:**
    1. **Slice 1 (MVE end-to-end):** the ugliest version of the full pipeline that runs end-to-end. Stub data, stub model, smallest real eval. Failing test: `[test path and assertion]`. Done when: pipeline produces a number (any number) for the success criterion.
    2. **Slice 2 ([one improvement]):** what changes. Failing test: `[test path and assertion]`. Pipeline stays working.
    3. ... (one slice per improvement; each ends with the pipeline working end-to-end and a green test that would have been red before the change.)
  - Each slice = roughly one commit. Different agent writes each test than implements; tests in slice N must fail without slice N's implementation change (the test-quality check).
- **Verification plan:** which test (`./scripts/verify.sh` or a scoped `pytest`), which baseline to compare against, which calculations get a `cross-verify` (council-of-models) pass. Done by a *different* agent.
- **Risks / confounders:** the ways this could be wrong (bug, leakage, bad baseline, metric mismatch, one-way doors) and the check that catches each.
- **Deviation from anchors:** none, or — exactly how this departs from `docs/design_doc.md` / `docs/paper/paper.md` and why (or: "needs design-doc update first").
- **Open questions:** anything still unresolved. If non-empty, the spec is not handoff-ready yet.

# Anti-patterns
- Drafting the spec before grilling out the success criterion — you'll write a plausible number the user never agreed to.
- A verification plan that says "run the tests" with no baseline and no cross-check — that's not a plan, it's a hope.
- Speccing infrastructure for a question a 30-line notebook would answer.
- Carrying the planning conversation into implementation — pollutes the context; hand the *spec* to a fresh agent.
- Speccing work the design doc doesn't sanction without flagging the deviation — research drifts, but it should drift deliberately.
