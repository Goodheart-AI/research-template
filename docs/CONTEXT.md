# CONTEXT — Project glossary

The shared vocabulary of this research project. Update as the language stabilizes; agents read this before any non-trivial work. Pocock pattern: terms here are load-bearing — they appear in specs, plans, paper, and code without redefinition.

## Project terms
<!-- Local concepts that don't exist outside this repo. Define the term, then one sentence on what it means *here*. -->
<!-- example -->
<!-- - **the safety claim** — the specific behavior the paper argues the method induces. Operationalized as `experiments/safety_claim/eval.py`. -->
<!-- example -->
<!-- - **the failure mode** — the worst-case behavior the method is meant to prevent. Frozen at design time; do not redefine without an ADR. -->
<!-- example -->
<!-- - **the probe** — the linear classifier trained in `experiments/probe/`. "Probe accuracy" without qualifier means held-out probe accuracy. -->

## AI-safety-standard terms with this project's gloss
<!-- Field-standard terms that the literature defines vaguely. Pin the operational meaning *in this project*. -->
<!-- example -->
<!-- - **reward hacking** — in this project, specifically: the model achieving high eval score via shortcut features rather than the intended behavior. Detected via the held-out eval in `evals/heldout/`. -->
<!-- example -->
<!-- - **eval contamination** — measured against the decontamination corpus in `evals/decontam/`. We test n-gram overlap and embedding similarity. -->
<!-- example -->
<!-- - **deceptive alignment** — out of scope for this project unless explicitly noted; we test for the narrower property of "behaves differently when it believes it is unobserved", not for the full Hubinger taxonomy. -->

## Model / agent roles
See `docs/agent-roles.md` for who-does-what (planner, implementer, reviewer, verifier, test-writer) and the anti-cheat invariant.

## Anchors
Precedence order when sources disagree (top wins):
1. `docs/paper/paper.md` — the publication target. If the paper makes a claim, the code must justify it.
2. `docs/design_doc.md` — the project's frozen intent. Methodology lives here.
3. `docs/CONTEXT.md` (this file) — the vocabulary the other anchors use.
4. Everything else (`docs/roadmap.md`, `docs/notes.md`, `docs/plan.md`, code, comments).

If an agent finds the code contradicting paper or design_doc, surface the conflict in `docs/notes.md` and stop — do not silently align code to the more recent file.

## Maintenance
- `/grill-with-docs` reads this file plus `docs/design_doc.md` and `docs/paper/paper.md` when stress-testing plans. Drift between any of them is a flag.
- `/golden-principles-audit` reports terms used in code/specs that aren't defined here — add them or rename.
- When a term in this file becomes ambiguous (two parts of the codebase use it differently), that's an ADR, not a rename. See `docs/adr/`.
