# Vertical-slice TDD planning — pattern, worked example, anti-patterns

## The pattern

Horizontal-phase planning is the default failure mode for research projects: "Week 1 data loader, week 2 model, week 3 training, week 4 eval." It looks orderly. It is a trap. You do not know whether the whole thing works until week 4. When week 4 reveals that the eval needs a per-example metadata field the data loader from week 1 silently dropped, you have just sunk three weeks. The seams between phases are where every research project bleeds out, and you only meet the seams at the end.

Vertical slicing inverts this. **The first thing that works is the whole pipeline.** Vertical 0 — the smoke test — is an ugly, hardcoded, end-to-end path from input to output. Data loader, model, training loop, eval — all of it, at the lowest possible complexity. A 100-example toy dataset. A linear baseline. A single-number metric. The pipeline runs. The bugs that would have surfaced in week 4 surface on day 1 instead, while the code is still small enough to debug.

Each subsequent vertical adds **one** conceptual piece. The pipeline stays end-to-end at every step. If Vertical 2 breaks, you know exactly which one piece broke it, because that's the only thing you changed. Vertical 2 starts from a green Vertical 1, not from scratch.

The right number of verticals is 3–7. Fewer means each vertical bundles too much risk. More means you're splitting hairs and dodging decisions.

## Worked example: SAE probe transfer study

A common AI-safety project: "Do linear probes trained on Sparse Autoencoder features transfer better across model scales than probes trained on the raw residual stream?"

A horizontal phase plan looks like: phase 1 data, phase 2 SAE training, phase 3 probe training, phase 4 evaluation, phase 5 transfer experiments, phase 6 sweep. In week 5 you discover the eval suite needs per-token logging that the data pipeline doesn't expose. You start over.

A vertical-slice plan looks like this:

