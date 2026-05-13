# Principles for `code_judge` (research-mode anti-patterns)

The judge model receives this file as the principles section of its prompt
when `principle_judge.py` evaluates a `Write` or `Edit` tool call. Each
principle has a short ID (P1, P2, ...) and a description with one bad
example and one good example. Add new principles here as you discover new
failure modes — this is the ratchet for research-mode hygiene.

The judge must return JSON of shape:
```json
{"verdict": "PASS" | "BLOCK", "violations": [{"principle": "P1", "evidence": "<exact snippet>", "fix": "<one-line fix>"}]}
```

If any principle is violated, the verdict is BLOCK. Otherwise PASS.
List ALL violations found, not just the first one.

---

## P1 — No silent fallbacks

`try/except: pass`, `try/except: return None`, `if not X: return default`
shapes that hide real failures.

Bad:
```python
try:
    result = expensive_op()
except Exception:
    result = 0
```

Good:
```python
result = expensive_op()  # let it raise
```

## P2 — Fail loudly

Errors should propagate. Logging an error and continuing is the same as a
silent fallback — the test passes while the real path never ran.

Bad:
```python
try:
    do_thing()
except Exception as e:
    logger.warning(f"swallowed: {e}")
    return None
```

Good:
```python
do_thing()  # nothing to add — let it crash with a stack trace
```

## P3 — No retry without diagnosing

Silent retry loops mask infrastructure flakes that should be fixed upstream.

Bad:
```python
for _ in range(3):
    try:
        return api_call()
    except Exception:
        continue
```

Good:
```python
return api_call()  # if it fails, surface the error and fix the cause
```

## P4 — No "verified" without verifying

Don't write `assert result_is_good` if `result_is_good` is trivially true.
Don't `print("verified")` after a check that didn't actually run anything.

Bad:
```python
result = run_experiment()
assert result is not None  # tautology — result_is_good is trivially true
print("verified")
```

Good:
```python
result = run_experiment()
assert result.accuracy >= expected_accuracy, f"got {result.accuracy}, want >= {expected_accuracy}"
```

## P5 — No hardcoded model IDs

Use `config/models.json` aliases. Literal strings like `"gpt-4o"`,
`"gemini-2.0-flash"`, `"claude-sonnet-4"` outside `scripts/model_client.py`
are violations.

Bad:
```python
client = anthropic.Anthropic()
client.messages.create(model="claude-opus-4-7", ...)
```

Good:
```python
from scripts.model_client import chat
chat(task="review", prompt=...)
```

## P6 — No synthetic-data-when-blocked

When real data is unavailable, halt and ask. Do not generate fake data to
"make the test pass."

Bad:
```python
if not real_dataset_available():
    data = [random.random() for _ in range(1000)]  # synthesize to keep going
```

Good:
```python
if not real_dataset_available():
    raise RuntimeError("real dataset missing — fix DATA_PATH; do not synthesize")
```

## P7 — No params adjusted to match expected outputs

Tuning a learning rate to get a specific accuracy number is research fraud.
The metric tells you what's true; you don't pick the metric to match a story.

Bad:
```python
# tweak lr until val_acc >= 0.85 (cherry-picked target)
for lr in [1e-3, 5e-4, 1e-4, 5e-5]:
    if train(lr).val_acc >= 0.85:
        break
```

Good:
```python
# run the full lr sweep; report all results in the paper
results = [train(lr) for lr in lr_sweep]
report(results)  # no early-exit on a chosen target
```

## P8 — No bare `except Exception`

Catch the specific exception you know how to handle. Bare `except` swallows
surprises and turns real bugs into silent passes.

Bad:
```python
try:
    parse_config(path)
except Exception:
    return default_config()
```

Good:
```python
try:
    parse_config(path)
except json.JSONDecodeError as e:
    raise ConfigError(f"malformed config at {path}: {e}") from e
```

---

## Adding a principle

When a new failure mode shows up in two or more sessions, add a P-numbered
section here. Keep each principle to one paragraph + bad/good. The judge's
prompt size grows with this file; trim aggressively when a principle
becomes redundant.

A principle is *load-bearing* when:
1. It catches a class of bugs the surrounding code review wouldn't catch.
2. It's specific enough to evaluate from a code snippet alone.
3. The fix is short enough to fit in one line.

Otherwise it belongs in `AGENTS.md` or `docs/safety-patterns.md`, not here.
