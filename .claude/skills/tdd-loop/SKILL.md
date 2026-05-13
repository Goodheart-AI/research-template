---
name: tdd-loop
description: Test-first discipline for one vertical slice. A different agent writes the failing test that defines "done", a different agent implements the code that turns it green, a third reviewer confirms the test would fail without the change. Prevents the LLM default of "write code, then write fake tests that pass against it".
when_to_use: For every slice in the vertical-slice implementation plan from /spec-builder. Especially when the slice touches eval logic, scoring, or anything load-bearing for the headline number.
user-invocable: true
argument-hint: "[slice name or the failing test you need]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
The default LLM behavior when asked to "add tests" is to write the code first, then write tests that pass against whatever the code does. Those tests aren't tests — they're stamps. They exercise the happy path with mocked inputs and assert the function returns *something*, not the right thing. Reading the test tells you nothing about whether the code is correct; running it tells you only that the function didn't raise.

The fix is structural: the **test agent runs first** and produces a failing test that encodes the slice's success criterion. The **implementer** turns it green. A **reviewer** (different family from both) confirms the test would have failed without the change. This is test-driven development applied to research: every slice gets a real falsifier before any code is written. In research terms, the test IS the falsifier for the slice — if you can't write the failing test, you don't know what you're trying to show.

This skill orchestrates that loop for one vertical slice from the spec.

# Workflow
1. **Read the slice from the spec.** From `/spec-builder`'s output, pull the slice's name, what it changes, and the named failing test (e.g. `tests/test_eval.py::test_holdout_accuracy_above_baseline`).
2. **Test-writer phase (red).**
   - Routing: `config/models.json` task `test_writer` (anti_cheat: true — different family from the implementer).
   - Output: the failing test as a real file (`tests/test_X.py`), not a description. The test must assert the slice's success condition concretely (a number, a comparison, an invariant) — not "function returns a value" or "no exception raised".
   - Run the test now. It must fail. If it passes, the test isn't testing what the slice changes — fix the test before continuing.
3. **Implementer phase (green).**
   - Routing: `config/models.json` task `implement` (different family from the test writer).
   - The implementer reads the failing test, reads the slice description, and writes the minimum code to make the test pass without breaking previously-green tests.
   - Run the full test suite. The new test goes green; nothing else regresses.
4. **Reviewer phase (test-quality check).**
   - Routing: `config/models.json` task `review` (anti_cheat: true — different family from both above).
   - Reviewer revertss the implementation change locally (no commit), confirms the test fails, then re-applies the change and confirms it passes. If the test passes even with the change reverted, the test is a fake — kick back to step 2.
   - Reviewer also reads the test for shape: does it assert the success condition or a tautology? Common tautologies: `assert result is not None`, `assert len(result) > 0`, `assert isinstance(result, dict)`.
5. **Refactor phase (optional).**
   - Same implementer family is allowed here; the test stays green throughout.
   - If the refactor would change the test's expected behavior, that's a new slice — back to step 1 with a new failing test.
6. **Commit as one TODO.** The test, the implementation, and the refactor land as one commit per slice. The next slice starts at step 1 again, fresh agent.

# Rules
- **Test before code.** Always. If the implementer ran first "to see what's possible", restart the slice — the test will be shaped to fit what was built, not what was needed.
- **Anti-cheat is mandatory.** Test-writer, implementer, and reviewer are three different agents on three different family routings (or at minimum, fresh sessions on the same family if that's all the keys you have). The test-quality check in step 4 is the load-bearing one — without it, the test agent and implementer agent can collude through shared training-distribution bias.
- **Tests assert behavior, not shape.** "result is not None" is a shape check; "result.accuracy > 0.6" is a behavior check. Behavior checks fail when the code is wrong; shape checks fail only when the code crashes.
- **A test that passes without the change is a fake test.** This is the one rule that, if you hold to it, eliminates almost all reward hacking in research test suites. The reviewer's revert-and-check step exists to enforce it.
- **One slice = one failing test = one green commit.** Don't bundle.
- If the slice can't be expressed as a failing test (e.g. the change is "exploratory de-risking, no clear pass/fail"), this is the wrong skill — that's `/derisk`, not `/tdd-loop`.

# Read first
- `docs/agent-roles.md` (anti-cheat invariant)
- `config/models.json` (the task → provider routing the wrapper resolves)
- `docs/safety-patterns.md` (the "fake tests as reward hacking" pattern)
- `references/test-quality-checks.md` (the revert-and-check protocol, fake-test smell list, tautology patterns)

# Anti-patterns
- Writing the test after the code "because the test agent needs to see the function signature first". Wrong — the signature falls out of the test. If you can't write the test without the signature, you don't know what you want.
- A test that mocks the thing under test (e.g. mocking `compute_eval()` while testing `compute_eval`).
- A test whose assertion is `assert True`, `assert result`, `assert isinstance(...)`, or any check that would pass on a no-op implementation.
- Skipping the reviewer's revert-and-check because "it's obviously testing the right thing". The whole point of the check is that "obviously" is where reward hacking lives.
- Letting the implementer also write the test. That's the failure mode this skill exists to prevent.
- Using `/tdd-loop` during `/derisk`. De-risk is vibe-coding for information gain; tests come in `/spec-builder` onward.
