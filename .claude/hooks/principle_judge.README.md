# `principle_judge.py` — LLM-judge PreToolUse hook

A PreToolUse hook on `Write|Edit` that calls a small/fast model (the
`code_judge` alias in `config/models.json`) to evaluate every code edit
against the principles in `principles.md`. Blocks edits that violate
research-mode anti-patterns (silent fallbacks, hardcoded model IDs, fake
verification, etc.) and injects structured feedback into the next turn.

## Default: disabled

The hook short-circuits on exit 0 unless `RESEARCH_GUARD=1` is set in the
environment. This is intentional — the judge costs a model call per edit
and is opt-in. Enable it during sessions where graceful-fallback shapes
are showing up:

```bash
export RESEARCH_GUARD=1
# now every Write/Edit goes through the judge
```

To disable globally for the current session: `unset RESEARCH_GUARD`.

## Escape hatch: per-file opt-out

If the judge keeps blocking an edit you know is correct, prepend
`# noqa: research-guard` to the first 5 lines of the new content. The
hook checks for this marker before calling the judge and skips the file.
Use sparingly — every escape hatch is a principle the judge needs to learn.

## Fail-open by design

The judge is a *sensor*, not a *gate*. On infrastructure failure (network
timeout, missing API key, malformed JSON response, unresolvable alias),
the hook logs to stderr and exits 0. Better to miss a violation than to
block all edits because Gemini is down.

## What the model sees

The judge gets:
1. `principles.md` (the system-level rules)
2. The file path being edited
3. The new content (or `new_string` for an Edit)
4. A request to return JSON: `{"verdict": "PASS|BLOCK", "violations": [...]}`

5-second timeout. Anything else fails open.

## What gets blocked

On `BLOCK`, the hook exits 2 with a stderr message that names each
violated principle, quotes the offending evidence, and suggests a fix.
Claude Code injects this into the next turn so the agent knows *why*
the edit failed.
