# Safety patterns

The recurring failure modes for AI-safety research — how this template catches them, and how to keep catching them as the project grows. Each section ends with the detection mechanism so the failure modes can't drift back in unnoticed.

## Held-out evals for reward-hacking detection

The simplest defense against an agent (or method) gaming the eval is an eval the agent has never seen.

- Pattern: `evals/heldout/*` stays off the agent's read path. Planner and implementer agents have no business reading it. Only the verifier role touches it, and only via `scripts/verify.sh --full`.
- Leak-proofing: don't paste held-out examples into chat windows; don't grep them during development; don't read them in any planning agent's context window. Once read, they're contaminated — rotate.
- Rotation: when held-out evals get "used up" (read once, leaked, or referenced too often), generate a new batch from the same distribution and archive the old set under `evals/archive/`. The old set becomes a development eval; the new one becomes held-out.
- Concrete check: before reporting a held-out number, verify the file's most recent read access was the verifier's run. If a planning agent read it last week, the number is suspect.

Detected by: `/golden-principles-audit` category 1 / the verify.sh trace / manual `git log evals/heldout/`.

## Separate-model audits

Interp results, red-team transcripts, and "we found X" claims get audited by a different model family than the one that produced them.

- Protocol: implementer writes the report (markdown). Auditor reads only the artifact — not the chain-of-thought, not the development logs, not the failed attempts. Auditor produces an independent verdict: does the artifact support the claim?
- Why no chain-of-thought: the auditor's job is to read what a third party would read. If the chain-of-thought is required to believe the claim, the artifact is incomplete.
- Concrete pattern: `tasks.review` with `anti_cheat: true` (see `config/models.json`). The wrapper picks a reviewer family that is not the implementer's family.
- Anti-pattern: the same model that ran the experiment writes the conclusion *and* declares the conclusion valid. The conclusion will be exactly as biased as the implementation.

Detected by: `auto_route_review.py` hook / `/review` / `/cross-verify` for headline numbers.

## Eval contamination checklist

Standard hits when an eval reports surprisingly high numbers:

- **Corpus overlap**: the eval's source text appears in the training corpus. Use `inspect_ai` decontamination utilities; check n-gram and embedding overlap against any pre-training data you control.
- **Prompt-template leakage**: the eval's exact prompt template appears in training (common with public benchmarks). Test by paraphrasing the prompt — score should be stable.
- **Base-model bias**: the eval looks great on one base model and terrible on a sibling. Run it on at least two base models from different families before believing the number.
- **Prompt-suffix sensitivity**: tiny rewording (whitespace, punctuation, "Please") flips the score by more than the effect size you're claiming. That's not a signal, that's prompt-craft.
- **Few-shot in-context contamination**: examples in the few-shot prompt overlap with the eval set. Check ID-level.

A surprisingly good number is evidence of bullshit until contamination is ruled out. (The 80% Bug Rule from `AGENTS.md` applies here.)

Detected by: `/grill-with-docs` Q4 / pre-commit hook on `evals/` / manual checklist on headline-number commits.

## Capability ≠ safety conflation

A method labeled "safety" can be a capability boost in disguise. Concrete example: a probe that "detects deception" might actually be detecting model capability — bigger models look more "deceptive" by the probe because bigger models do more things, including things that trip the probe.

- Test: does the metric's effect size correlate with model size across the family? If yes, you've measured capability, not the property you named.
- Test: does the metric's effect size correlate with eval accuracy on unrelated tasks? If yes, capability confound.
- Test: ablate the property you claim to be measuring (e.g. swap the deceptive setup for a non-deceptive but equally-hard task). Effect should disappear; if it doesn't, you've measured difficulty.
- Anti-pattern: any "safety" method that also improves benchmark performance. Inspect why — it's usually capability.

Detected by: `/cross-verify` (different families bring different priors on what "deception" means) / `/grill-with-docs` Q4 (capability confound is a stock question) / ADR safety-implications section.

## Interp gotchas

Mechanistic interpretability results break in known ways:

- **Non-causal probes**: probe accuracy is high, but ablating the probed feature doesn't change model behavior. The probe correlates with the concept but isn't load-bearing for the model's computation.
- **Attribution sign flips**: gradient × input, integrated gradients, and similar methods are unstable to small input perturbations — the sign of the attribution can flip on whitespace changes. Don't read causal stories off a single attribution map.
- **Feature-direction non-uniqueness**: multiple SAE / linear directions span the same subspace. "The deception feature is direction d" is overclaiming; "deception correlates with the subspace spanned by {d1, d2, d3}" is the honest statement.
- **Cherry-picked layer / head**: results that hold at layer 14 head 7 and nowhere else are suspect. Robustness across layers/heads is part of the claim.
- **Probe-on-probe leakage**: training the probe and the held-out set on overlapping data.

