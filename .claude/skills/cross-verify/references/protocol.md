# Council protocol — the exact prompts

Send the **same** prompt to each model in the council, independently. No model sees another's answer until all verdicts are in. Use `config/models.json` aliases (`fast_operator` = Claude, `second_opinion` = GPT/Codex, add a third for Gemini).

Fill the `[...]` slots with the tightest possible version of the artifact — enough to judge it, nothing more.

---

## Prompt A — "Critique / re-derive this calculation"

> You are an independent reviewer. Below is a calculation (and the result it produced) from a research project. Do **not** trust it. Re-derive it from first principles yourself, then compare.
>
> **The calculation / claim:**
> [statement of what is being computed, the inputs, and the method used]
>
> **The result it produced:**
> [the number / expression / output]
>
> **Context you need:**
> [definitions, conventions, units, any non-standard choices — be explicit; reviewers default to textbook conventions and will silently revert to them otherwise]
>
> Do this:
> 1. Derive the result independently. Show every step. If you skip a step, say "I am not deriving this step" — do not write "this becomes" or "for consistency" to paper over it.
> 2. Compare your result to theirs. State: **agree** / **disagree** / **found an error**.
> 3. If you disagree, give your value and pinpoint where theirs goes wrong (line, term, sign, factor).
> 4. If anything is underspecified such that you can't derive it, say so — do not invent a coefficient, term, or assumption to make it work.
> 5. End with one line: `VERDICT: agree | disagree | error-found` and your corrected value if any.

---

## Prompt B — "Is this surprising result a bug?"

> A research experiment just produced a result that is better / stranger than expected. Before anyone celebrates, your job is to assume it's a bug and try to find it. A surprising result is, more often than not, an artifact of code, data, hardware, or the reference implementation — not a discovery. The result is not necessarily false; it is not yet trustworthy.
>
> **What was expected:**
> [the prior — what a normal result would have looked like]
>
> **What actually happened:**
> [the surprising result — the number, the plot, the behavior]
>
> **The setup:**
> [data source and how it was split; the metric and exactly how it's computed; the baseline; the model/code path; relevant config — seeds, prompt template, eval harness]
>
> Go through each of these and say whether it could explain the result:
> 1. **Implementation bug** — wrong shape, off-by-one, a path that silently no-ops, a `try/except` swallowing a failure, a fallback that ran instead of the real path.
> 2. **Data issue / leakage** — train–test contamination, the test set seen in pretraining, a label leaking through a feature, duplicates across splits.
> 3. **Measurement mismatch** — metric computed on the wrong split or in the wrong units; eval harness differs from the baseline's; the baseline number is itself wrong or stale.
> 4. **Confounder** — something correlated with the thing being measured that wasn't controlled; ordering effects; a single lucky seed.
> 5. **Bad interpretation** — the result is real but doesn't mean what it's being read to mean.
>
> For each: **plausible / unlikely / ruled out** + a concrete check that would settle it (e.g. "re-run with a fresh seed", "hash test examples against the training corpus", "compute the metric on the held-out split").
> End with one line: `VERDICT: likely-bug (which one) | likely-real-needs-checks | likely-real` and the single cheapest check to run next.

---

## After collecting verdicts

| Verdicts | Adjudication |
|---|---|
| All agree | High confidence. Record it. Note residual risk — agreement is not proof. |
| 2-of-3 agree | Likely correct. Record the dissent and exactly what it claimed; decide whether the dissent's check is cheap enough to run anyway. |
| Split / 2 disagree | **Stop.** Present all verdicts (verbatim reasoning) to the human. Do not pick a winner. |

Whatever the outcome, write it into `experiments/YYMMDD_<name>/` — and into `docs/progress.md` if the claim is going in the paper. The council is a layer on top of `/verify` (tests, baselines, reproduction), not a substitute for it.
