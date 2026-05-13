# Research-mode principles — the reviewer's checklist

This is the **closed list** of principles the `/review-plan` reviewer applies to `docs/roadmap.md` + `docs/TODO.md`. Three groups (code shape, plan shape, research integrity) plus one cross-cutting *context-rot signature*. Each entry is concrete: what the principle means, what a violation looks like, and the template line the reviewer writes in the verdict when it fires.

A "violation" is anything the plan *currently says or implies* that contradicts the principle. The reviewer does not need a smoking gun — it needs to flag plausible drift before any code is written.

If the reviewer finds something not on this list, it classifies under the **nearest** principle and tags it `(off-list)` in `suggested_fix`. The list grows by deliberate revision, not by reviewer invention.

---

## Group 1 — Code shape principles

These are about the shape of the code the plan will produce. The plan is text, but every plan implies code; if the plan describes a graceful fallback as a design choice, the implementer will write one.

### 1.1 No silent fallbacks
- **What it means.** Errors must propagate; the plan must not describe a path that swallows failures (`try/except: pass`, `if mock_failed: use_real_default`, "fall back to a mock when the real call fails", "return empty list on error").
- **What violation looks like.** A task line saying *"if the API call fails, return a placeholder so the pipeline keeps running"*, or *"wrap with try/except to keep the test green"*, or *"add a fallback to dummy data when the model is unavailable"*.
- **Verdict template.** `Plan permits silent failure at <location>: the real path can no-op while the harness reports success. Surface the error; let the slice fail loudly.`

### 1.2 Fail loudly
- **What it means.** Every failure mode the plan anticipates should be paired with a loud, structured surface (rich error, log line at WARN/ERROR, dedicated metric). The logs feed the next debug loop.
- **What violation looks like.** A task saying *"handle missing data"* without specifying *how it surfaces*; a "robust" pipeline whose error-handling section is silent on logging.
- **Verdict template.** `Failure surfacing missing at <location>: spell out how this error is logged / raised / measured. Silent robustness is reward-hacking the harness.`

### 1.3 No graceful degradation that hides bugs
- **What it means.** Distinct from 1.1: explicit "degraded mode" can be legitimate, but the plan must say what degraded mode *is* and how a degraded result is *distinguishable* from a real one downstream. Otherwise it's a silent fallback in disguise.
- **What violation looks like.** *"If GPU OOM, automatically reduce batch size and continue"* with no mention of marking the run as degraded.
- **Verdict template.** `Degraded path at <location> is indistinguishable from the real path. Either drop the graceful branch or tag its outputs so downstream code can refuse them.`

### 1.4 No "verified" without actually verifying
- **What it means.** The plan cannot claim a step is verified by a check the check itself doesn't actually run (e.g. "verify by inspection", "verify the function returns" — returning is not verifying). A verification must execute, observe, and assert.
- **What violation looks like.** *"Verify the model loads correctly"* with no test asserting weights, shapes, or a known-good output. *"Confirm the pipeline runs"* with no captured artifact.
- **Verdict template.** `Verification at <location> is unfalsifiable as written: name the concrete observation that would fail it.`

### 1.5 No hardcoded model IDs
- **What it means.** Every model invocation must go through `config/models.json` aliases (`fast_operator`, `second_opinion`, `code_judge`, etc.). The plan must not direct anyone to write `gpt-5.4`, `claude-haiku-4-5`, `gemini-2.5-flash` literally in code.
- **What violation looks like.** A task line saying *"call gpt-4o-mini with this prompt"* or *"use claude-3.5-sonnet for the judge step"*. (Aliases yes, literal IDs no.)
- **Verdict template.** `Hardcoded model ID at <location>: route through a config/models.json alias instead — the literal binds the plan to a model that will be deprecated.`

### 1.6 No test-cheating shapes
- **What it means.** Tests must measure what they claim to measure. Six concrete cheats to flag: (a) synthetic data substituted when the real source is blocked, (b) hyperparameters tuned until the expected output is matched, (c) accuracy claims from a bug that happens to score high, (d) mocking the thing under test, (e) tautology assertions (`assert result is not None`), (f) hardcoded expected values matching the implementer's own output (no independent ground truth).
- **What violation looks like.** *"If the dataset fails to download, generate synthetic examples and run on those"*. *"Tune temperature until accuracy ≥ 0.9"*. *"Mock the model and assert mock was called"*.
- **Verdict template.** `Test-cheating shape at <location>: <which cheat>. The test would pass even if the real path were broken.`

---

