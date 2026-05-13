---
name: cross-verify
description: Council of models for a critical calculation, a surprising result, or a load-bearing claim. Dispatch the same artifact to 2-3 model families; 2-of-3 agree → high confidence; split → human adjudicates.
when_to_use: A calculation the paper rests on; a result that surprised you; a key claim about to be written down; whenever "the model that wrote it also verified it" isn't good enough. Triggers on "cross-check", "second opinion", "is this result real", "council of models", "multi-model review".
user-invocable: true
argument-hint: "[the calculation, result, or claim to check]"
domain: research-method
project_types: [within-dist, novel]
criticality: medium
---

# Purpose
The model that wrote the code does not get to verify it — it grades its own work too highly and will say "verified" without checking. For anything load-bearing, convene a **council**: send the same question or artifact to 2–3 different model families (Claude + GPT + Gemini), have each one independently re-derive or critique it, then compare. 2-of-3 agree → high confidence. Split → escalate to the human. Also covers the inverse question: *is this surprising result actually a bug?* — because a surprising result is probably a bug in code, data, hardware, or the reference implementation before it's a discovery (the 80% Bug Rule).

# Workflow
1. **Isolate the artifact.** The exact calculation / result / claim, plus the minimum context needed to judge it. Don't dump the whole repo — a tight artifact gets a sharper critique.
2. **Pick the council.** Use `config/models.json` aliases:
   - `fast_operator` (Claude) — the model in this session, or a fresh Claude.
   - `second_opinion` — a *different* family (Codex/GPT). Cross-family is the point.
   - A third — Gemini. The template doesn't ship a Gemini alias; tell the user to add one to `config/models.json` (e.g. `third_opinion`) if they want a true 3-way. Two families is the floor; three breaks ties without a human.
3. **Dispatch the right prompt** from `references/protocol.md`:
   - "Critique / re-derive this calculation" — for a calculation or numeric result.
   - "Is this surprising result a bug?" — for a result that came out better/weirder than expected.
   Send the *same* prompt to each model, independently. Don't let one see another's answer (no anchoring).
4. **Collect verdicts.** For each model: agree / disagree / found-an-error, with the reasoning and any corrected value.
5. **Adjudicate.**
   - All agree → high confidence. Record it. (Still not proof — note the residual risk.)
   - 2-of-3 agree → likely correct; flag the dissent and what it claimed.
   - Split / 2 disagree → **stop. Hand all verdicts to the human.** Do not pick a winner yourself.
6. **Write it down** in the run folder (`experiments/YYMMDD_<name>/`) and, if the claim is going in the paper, in `docs/progress.md`: the artifact, the council, each verdict, the adjudication.

# Rules
- Different model families, not the same model twice — same family makes the same mistakes.
- Each model verifies *independently*. Sharing answers turns a council into an echo.
- "Verified" requires the check to have actually run and returned. Watch the failure modes: a model that says "verified" without checking; a model that adjusts numbers to match the expected answer; a model that invents terms/coefficients to justify a result it didn't derive; a model that caves to the answer it thinks you want.
- A surprising result that survives the council is *trustworthy*, not *proven* — and it was never *false*, just not yet trustworthy. Say so.
- Council ≠ green light to skip `/verify`. It's an extra layer on top of tests, baselines, and reproduction — not a replacement.

# Read first
- `references/protocol.md` (the exact prompts to send each model)
- `docs/research-workflow.md` (Cross-Model Verification, the 80% Bug Rule)
- `config/models.json` (alias definitions)

# Output template
## Council verdict
- Artifact checked:
- Council (aliases): fast_operator (Claude), second_opinion (GPT), [third_opinion (Gemini)]
- Verdicts:
  - Claude: [agree / disagree / found error] — [reasoning, corrected value if any]
  - GPT: [agree / disagree / found error] — [...]
  - Gemini: [agree / disagree / found error] — [...]
- Adjudication: [high confidence / likely correct, dissent noted / SPLIT — escalated to human]
- Residual risk:
- Recorded in: experiments/YYMMDD_<name>/ [and docs/progress.md if paper-bound]