### Vertical 0 — the smoke test
**Description.** Load Pythia-160M (smallest model that's a real LM, not a toy). Pull residual stream activations for 100 prompts from a toy dataset. Train a logistic regression probe on those activations to predict a trivial property (sentiment of the prompt). Evaluate on 20 held-out prompts. Print one number: accuracy. Hardcoded paths. No config file. No abstractions.

**Acceptance criterion.** `python experiments/v0_smoke.py` runs to completion in under 60 seconds and prints a number between 0.0 and 1.0.

**Demonstrating test.** `tests/test_v0_smoke.py::test_smoke_pipeline_produces_accuracy_in_range`.

**TDD tasks (Vertical 0's TODO.md).**
1. `write failing test: test_smoke_pipeline_produces_accuracy_in_range — asserts the script prints a float in [0, 1] when run with --seed 0 on the 100-example toy dataset.` (test-writer agent)
2. `make test pass: write experiments/v0_smoke.py end-to-end. Hardcoded paths fine. One file. No abstractions.` (implementer agent, different family)
3. `reviewer revert-check: confirm test fails without v0_smoke.py, passes with it. Read test for tautologies.` (reviewer agent, third family)
4. **Commit.** Message: `v0: smoke pipeline — 160M residual probe on toy data prints accuracy`.

### Vertical 1 — swap residual stream → SAE features
**Description.** Identical pipeline, but the probe is trained on activations from a pretrained SAE (one layer, one width) instead of the raw residual stream. Use a publicly released SAE from EleutherAI or Anthropic's SAE release for Pythia-160M; do not train your own yet.

**Acceptance criterion.** `experiments/v1_sae.py` runs to completion and prints accuracy. The accuracy may be worse than V0 — that's fine, this vertical is about wiring the SAE in, not improving the number.

**Demonstrating test.** `tests/test_v1_sae.py::test_sae_features_have_expected_shape_and_pipeline_produces_accuracy`.

**TDD tasks.**
1. `write failing test: assert the SAE forward pass produces features of expected dimensionality, and the downstream probe pipeline prints accuracy in [0, 1].`
2. `make test pass: copy v0_smoke.py to v1_sae.py and swap the activation source. Do not refactor v0.`
3. `reviewer revert-check.`
4. **Commit.** Message: `v1: pipeline accepts SAE-feature input from pretrained SAE (one layer)`.

### Vertical 2 — transfer the probe to a larger model
**Description.** Train the probe on Pythia-160M activations (residual or SAE — pick one, document which), then evaluate the trained probe on Pythia-1.4B activations on the same held-out prompts. The point: does the probe generalize across scale?

**Acceptance criterion.** `experiments/v2_transfer.py` prints two numbers: in-distribution accuracy (160M → 160M) and transfer accuracy (160M → 1.4B). Both in [0, 1].

**Demonstrating test.** `tests/test_v2_transfer.py::test_transfer_eval_produces_two_accuracies`.

**TDD tasks.**
1. `write failing test: assert the script prints two floats in [0, 1] and that they correspond to in-dist and transfer evals.`
2. `make test pass: extend v1 to load a second model, push the same prompts through, apply the trained probe.`
3. `reviewer revert-check.`
4. **Commit.** Message: `v2: probe transfer eval (160M → 1.4B) on same held-out set`.

### Vertical 3 — sweep across layers and SAE widths
**Description.** Run V2's pipeline across all SAE layers and across two SAE widths. Output a results table.

**Acceptance criterion.** `experiments/v3_sweep.py` writes `results/sweep.csv` with columns `(layer, width, in_dist_acc, transfer_acc)`. Rows ≥ 6 (3 layers × 2 widths).

**Demonstrating test.** `tests/test_v3_sweep.py::test_sweep_csv_has_expected_columns_and_rows`.

### Vertical 4 — real eval suite (not toy accuracy)
**Description.** Replace the toy sentiment task with a real interp-eval task (e.g. `inspect_ai` SAE-feature classification benchmark or RAVEL).

**Acceptance criterion.** Pipeline runs against the real benchmark and produces a results CSV matching the benchmark's expected schema.

---

This is 5 verticals. By the end of Vertical 0 the researcher knows whether their machine can run Pythia, whether the toy data loads, whether the probe trains, whether the eval logic is sane. By the end of Vertical 1 they know whether the SAE library they chose works at all. By the end of Vertical 2 they know whether the core scientific claim is even measurable. The risky pieces resolve in the first three days, not the last week.

## TDD shape per task

Every implementation task in `docs/TODO.md` is preceded by a test-writing task. The two tasks are owned by **different agents from different model families** (see `config/models.json:anti_cheat_routing` and `/tdd-loop`).

**Test-writing task.** Output: a runnable test file. The assertion must encode the slice's success condition concretely.
- Good: `assert 0.0 <= accuracy <= 1.0 and accuracy > 0.5`
- Good: `assert df.columns.tolist() == ['layer', 'width', 'in_dist_acc', 'transfer_acc']`
- Bad: `assert result is not None`
- Bad: `assert isinstance(model, torch.nn.Module)`
- Bad: `assert no_exception_raised`

Run the test now. It must fail (red). If it passes against an empty/stub implementation, the test is not testing the slice — fix the test.

**Implementation task.** Different agent. Reads the failing test, reads the vertical's description, writes the minimum code to make the test green. Run the full test suite — previous verticals' tests stay green.

**Refactor task (optional).** Same family as implementer is fine. Test stays green throughout. If a refactor would change the test's behavior, that's a new vertical.

**Reviewer revert-check.** Different family from both. Locally reverts the implementation, confirms the test fails, re-applies, confirms it passes. A test that passes with the implementation reverted is a fake test — kick back to the test-writer.

## Anti-patterns

**Horizontal phases.** "Week 1: data loader. Week 2: model. Week 3: training. Week 4: eval." You discover in week 4 that the eval needs a field the data loader silently dropped. You restart. This is the failure mode the entire pattern exists to prevent. If your roadmap looks like this, you wrote a project schedule, not a vertical-slice plan. Reject and rewrite.

**"Get it perfect" Vertical 0.** Vertical 0 should be embarrassingly minimal. One file. Hardcoded paths. No config. No abstractions. Its job is to PROVE the pipeline runs end-to-end. If you find yourself writing a `Trainer` class in Vertical 0, you've drifted. The class belongs to Vertical 3 or 4 once the pipeline is known to work.

**Skipping the smoke vertical.** "I already know it'll run; let me start with the real method." Six bugs in non-method code (a wrong tokenizer, a misaligned padding mask, a mismatched dtype, a CUDA OOM on batch size 1) consume two weeks. The smoke vertical exists to surface these in an afternoon, before they're tangled up with the method's own bugs.

**Too many verticals.** 10+ verticals means slices are too thin and you're using the roadmap as a stalling tactic — naming chores that should have been one task. Each vertical should carry real risk and resolve real uncertainty. 3–7 is the sweet spot.

**Filling all verticals' TODOs upfront.** `docs/TODO.md` contains only the current vertical's tasks. Future verticals appear in `docs/roadmap.md` as descriptions and acceptance criteria, not as task lists. Premature decomposition locks in plans that the current vertical will invalidate.

**Test-after-code.** The implementer writes the code, then "adds tests" that pass against whatever the code does. The test ends up shaped like the code, not like the slice's success criterion. This is reward hacking. `/tdd-loop` enforces test-first per slice with anti-cheat routing — use it.

**Silent fallbacks in Vertical 0.** The smoke pipeline must crash loudly on any real bug. `try/except: pass`, default-to-synthetic-data, "if model load fails, use a random model" — all banned. The smoke pipeline's value is that it fails where the production pipeline would fail, in an afternoon instead of in week 4.

## Failure mode: flat horizontal plan

If `/to-roadmap` produces a flat phase list ("Phase 1: data; Phase 2: model; Phase 3: eval"), the user should reject and re-prompt: *"vertical slices please — Vertical 0 must be the end-to-end smoke pipeline."* This is a recurring LLM default and worth catching at the point of generation rather than at week 4.
