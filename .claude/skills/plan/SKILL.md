---
name: plan
description: Structured planning before implementation. Restates the task, identifies gaps, produces numbered steps with verification.
user-invocable: true
argument-hint: "[task or research question]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Use this skill before implementation to create a reviewable plan. Plans catch wrong assumptions before they become wrong code.

# When to use
- Before any multi-step implementation
- When the task involves 3+ files or components
- When success criteria are unclear
- After an interview, before coding

# Workflow
1. Restate the task in one sentence.
2. Identify missing context and list what you would need to know.
3. **Decompose vertically, not horizontally.** Step 1 is the minimal viable end-to-end pipeline — ugly, stubbed, but end-to-end. Each subsequent step adds one improvement without breaking the pipeline. Reject any plan whose first step is "set up the data layer" / "build the model class" / "scaffold the eval" — those are horizontal slabs and you only find out at the end whether the seams fit.
4. For each step, name the **test-first failing check** that defines "done" for that slice. The test goes before the code. If you can't write a test that would fail without this step's change, the step's success criterion isn't sharp enough — sharpen it before listing the step.
5. For each step, note the verification method (and confirm the test from step 4 is the verification — they should be the same thing).
6. List key assumptions and risks.
7. Recommend: proceed, gather more context, or de-risk first.

# Rules
- Do NOT edit files. This skill produces a plan only.
- **Vertical-slice decomposition is the default.** A plan that says "Phase 1: data; Phase 2: model; Phase 3: eval" is rejected. Rewrite it as "Slice 1: end-to-end pipeline with stub data + stub model + smallest real eval → Slice 2: real data → Slice 3: real model → Slice 4: full eval." Slices land independently; each leaves a working pipeline.
- **Test-first per slice.** Each slice's plan entry names the failing test BEFORE the implementation. The test-writer is a different agent from the implementer (see `/tdd-loop` and `config/models.json:anti_cheat_routing`).
- If the plan exceeds 10 steps, split into phases — but each phase must still be a stack of vertical slices, not a horizontal slab.
- Flag any step that involves a one-way door (hard to reverse).

# Read first
- `CLAUDE.md` (sections 3, 7, 9)
- `docs/research-workflow.md`

# Output template
## Plan
- Task:
- Missing context:
- Vertical slices (each ends with the pipeline working end-to-end):
  1. **Slice 1 (MVE end-to-end):** [what the ugliest-possible full pipeline does] — failing test: `[name and assertion]` — verify by: [method].
  2. **Slice 2 ([one improvement]):** [what changes] — failing test: `[name and assertion]` — verify by: [method].
  3. ...
- Assumptions:
- Risks:
- Recommendation: [proceed / gather context / de-risk first]
