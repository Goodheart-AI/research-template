---
name: review-plan
description: Send the current docs/roadmap.md + docs/TODO.md to a DIFFERENT model (via the second_opinion alias) for a research-mode principles review. Catches graceful-fallback shapes, over-engineering, missing MVE, test-cheating risks before any code is written.
when_to_use: After /to-roadmap produces a plan. At project init (invoked by /init-project step 7). Mid-project after replanning. Use when you want a second opinion on a plan from a model that DIDN'T write it.
user-invocable: true
argument-hint: "[optional: focus area]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
The model that drafted the plan is the worst auditor of it — same training, same blind spots, same reflex toward graceful fallbacks and infra-before-validation. This skill hands `docs/roadmap.md` + `docs/TODO.md` to a **different** model family (via `config/models.json`'s `second_opinion` alias) with a fixed research-mode principles checklist. Output is a structured verdict the human (or `/init-project`) acts on. The reviewer **reports**, it does not edit.

# When to use
- Step 7 of `/init-project` (right after `/to-roadmap` writes the plan).
- Anytime the plan is replanned mid-project (new vertical slice added, scope shift, falsifier change).
- When a plan "feels off" but you can't name it.
- Before dispatching the first TDD task — bad plan = wasted slices.

# Workflow
1. **Read the artifacts.** `docs/roadmap.md` (the plan), `docs/TODO.md` (current vertical's tasks), `docs/design_doc.md` (so the reviewer knows what the plan is meant to serve). If any is missing, abort with "run /to-roadmap first".
2. **Build the review prompt.** Compose from `references/review-prompt.md`: embed the principles checklist (`references/research-mode-principles.md`), the plan, the TODO, and a short design-doc excerpt (mission + falsifier + project type). Output JSON schema is fixed.
3. **Call a different model.** Use the project's `scripts/model_client.py` wrapper. Resolve via `second_opinion` alias; the wrapper's anti-cheat routing already guarantees the reviewer's family ≠ implementer's family. **Never hardcode a model ID.** Invocation: `uv run python scripts/model_client.py chat --task review --prompt-file <tmpfile>` — `review` task is wired to `second_opinion` with `anti_cheat: true` in `config/models.json`.
4. **Parse the verdict.** Expect JSON: `{verdict: PASS | NEEDS_REVISION | REJECT, findings: [{principle, violation, location, suggested_fix}], summary}`. If parse fails, re-prompt once with "return ONLY the JSON object, no prose"; if it fails twice, fail loudly — don't paper over it.
5. **Record.** Append to `docs/notes.md` under a dated heading: the verdict, summary, full findings list, the model + provider that produced it. For each finding with a `location` pointing into `docs/roadmap.md`, also insert an inline `<!-- REVIEWER (YYYY-MM-DD): <principle> — <suggested_fix> -->` comment on that line.
6. **Commit.** `review(plan): second-model principles check — <verdict>`. One commit, scope-limited to `docs/notes.md` and `docs/roadmap.md`.

# Rules
- The reviewer is **read-only on the plan's semantics**. It inserts machine-tagged HTML comments and notes; it does not rewrite tasks or reorder verticals. The human (or `/init-project`) decides whether to iterate.
- Different model family is non-negotiable. If `pick_different_family` raises `MissingAPIKeyError`, surface that to the user with the missing env var name — don't fall back to the same-family model.
- `NEEDS_REVISION` or `REJECT` does **not** auto-block the project. It reports and the user (or the `/init-project` orchestrator) decides whether to revise the plan, ack the dissent, or override with an ADR entry.
- The principles checklist is a closed set (`references/research-mode-principles.md`). Don't invent new principles inline — if the reviewer flags something not on the list, classify it under the nearest principle and note "off-list" in the finding.
- The verdict is durable. It goes in `docs/notes.md` even on PASS — future agents (and future-you) need to see that a review happened.

# Read first
- `references/research-mode-principles.md` — the principles the reviewer applies (code shape / plan shape / research integrity / context-rot signature).
- `references/review-prompt.md` — the exact JSON schema and prompt template sent to the reviewer.
- `config/models.json` — alias and anti-cheat routing definitions.
- `docs/research-workflow.md` — what a "good plan" looks like in this template.

# Output template (also goes in docs/notes.md)
## Plan review (YYYY-MM-DD)
- Reviewer: `<provider> / <model_id>` (via `second_opinion` alias; differs from implementer family `<impl_family>`)
- Verdict: **PASS** | **NEEDS_REVISION** | **REJECT**
- Summary: <1-2 sentences>
- Findings:
  - **[principle name]** — `<location>` — violation: <what was wrong>; fix: <suggested change>.
  - ...
- Inline annotations: <N> `<!-- REVIEWER -->` comments inserted into `docs/roadmap.md`.
- Next step: <user iterates / accepts dissent / overrides with ADR>.
