---
name: adr-write
description: Walks the user through writing an Architecture Decision Record to docs/adr/NNNN-slug.md, updates docs/adr/index.md, commits as its own commit. Pocock pattern, AI-safety-flavored — includes Safety Implications and Revisit-If sections so future agents know when to reopen the decision.
when_to_use: A load-bearing decision has just been made (or is about to be). Called from /grill-with-docs (deviation path), /spec-builder (when Deviation from anchors is non-empty), or standalone whenever the user makes a non-obvious technical choice with ≥2 real alternatives.
user-invocable: true
argument-hint: "[the decision being made]"
---

# Purpose
Load-bearing decisions get written down. Without ADRs, the codebase becomes opaque to its own future agents — the *why* of a design choice is invisible, and future agents either re-litigate the decision or repeat the alternatives that were already rejected. ADRs are the project's institutional memory; in a research codebase, they're also the audit trail when a paper reviewer asks "why this method?".

# Workflow
1. **Is this actually load-bearing? Gate first.** Check:
   - Does it change a method, an eval, an anchor file (CONTEXT.md, design_doc.md, paper.md), or a one-way door (irreversible commit)?
   - Are there **≥2 real alternatives** (not "default vs do-nothing")?
   - Would a future agent — or yourself in 3 months — be confused without the *why*?
   If any answer is "no", it's a `docs/notes.md` entry, not an ADR. **Stop.**
2. **Frame the decision** before writing:
   - **Question** — what's actually being decided, in one sentence?
   - **Alternatives** — ≥2 real options, each with pros / cons / why-not.
   - **Evidence** — what data / reasoning / prior art supports the choice?
   - **Safety implications** — eval validity, threat model, capability-safety conflation, reward-hacking surface. Explicitly "none" if none apply.
   - **Revisit-if** — concrete signals that would flip the decision.
3. **Get the next ADR number:**
   ```bash
   ls docs/adr/ | grep -E '^[0-9]{4}' | sort | tail -n1
   ```
   Increment. Slug = kebab-case, 3–5 words, names the decision (`use-heldout-sae-eval`, not `eval-changes`).
4. **Draft `docs/adr/NNNN-slug.md`** using the structure in `references/adr-template.md`. Copy the template; fill every section. Don't skip Safety Implications.
5. **Update `docs/adr/index.md`** with one row: `| NNNN | Title | accepted | YYYY-MM-DD |`.
6. **Commit as its own commit:** `docs(adr): NNNN — [title]`. One ADR per commit, no bundling. ADRs are git savegames; future `git log --oneline docs/adr/` should read as the project's decision history.

# Rules
- **If only one real alternative was considered, the user hasn't decided — they've defaulted.** Ask them to surface alternative B before continuing. The frame "we'll do X" with no honest "or we could have done Y, and here's why we didn't" is not an ADR.
- **The Safety Implications section is non-negotiable.** Even if it's "none — not safety-affecting", say it explicitly. Implicit nulls are how safety surfaces sneak in.
- **Revisit-If must list ≥1 concrete signal.** "Maybe later" is not a signal. "If model capability crosses MMLU 90 on held-out subset" is. Specificity is the cost of admitting the decision is contingent.
- **Never delete an ADR.** Supersede it — write a new ADR with `Supersedes: NNNN` in the header, mark the old one's status as `superseded by NNNN` in the index. The decision history must be append-only or the audit trail loses.
- **One ADR per commit.** Don't bundle. If `/grill-with-docs` surfaced three deviations, that's three ADRs, three commits.
- **The deciders field names who signed off.** Solo founder: just `[@you]`. With collaborators: name them. This matters when a reviewer asks who's on the hook for the call.

# Read first
- `references/adr-template.md` — the format, with a fully worked example at the bottom.
- `docs/adr/index.md` — to see existing ADRs (avoid duplicating, find supersede candidates).
- `docs/adr/0001-template.md` — the in-repo template (this skill's template extends it with the worked example and the AI-safety prompts).
- `docs/safety-patterns.md` — the Safety Implications section's checklist of failure modes.

# Anti-patterns
- **Writing an ADR for a non-load-bearing decision.** A choice of variable name, a tweak to a hyperparameter, a refactor that doesn't change behavior — these are `docs/notes.md` entries. ADRs are for things future agents would re-litigate.
- **"Alternatives considered: A vs not doing A."** That's not a decision; that's a justification for the default. Surface a real alternative B.
- **Skipping Safety Implications because it "feels obvious".** In a safety project, the most dangerous ADR is the one where safety implications are unstated and the next agent assumes there are none.
- **Vague Revisit-If** ("if things change", "if we learn more"). Be concrete: a number, a benchmark, an event. If you can't name it, the decision wasn't actually constrained — make it.
- **Editing an existing ADR after it's been committed.** Always supersede. The point of the audit trail is that decisions are stamped at the time they were made; editing erases the history.
- **Bundling multiple decisions in one ADR.** "We chose X for eval and Y for split and Z for model." Each is its own ADR. The point of numbering is independent supersession.
