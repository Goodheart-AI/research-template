---
name: derisk
description: Find the cheapest experiment that reduces uncertainty the most. The phase where notebook-mode vibe-coding is the right move.
when_to_use: Before committing to a direction; when the team risks building infrastructure before learning the key thing; when a dependency, reproduction step, or assumption is the blocker.
user-invocable: true
argument-hint: "[proposal, experiment, or technical direction]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
70–80% of a research project is de-risking. The first goal is not polish — it's information gain per unit effort. **This is the one phase where vibe-coding is correct**: disposable code in a Jupyter cell, copy-pasted freely from anywhere, hardcoded paths, no tests. The code does not matter; only the result does. Resist the urge to build infra before you understand the problem.

# The loop
1. **Core uncertainty.** What's the one thing we don't know that gates the whole direction?
2. **Falsifier.** What result would actually change my mind? (If nothing would, the question isn't sharp — go back to `/interview`.)
3. **Cheapest experiment.** What's the smallest, fastest, most discriminating check? Prefer instrumenting existing code over building anything.
4. **Warm-start check** (before writing from scratch): does a repo already do ~80% of this? If yes — clone it into `references/`, change the few lines you need, run it, look at the output. See `references/warm-start.md`. An empty cell beats an empty repo, but a working repo beats both.
5. **Run it.** In a notebook. Hacky is fine.
6. **Read the data.** Actually look — distributions, examples, failure cases. Don't trust a summary statistic you didn't eyeball.
7. **Decide.** Proceed / kill / spawn a sharper sub-experiment. Write the decision down.

# Rules
- Vibe-code freely *here* — and nowhere downstream. The graduation to real implementation happens in `/spec-builder`, not in this skill.
- Smaller, faster, more discriminating beats bigger and more "complete".
- A result that excites you is a result to double-check, not celebrate. Excitement is evidence of bullshit. If the result is surprising, assume a bug first (see `/cross-verify`).
- Don't `try/except: pass` your way past a blocker. If a dependency won't install or a repro won't reproduce, that *is* the finding — surface it loudly.
- If you're touching many files or it's taking hours, you've left de-risk territory. Stop and `/plan`.

# Output
Write the plan into a new run folder `experiments/YYMMDD_<short-name>/` using the structure in `experiments/_template.md`, and add a one-paragraph entry to `experiments/_index.md` under **De-risk**.

## De-risk recommendation (also goes in the run folder)
- Core uncertainty:
- What would change my mind:
- Warm-start candidate (repo, if any):
- Cheapest discriminating experiment:
- How to run it (notebook / instrument existing code):
- If positive → next move:
- If negative → next move:

# Read first
- `docs/research-workflow.md` (the De-risk phase)
- `references/warm-start.md`
- `experiments/_index.md` and `experiments/_template.md`

# Next step (skill chaining)
When the de-risk loop yields a clear direction worth building (the result was informative AND the recommendation is "proceed"):

1. **If the direction is well-specified** (you know what to build, what to test, what success looks like): invoke `/tdd-loop` with the first vertical slice's failing-test name as the argument. `/tdd-loop` will pull `/spec-builder` + `/plan` + `/review` as its pre-steps automatically.
2. **If the direction is real but underspecified** (you know it's worth pursuing but the implementation shape is fuzzy): invoke `/spec-builder` first to write a handoff-ready spec, which then chains into `/tdd-loop`.
3. **If the result killed the direction**: don't chain — return control to the user with a summary of what was killed and the next-best alternative. They'll decide what to grill next.
4. **If the result was inconclusive** (you couldn't run the experiment, or the data didn't separate): loop — propose a sharper sub-experiment and rerun `/derisk` on it.

Default action: option 1. Most de-risks that succeed produce enough spec to TDD against directly.
