---
name: experiment
description: Shape an idea into a minimal viable experiment — tests one question, clear pass/fail, cheap, disposable, points to the next decision. Produces a filled hypothesis card.
when_to_use: After de-risking points somewhere worth a real run; whenever an idea needs to become a runnable, falsifiable experiment with explicit verification.
user-invocable: true
argument-hint: "[idea, hypothesis, or problem]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Turn a research idea into a minimal viable experiment (MVE) and a written hypothesis card. A good MVE tests **one** question, has an unambiguous success/failure signal, is cheap to run, is easy to throw away, and points cleanly to the next decision. A bad MVE builds infrastructure before learning the key thing.

# Workflow
1. Extract the single core hypothesis. One claim, stated so it could be wrong.
2. Fill a copy of `hypothesis-template.md` — copy it into the run folder as `experiments/YYMMDD_<name>/hypothesis.md` and complete every section.
3. Define the smallest viable experiment that moves belief on that claim. If it needs new infra, shrink it until it doesn't.
4. State the success signal, the failure signal, and what an *ambiguous* result would look like — in advance.
5. Name the sanity checks up front: if the result lands, what would prove it's a bug instead? (Surprising → suspect a bug first; escalate to `/cross-verify`.)
6. Pick the fastest implementation path. Warm-start from `references/` if a repo fits (see `/derisk`).
7. Recommend: run now / refine the design first / discard.

# Rules
- Optimize for uncertainty reduction, not polish. A cheap read on the question beats a full architecture.
- One question per experiment. If it's testing two things, it's two experiments.
- Flag confounders and measurement risks explicitly — weak metric, wrong baseline, leakage, contaminated data.
- Run folders are `experiments/YYMMDD_short-name/` (e.g. `260513_logit-lens-sweep`); log one paragraph in `experiments/_index.md`.

# Fail loudly — no silent fallbacks
- No `try/except: pass`. No `except Exception: return None`. An error you swallow is a bug you've hidden — and a graceful fallback is a reward-hacking move: it makes the run "succeed" while the path you actually care about never executes.
- No synthetic / mock data when a real input is missing or an API is down. Surface the failure. Missing data *is* a result.
- Rich logging on every step — inputs, shapes, intermediate values, exceptions with stack traces — written to the run folder. The logs are what you (and the agent) read to debug the *next* iteration; thin logs make the loop blind.
- If a check can't run, say so loudly and stop. Don't paper over it and report a green run.

# Operational tips
- **CLI args for every script** — no hardcoded paths once you leave the notebook.
- **Cache LLM responses** to disk (keyed by prompt+model) — reruns shouldn't re-pay.
- **`.jsonl` + pandas** for results — one record per line, append-only, trivially resumable.
- **Experiment folders `YYMMDD_name/`** — date-prefixed, self-contained, throwaway.
- **Fail fast** — assert preconditions at the top of the script, not 200 lines in.
- **Shuffle datasets** before slicing — order is a confound waiting to happen.
- **Sweep LR / temperature in logspace**, not linspace.
- **Use the model's chat template** for instruct models — raw-text prompting silently degrades them.
- **Reuse model aliases** from `config/models.json` — never hardcode a provider model ID.

# Read first
- `hypothesis-template.md` (the card you produce — copy and fill it)
- `docs/research-workflow.md` (Minimal Viable Experiments, the 80% Bug Rule)
- `experiments/_index.md` and `experiments/_template.md`

# Output template
## Experiment brief
- Hypothesis (one sentence):
- Why it matters (what decision it changes):
- Minimal viable experiment:
- Inputs / outputs:
- Success signal:
- Failure signal:
- Ambiguous outcome looks like:
- Sanity checks (if it lands, what would prove it's a bug?):
- Implementation path (warm-start repo, if any):
- Recommendation: [run now / refine / discard]
