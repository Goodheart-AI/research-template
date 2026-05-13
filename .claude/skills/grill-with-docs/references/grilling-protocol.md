# The 6-question grilling protocol

Ask **one at a time**. Read the anchors first (`docs/CONTEXT.md`, `docs/design_doc.md`, `docs/paper/paper.md`, `docs/adr/*`, `docs/codebase-patterns.md`). If the proposal already contradicts an anchor, lead with that contradiction — don't pretend you haven't noticed.

If an answer is mushy, ask the follow-up. If it's confident but wrong, point at the anchor that contradicts it. If it's an honest "I don't know", that's the answer — record it and decide what to do (usually: stop and learn before specifying).

---

### Q1. Glossary alignment — which CONTEXT.md term is doing the most work in this proposal, and does it mean what the glossary says?

**Anchor:** `docs/CONTEXT.md`

**Why it matters:** Terms drift first. The proposal says "we'll test reward hacking" — does "reward hacking" mean what `CONTEXT.md` says it means in this project (e.g. "the model achieving high eval score via shortcut features rather than intended behavior, detected via the held-out eval"), or has the user quietly broadened it to include outer-loop misalignment, or narrowed it to a specific probe? Silent redefinition = downstream code and paper end up measuring different things.

**Follow-up if mushy:** "Read the entry in CONTEXT.md. Does the proposal use the term in that operational sense, or has it shifted? If shifted, which way and why?"

**Anti-cheat:** If the user wants the term to mean something different here, that's an ADR, not a redefinition in passing. Route to `/adr-write`.

**AI-safety flavor:** Terminology drift is the cheapest contamination vector. Bigger drift events all started as small redefinitions nobody flagged.

---

### Q2. Scope vs design_doc — which claim or method does this change touch, and does the change stay inside design_doc or jump outside?

**Anchor:** `docs/design_doc.md` (and `docs/paper/paper.md` if present — paper outranks design_doc per the precedence in CONTEXT.md).

**Why it matters:** The design doc is the frozen intent. The project is allowed to evolve, but the evolution must be named. "We'll also try X" inside a plan that originally specified Y is a scope expansion — sometimes fine, sometimes a different project entirely. The risk is shipping a paper whose methods section describes Y while the experiments tested X.

**Follow-up if mushy:** "Point at the specific paragraph or method in design_doc that this change touches. If it's not in design_doc, is this an extension (write an ADR) or a pivot (back to `/interview`)?"

**Anti-cheat:** If the proposal jumps outside design_doc and the user says "it's still the same project, we don't need an ADR", insist. Untracked scope expansion is how research projects become unreproducible.

**AI-safety flavor:** Scope drift in safety projects often takes the shape of "we'll also measure capability while we're here" — at which point the artifact accidentally becomes a capability paper with a safety preface. Name the deviation.

---

### Q3. Local falsifier — what's the falsifier for THIS specific change, separate from the project's overall falsifier?

**Anchor:** `docs/design_doc.md` § Hypothesis + falsifier.

**Why it matters:** The project has a top-level falsifier (from `/interview` Q5). This specific change has its own. If you can't say what result would make you abandon *this* change (vs the whole project), you're not running an experiment — you're running a confirmation. Every step needs its own kill criterion.

**Follow-up if mushy:** "Concretely: what number / plot / failure case would tell you this change *didn't* do what you wanted, even if the overall project hypothesis is still alive? If nothing would tell you that, the change isn't experimental — it's instrumentation."

**Anti-cheat:** A change with no local falsifier and no instrumentation purpose is busywork. Stop and reconsider before specifying it.

**AI-safety flavor:** Safety projects accumulate "small additions" that each individually have no falsifier; the final artifact is then unfalsifiable as a whole even though each piece was "just engineering". Q3 is the dam.

---

### Q4. Safety failure mode — which AI-safety failure mode could this change mask?

**Anchor:** `docs/safety-patterns.md`

**Why it matters:** The taxonomy in `safety-patterns.md` is the stock list. Pick the most plausible mode for this specific change:
- **Eval contamination** — the change touches anything that reads eval data, prompts, or splits.
- **Capability uplift** — the change increases model effectiveness on a benchmark, intentionally or not.
- **Reward hacking in eval logic** — the change touches the eval scoring path (threshold, metric, aggregation).
- **Prompt injection in data pipeline** — the change adds untrusted text to a prompt-construction path.
- **Capability ↔ safety conflation** — the "safety" metric correlates with model size or general capability.

**Follow-up if mushy:** "If none of those, why? Walk me through how this change interacts with eval splits, prompt construction, scoring, and the held-out set. If you can't name an interaction, the change probably has one you haven't found yet — point at the data flow path in codebase-patterns.md."

**Anti-cheat:** "It's not a safety change" is not an answer. Every change in a safety project has a safety surface. The honest answer is the size of the surface, not its absence.

---

### Q5. Anti-cheat baseline — is the implementer model going to be the same family as the reviewer?

**Anchor:** `docs/agent-roles.md` (the anti-cheat invariant) + `config/models.json`.

**Why it matters:** Same-family review preserves the implementer's blind spots. Schwartz's physics work showed cross-family review catches errors neither family finds alone. If the proposal doesn't name implementer and reviewer families, the routing will fall back to defaults — which may or may not be cross-family for this specific task.

**Follow-up if mushy:** "Which family will implement this? Which family will review it? If they're the same, what's the justification? (`config/models.json:anti_cheat_routing` is the source of truth.)"

**Anti-cheat:** If the answer is "we haven't decided", stop. Decide before specifying. A spec with implicit routing is a spec that will route through the implementer's family for review and quietly miss the bugs the implementer was structurally going to make.

**AI-safety flavor:** Reward hacking lives in the writer-verifying-themselves shortcut. Q5 is where that shortcut gets named.

---

### Q6. ADR needed? Is the load-bearing decision in this proposal new enough to need an ADR?

**Anchor:** `docs/adr/index.md`

**Why it matters:** A decision is load-bearing if (a) it changes a method, an eval, an anchor file, or a one-way door, and (b) there are ≥2 real alternatives. If Q1, Q2, or Q4 surfaced anything load-bearing — and the design_doc / CONTEXT.md / ADRs don't already capture it — the answer is yes: `/adr-write` before `/spec-builder`.

**Follow-up if mushy:** "Read the ADR index. Is the decision in this proposal already captured by an existing ADR? If yes, which? If no, would a future agent reading just CONTEXT.md and the ADRs be able to reproduce your reasoning? If not, it's an ADR."

**Anti-cheat:** "It's not load-bearing" is a claim you have to defend. Default to writing the ADR — they're cheap, and missing ones cost compound interest. The cost of an over-eager ADR is one extra commit; the cost of a missing one is six months of agents re-deriving the wrong decision.

---

## After the 6 — classify

- **Aligned** — all 6 answered, anchors hold. Output: one-paragraph summary in `docs/notes.md`, then proceed to `/spec-builder` or `/plan`.
- **Deviation from anchors** — Q1, Q2, Q4, or Q6 surfaced a real deviation. Output: `/adr-write` first, then return here for the proceed call.
- **Reopens a settled question** — Q1 or Q2 found the proposal contradicts a frozen anchor (paper, design_doc as currently committed). Output: this isn't a plan, it's a new direction. Go back to `/interview` for that branch. Don't paper over the conflict.

Record the classification + a one-line summary of each answer in `docs/notes.md` under a dated entry. The next agent will read this trace before they touch the proposal.