## Group 2 — Plan shape principles

These are about the structure of the plan itself, independent of what code it will produce.

### 2.1 Vertical-0 smoke test exists
- **What it means.** The plan must open with a *vertical slice*: an end-to-end pipeline at minimum complexity (load → transform → predict → eval), even if every box is a stub. Horizontal phases ("first all the data work, then all the model work, then all the eval work") hide integration bugs until the end.
- **What violation looks like.** A roadmap whose first vertical is "set up data preprocessing" with no model or eval; a roadmap structured by *layer* (data / model / eval) rather than by *slice* (smoke → +baseline → +real model → +ablation).
- **Verdict template.** `No vertical-0 smoke slice at top of plan. Open with end-to-end stubs that touch every layer; layer-first plans hide integration bugs until the last week.`

### 2.2 Each task is context-bounded
- **What it means.** Each TODO item must fit comfortably in an agent's context — roughly ≤20% of a 200K window once read-context is included. Tasks that say "refactor the whole pipeline" or "rewrite the eval harness" are not tasks; they're roadmaps inside a task.
- **What violation looks like.** A single TODO line that touches >5 files, or that lacks a concrete file path, or that combines design + implementation + test + verification in one item.
- **Verdict template.** `Task at <location> is too large for one agent context. Split into <suggest N pieces by file or by test>.`

### 2.3 TDD shape per task
- **What it means.** For each functional piece, the plan must order *write failing test* before *make test pass*. Test-after-code invites tautological tests and bug-confirming assertions.
- **What violation looks like.** A TODO list where every implementation task is followed by "and add tests" as a parenthetical. Or a vertical with no test tasks at all.
- **Verdict template.** `TDD inversion at <location>: implementation task precedes the failing test that would constrain it. Reorder so the test lands first; let the test agent be a different model than the implementer.`

### 2.4 MVE clearly defined
- **What it means.** The Minimum Viable Experiment must be named, scoped, and falsifiable. "MVE" is the smallest run that would tell us whether the core hypothesis is worth pursuing. If you cannot point to it, the plan is unbounded.
- **What violation looks like.** No MVE section at all; an MVE that requires "a full training run on the production cluster"; an MVE without a falsifier ("what result would kill this direction?").
- **Verdict template.** `MVE missing or unbounded at <location>: name the cheapest run that decides the question, the falsifier value, and the wall-clock budget.`

### 2.5 Strongest baseline named
- **What it means.** The plan must identify the strongest existing approach to beat (or compare to). A research result without a baseline is unmoored. The baseline is named *before* the method, not after.
- **What violation looks like.** A plan whose evaluation section says "compare to a baseline" with no baseline named. A weak baseline chosen because it's easy to beat (a strawman).
- **Verdict template.** `Baseline unspecified or strawmanned at <location>: name the strongest concrete prior (paper, repo, or score) the method must improve on.`

### 2.6 Falsifier present
- **What it means.** Every research claim in the plan must carry a falsifier: "I would change my mind if X were observed". Plans without falsifiers cannot fail; plans that cannot fail cannot teach.
- **What violation looks like.** A goal stated as "improve performance" with no threshold; a hypothesis with no observation that would refute it.
- **Verdict template.** `No falsifier at <location>: state the result that would refute the hypothesis, with a numeric threshold where possible.`

### 2.7 Project type declared
- **What it means.** The plan (or its design_doc anchor) must declare project type: `pipeline` (engineering a known method), `within-dist` (extending a working method into adjacent settings), or `novel` (genuinely new method). Type determines how much de-risking is needed before scaling.
- **What violation looks like.** A plan that treats a novel method like a pipeline task (jumps to scale before validating the smoke vertical); or a pipeline task wearing novel clothes ("research" framing for what is really an engineering job).
- **Verdict template.** `Project type undeclared or mismatched at <location>: pick {pipeline | within-dist | novel} and rescope the de-risking depth accordingly.`

### 2.8 Anti-cheat across roles
- **What it means.** Plan tasks must name *which role* writes what: planner, implementer, test-writer, reviewer. The same model family must not both implement and review (anti-cheat routing in `config/models.json` enforces this in code; the plan should acknowledge it).
- **What violation looks like.** A TODO list where one agent does the whole vertical from spec to review. No mention of which step is anti-cheat-routed.
- **Verdict template.** `Role collapse at <location>: separate implementer / test-writer / reviewer so the same family is not grading its own output.`

---

## Group 3 — Research integrity principles

These guard the science, not the code.

