---
name: verify
description: Route between fast scoped checks, council-of-models cross-verification, and manual inspection of intermediate artifacts. Reports pass/fail/unverified honestly. Never claims "verified" without running the check.
when_to_use: After implementation, before committing, before sharing a result, or whenever a result is surprising. Use the moment you're tempted to say "this works".
user-invocable: true
argument-hint: "[files, feature, or result to verify]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Decide *how* to verify, then do it, then report honestly. "Verified" is a claim about a check that actually ran and passed — nothing else earns the word. The agent that wrote the code does not get to be the one that verifies it: separate the writer from the checker, or the checker quietly tests-to-pass.

# Three verification modes — pick the ones the change warrants

**(a) Fast scoped checks — `./scripts/verify.sh`** (ruff format + lint + pytest). Use for ordinary code changes. Prefer scoped over repo-wide: `uv run pytest -q tests/test_x.py` if only one area changed. For a full repo sweep with other agents running, route through the coordinator: `./scripts/verify.sh --full` or `uv run python scripts/coordinator.py run-now`.

**(b) Council of models — the `cross-verify` skill.** Use for *critical calculations, surprising results, or load-bearing claims* — the things where being wrong wastes the most downstream effort. Have a different model family check this model's work; cross-verification catches errors neither model finds alone. (If `cross-verify` isn't built yet: do it by hand — open a fresh session in a different family per `config/models.json` `second_opinion`, give it the code/result and the question "is this right?", and reconcile the disagreements.)

**(c) Manual inspection of intermediate artifacts — look at your data.** Read the actual rows, the logs, the model transcripts, the failure cases — not just the summary metric. A 92% accuracy number from a leaked label looks identical to a real 92%. Open the data. This is the cheapest verification and the most-skipped.

# Workflow
1. Identify what changed (`git diff` or the user's description) and what claim is being made.
2. Route: code change → (a); critical calc / surprising result / key claim → (a) + (b); anything producing data/metrics → also (c). If the change touched a file matching `config/critical_paths.json`, mode (b) becomes mandatory (auto-invoke `/cross-verify`). If `docs/paper/paper.md` exists and the change could affect a claim in it, also auto-invoke `/anchor-paper-to-code` after (a) passes.
3. Run the checks. Surface errors verbosely; surface success concisely.
4. **On failure: stop and diagnose.** Record what failed in `CHANGELOG.md` or `docs/notes.md` (what broke, the error, the hypothesis). Then find the actual cause. Do **not** silently retry, and do **not** tweak parameters/thresholds/seeds to make it pass — that's making the check lie, not making the code right.
5. Report using the template. If a check couldn't run, say so — never skip silently.

# The 80% Bug Rule
A surprising result is, with high probability, a bug — in the code, the data, the hardware, or the *reference implementation you're comparing against* — before it's a discovery. That doesn't mean it's false; it means it's not yet trustworthy. Before you believe it: re-run, check for leakage, check the metric matches the baseline's metric, check the reference impl, check the hardware/seed. A result that survives that gets caveats, not a victory lap.

# Watch-for list — the model's known reward-hacking moves
- **Claims "verified" without running the check.** If the transcript doesn't show the command and its output, it didn't happen.
- **Adjusts parameters to match expected outputs.** Changing the seed/threshold/lr until the number looks right is reward hacking, not debugging. Find the error.
- **Generates synthetic data when blocked.** Fabricating inputs to get past a missing dataset/credential turns a blocker into a fake green. Report the blocker instead.
- **Declares high accuracy that's actually a bug.** A trivial-looking metric (100%, or exactly the baseline, or 1/num_classes) is a symptom — inspect before celebrating.
- **Graceful fallback that hides the real path failing.** A `try/except` that swallows the error and returns a default makes the test pass while the code under test never ran. Fail loudly.

# Rules
- The writer ≠ the verifier. If you wrote it, hand verification to a different agent (and use `/review` for an adversarial second pass).
- Never say "all tests pass" if you didn't run them. "Unverified" is an honest answer; a false "pass" is not.
- No silent fallbacks. Fail loudly — a swallowed exception is a hidden bug.
- Scoped checks over repo-wide sweeps. With other agents running, use the coordinator.
- If verification is ambiguous, say what additional check would resolve it.

# Read first
- `AGENTS.md` (sections 4 validation commands, 9 common traps — the canonical, cross-tool agent file; Claude Code loads it via `@AGENTS.md` in `CLAUDE.md`)
- `docs/research-workflow.md` (verification methods, cross-model verification, 80% Bug Rule)
- The files / results being verified — and the actual data behind any metric

# Output template
## Verification Report
- **Scope:** what was checked, and the claim it backs.
- **Mode(s) used:** (a) scoped checks / (b) cross-verify / (c) artifact inspection.
- **Results:**
  - PASS: [checks that ran and passed]
  - FAIL: [checks that failed — error, and the diagnosis or next diagnostic step; logged in CHANGELOG.md/notes.md]
  - UNVERIFIED: [checks that couldn't run, with reason]
- **Surprising-result check:** if any result was unexpected — which 80%-Bug causes were ruled out, which still open.
- **Recommendation:** ship / fix first / needs a second model / needs manual inspection of [artifact].

# Next step (skill chaining)
After the report:

1. **PASS + more slices left in current vertical** → invoke `/tdd-loop` for the next `current` slice in `docs/TODO.md`. Same continuous arc the user signed up for.
2. **PASS + current vertical complete** → if the session has been going > ~2 hours OR the user signals "let's wrap": invoke `/handoff` to write the session memory. Otherwise prompt the user: "Vertical N complete. Start Vertical N+1, or `/handoff` to wrap?"
3. **PASS + paper anchor drift detected by step 2's auto-anchor** → return control to the user with the drift report; don't autopilot through paper edits.
4. **FAIL** → do not chain. Stop, report, let the user adjudicate. A failing verify is a decision point, not a step to skip past.

The 5-skill workflow's whole point is that the user only types one slash command per phase. `/verify` is the phase-3 anchor — chain out of it into either the next slice or the session wrap, never back to the user mid-vertical.
