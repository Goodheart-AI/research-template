# ADR 0001 — [decision title]

- Status: template
- Date: YYYY-MM-DD
- Deciders: [@you]
- Supersedes: —

## Context
What triggered this decision. Reference the spec or notes that led here.

## Decision
What we chose. One sentence first, then a paragraph.

## Alternatives considered
At least two real alternatives. If only one, you haven't decided — you've defaulted.

1. **[alt-A]** — pros / cons / why-not.
2. **[alt-B]** — pros / cons / why-not.

## Consequences
What's now true. What's now constrained. What new work this unlocks or blocks.

## Safety implications
AI-safety-specific. Does this affect:
- Eval validity (held-out sets, contamination, leakage)?
- Threat model (new attack surface? new capability surface?)?
- Capability vs safety conflation (is this a "safety" change that's actually capability?)?
- Reward hacking surface (does it widen the gap between metric and intent?)?

If none apply, say "none — not safety-affecting" explicitly.

## Revisit if
Signals that would flip this decision:
- Model capability crosses threshold X.
- New attack/eval method Y is published.
- Empirical result Z contradicts an assumption.
- Project pivots to [scope change].