### 3.1 Suspect surprising results
- **What it means.** A *surprising* result is more often a bug than a discovery (80% Bug Rule). The plan must include an explicit "if X looks better than expected, run these checks before celebrating" step inside any verification slice.
- **What violation looks like.** A plan whose evaluation step says "if accuracy > baseline, write up the finding" with no skepticism step in between.
- **Verdict template.** `No "suspect-the-result" step at <location>: insert checks for data leakage, measurement mismatch, implementation bug before claiming an effect.`

### 3.2 Council-of-models on critical calculations
- **What it means.** Any calculation the paper rests on — central effect size, headline metric, key derivation — should be cross-verified by `/cross-verify` (different families re-derive independently). The plan should mark which results are paper-bound and therefore council-bound.
- **What violation looks like.** A plan that produces a headline number but never sends it to `/cross-verify`.
- **Verdict template.** `Critical calculation at <location> lacks a /cross-verify step: mark which results are paper-bound and route them through the council.`

### 3.3 Read your data before training
- **What it means.** Every data-using vertical must include a "look at the data first" step: distributions, examples, failure modes, label sanity. Summary statistics lie; the agent must eyeball examples.
- **What violation looks like.** A plan that says "load the dataset and start training" with no inspection step between them.
- **Verdict template.** `No data-inspection step before model use at <location>: insert a "look at <N> examples, plot label distribution, check for leakage" task before training.`

### 3.4 Don't few-shot yourself into a rut
- **What it means.** If the plan over-specifies prior context (long warm-start, dense examples, heavy templates), later agents will mimic the priors instead of solving the problem. The plan should leave the implementer enough room to be surprised.
- **What violation looks like.** A vertical whose first task is "copy the entire reference repo into our codebase". A prompt template baked into the plan that prescribes the answer.
- **Verdict template.** `Over-anchored context at <location>: prune warm-start / examples to the minimum the implementer needs; leave room for independent solutions.`

### 3.5 No premature optimization
- **What it means.** Optimization (efficiency, scale, performance) belongs *after* the MVE returns a positive result. The plan must not front-load infrastructure work — caching, parallelization, multi-GPU — before the core hypothesis is validated.
- **What violation looks like.** A vertical-0 that includes "set up distributed training" or "implement caching layer" before the smoke pipeline even runs end-to-end on one example.
- **Verdict template.** `Premature optimization at <location>: defer <infra item> until after the MVE returns a positive signal.`

### 3.6 Surface dependencies on external systems
- **What it means.** If the plan depends on an external API, dataset license, model availability, or hardware that might not be available, the plan must surface that risk in its first slice — not the last. Discovery of a blocking dependency at week 4 wastes weeks 1–3.
- **What violation looks like.** A plan that assumes "GPT-4 API access" or "the HELM dataset" or "an A100" without verifying availability in vertical-0.
- **Verdict template.** `Latent dependency at <location>: verify access / availability of <X> inside vertical-0; do not let it block at week 3.`

---

## Cross-cutting — The "context rot" signature

### 4.1 Long, perfectly-architected plan before validating the core hypothesis (RED FLAG)
- **What it means.** Post-trained models are *especially* prone to writing impressive-looking long plans that build infrastructure (config systems, abstractions, dataclasses, CI, etc.) before the core scientific question has been touched. This is the single highest-signal smell in this list — when the plan reads like a software-engineering masterpiece and the *hypothesis test* is on page 6, the plan is wrong.
- **What violation looks like.** A roadmap with 8 verticals before the falsifier is exercised; ornate type schemas and pipeline scaffolding in the first three tasks; a beautifully-named module structure that buries the actual experiment.
- **Verdict template.** `Context-rot signature at <location>: plan is over-architected before the hypothesis is tested. Collapse the first <N> verticals into a single end-to-end smoke slice that exercises the falsifier.`

---

## How the reviewer uses this list

1. Read all 16+ principles before scoring.
2. For each, walk the plan and TODO; flag every plausible violation with `location` (file + line or section).
3. Severity: any violation in Group 1.1, 1.4, 1.6, 2.1, 2.4, 2.6, 3.1, or 4.1 → **REJECT** or **NEEDS_REVISION**. Less critical drift → **NEEDS_REVISION**. Clean pass on all four groups → **PASS**.
4. Per finding: name the principle, quote the offending text, write the verdict template line, suggest the smallest concrete fix.
5. Final summary in 1–2 sentences. No prose padding.

Reviewers that say "looks good" without evidence violate principle 1.4 themselves. Be specific or stay silent.
