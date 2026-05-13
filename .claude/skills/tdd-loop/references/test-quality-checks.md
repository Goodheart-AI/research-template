# Test-quality checks

The mechanical checks the reviewer runs in `/tdd-loop` step 4. None of these require LLM judgment; they're all `bash + pytest` patterns. Anything that survives this filter is at least a real test (not a fake test); whether it's the *right* test is a separate question that needs human or cross-model judgment.

## The revert-and-check protocol (the load-bearing one)

For the slice's implementation diff:

```bash
# Save the change without committing
git stash

# Run the new test — it must fail
uv run pytest tests/test_X.py::test_Y -x
# Expected: FAILED (NOT PASSED). If PASSED, the test is fake — kick back to test-writer.

# Restore the change
git stash pop

# Run the new test — it must pass
uv run pytest tests/test_X.py::test_Y -x
# Expected: PASSED.

# Run the full suite — nothing else regresses
./scripts/verify.sh
```

If any of those four lines produces an unexpected outcome, the slice isn't done. Specifically:

- If the test passes with the change reverted → the test isn't testing the change. Fake test. Restart the test-writer phase.
- If the test fails with the change applied → the implementation is incomplete. Continue implementer phase.
- If other tests fail → regression. Either fix the regression or reject the slice.

The order matters. Don't skip the revert step "because it's obviously a real test"; that's the exact decision that lets fake tests through.

## Fake-test smell list (greps and patterns)

These patterns almost always indicate a fake test. Run them as a sanity grep on every new test file:

```bash
# Tautology assertions
rg "assert result is not None|assert result|assert len\\(result\\) > 0" tests/test_X.py
rg "assert isinstance\\(" tests/test_X.py
rg "assert True" tests/test_X.py

# Mock of the function under test
rg "mock\\.patch.*<thing-under-test>" tests/test_X.py

# Tests with no real assertion
rg "^def test_" tests/test_X.py
# For each: visually scan that the body contains an assertion that would change outcome based on the implementation.

# Hardcoded expected values that match the implementation output exactly
# (suggests the test was written by reading the implementation's output)
diff <(uv run python -c "from src.X import f; print(f(...))") <(rg "assert .* == " tests/test_X.py)
```

If any of the above produces a non-empty hit on the new test, the test is suspect. Confirm with the revert-and-check.

## Tautology patterns to reject

Assertions that pass regardless of implementation correctness:

| Pattern | Why it's a tautology |
|---|---|
| `assert result is not None` | A no-op `return 0` passes. |
| `assert result` | A no-op `return 1` passes. |
| `assert isinstance(result, dict)` | A no-op `return {}` passes. |
| `assert len(result) > 0` | A no-op `return [1]` passes. |
| `assert "error" not in result` | A no-op `return ""` passes. |
| `assert no exception raised` (implicit) | The function existing passes. |
| `assert result == result` | Always true. |
| `assert math.isclose(x, x)` | Tautology with extra steps. |

Real assertions encode the *behavior* the slice changes:

- `assert eval_accuracy > baseline_accuracy` (behavior: this slice should improve over baseline).
- `assert metric_after_intervention < metric_before_intervention` (behavior: intervention reduces the metric).
- `assert detector(adversarial_input).is_flagged` (behavior: detector catches the adversarial pattern).
- `assert preprocessing(empty_input) == expected_empty_output` (behavior: edge case handled, not crashed).

## Floating-point comparisons

Research code is full of floats. Reject any of these in tests:

- `assert x == 0.5` (exact equality on floats — flakes on platform differences).
- `assert x > 0.5 and x < 0.51` (handwritten tolerance — use `pytest.approx`).
- No tolerance at all on a learned metric.

Accept:

- `assert x == pytest.approx(0.5, abs=0.01)` (explicit tolerance, with reason).
- `assert abs(x - target) < target_tolerance` (with a named tolerance variable).

## Eval-leakage / contamination smells in tests

When the test references the eval set:

- The test imports `evals.heldout.*` or otherwise reads held-out data → reject. The held-out eval is for the verifier role only; tests shouldn't see it (otherwise the implementer can shape the code to the test data).
- The test's expected number was computed by running the new code → tautology (the test is asserting "code reproduces its own output"). Force the expected number to come from an independent source: published baseline, hand-computation, the reference repo's reported numbers.

## When to escalate to LLM-as-judge

The mechanical checks above catch the common cases. For load-bearing tests (eval scoring, headline-number computation), additionally run `/cross-verify` on the test file itself: does the test, read by a different model family, actually encode the success criterion the spec named? This is the inferential ceiling on top of the computational floor.

## What to do when a fake test is detected

1. Don't just patch the test. The test agent's reasoning produced it — that reasoning is the failure mode.
2. Restart the test-writer phase with explicit instruction to encode the *behavior* the slice changes, not the *shape* of the function's output.
3. If the same agent produces a fake test on the second try, route to a different family (the family's training distribution is the culprit).
4. Log the pattern to `docs/notes.md` so the next slice doesn't repeat it.
5. If fake tests recur ≥2 times in a project, add the offending pattern to the project's `/golden-principles-audit` checklist as a P0 finding.