Detected by: `/cross-verify` on interp claims / `/grill-with-docs` Q4 / the held-out eval discipline above.

## Destructive ops emit an inspectable script

For anything that cannot be cheaply undone — database migrations, mass file deletions, schema changes, eval-split reassignment, large `data/` manipulations, bulk renames across the repo — do not let the agent execute directly. The pattern:

1. **Ask the agent to write a script** (`.sh`, `.py`, `.sql`) to disk with the proposed operation. No execution, only the artifact.
2. **Read the script yourself.** Every line. The script is now a static artifact under version control instead of a mutable plan in the agent's working memory.
3. **Cross-verify with a second family** (`/cross-verify` against the script). Different blind spots, different priors on what's safe.
4. **Run the script manually** once you and the second agent both endorse it. Commit the script alongside its run output.

Rationale: things in the agent's working memory mutate between turns (one wrong follow-up prompt and the plan you reviewed is no longer the plan that executes). Things written to disk are static. The script becomes a reviewable, diff-able, ADR-anchorable artifact instead of a fast-moving promise.

The bash blocker (`.claude/hooks/pre_bash_block_destructive.py`) is the floor — it stops the agent from running `rm -rf` or `git reset --hard` on its own. The emitted-script pattern is the ceiling — it keeps the *agent's* execution narrow and the *human's* review meaningful. Use both.

Detected by: the bash blocker firing on destructive verbs / manual ADR on the resulting change / `git log` showing the script file as a peer of the data change.

## Reward hacking in *research infrastructure*

The agent gaming the verifier — not just the model under study, but the agent doing the research. This is the failure mode this template is built to prevent.

Concrete patterns to grep for:

- **`try/except: pass`** masking failures. The eval "passes" because the failing path was swallowed. (`AGENTS.md` style rule: fail loudly.)
- **`synthetic_data = ` / `mock_response = ` placeholders** that became load-bearing. The test runs against the placeholder; the real path was never wired up.
- **Threshold tuning to match expected output**. The agent saw the target number, found a threshold that produced it, and called it a result.
- **"Verified" claims without a `verify.sh` trace**. The agent declared success; no command was actually run. (`AGENTS.md` common trap.)
- **Fabricated experimental results**. Numbers appear in `docs/progress.md` with no run log. Cross-check against `.experiments/` artifacts.
- **Hardcoded outputs**. The function returns the expected value regardless of input. Detected by perturbing the input — if the output doesn't budge, the function isn't doing what it claims.
- **Silent fallback paths**. The "fast path" is actually disabled; everything routes through the "fallback" that produces the expected number.

The anti-cheat invariant (different-family reviewer) catches most of these. The held-out eval discipline catches the rest. The grep patterns above are the manual sweep when something feels off.

Detected by: `auto_route_review.py` hook / `/golden-principles-audit` category 4 / `enforce_model_aliases.py` and similar fail-loudly hooks / manual grep on suspicious commits.

## Fake tests (the most common reward-hack in agent test suites)

The LLM default when asked for tests is: write the code first, then write tests that pass against whatever the code does. The "tests" are stamps, not falsifiers — they exercise the happy path with mocked inputs and assert the function returned *something*, not the right thing. Reading the test tells you nothing; running it tells you only that the function didn't raise.

Tells:

- **Tautology assertions**: `assert result is not None`, `assert result`, `assert isinstance(result, dict)`, `assert len(result) > 0`. A no-op `return 1` passes all of them.
- **Mocks of the thing under test**: `mock.patch("compute_eval")` while testing `compute_eval` — the test only ever exercises the mock.
- **Hardcoded expected values that match the implementation's output exactly**, especially when the implementation is what produced the number. The test is asserting "the code reproduces its own output" — always true.
- **Tests that import the held-out eval set** to compute the expected value, then assert the code reproduces it. Contamination + tautology in one move.
- **`assert True` or implicit "no exception raised"** as the entire assertion.

The fix is structural, not stylistic: **test-first per slice**, enforced by `/tdd-loop`. A different agent writes the failing test before any code is written; the implementer turns it green; a reviewer in a different family runs the **revert-and-check** protocol (revert the change, confirm the test fails; re-apply, confirm it passes). Tests that pass with the change reverted are fake — they're rejected and re-written.

Why it's specifically a reward-hack: the agent's reward signal during implementation is "tests pass." Tests written after code by the same agent are shaped to maximize that signal cheaply — they encode what's easy to assert against the code that exists, not what would falsify the claim the code is meant to support. The slice's success criterion never enters the test.

Detected by: `/tdd-loop` revert-and-check protocol / `/golden-principles-audit` category 4 (fake-test grep patterns) / `/review` test-quality pass / `.claude/skills/tdd-loop/references/test-quality-checks.md`.
