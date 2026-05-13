# Placeholder map

Every `{{VAR}}` placeholder introduced by W1.2's bootstrap rewrite, plus those `/init-project` and its delegated skills are expected to populate. This is the lookup table `/init-project` consults at step 3 and the orchestrator's source of truth when a step has to fill a placeholder by hand.

## Conventions

- **Style.** All placeholders use `{{VAR}}` (double-brace) with `UPPER_SNAKE_CASE` keys.
- **Sed-safety.** Values must not contain literal `/`, newlines, or unescaped `&`. If they do, the filler uses the Edit tool with exact-string replace, not shell `sed`.
- **Default.** If a placeholder's filler is skipped, the placeholder itself is left intact (it parses as literal text). This is intentional — old non-cookiecutter consumers of the template should still get readable docs.
- **Hint comments.** Every placeholder is preceded in the file by an HTML comment of the form `<!-- HINT: {{VAR}} filled by <filler> from <source>. -->`. The hint is the ground-truth doc; this table mirrors it.

## Table

| Placeholder | File | Filled by | Source | Format / constraint |
|---|---|---|---|---|
| `{{PROJECT_NAME}}` | `AGENTS.md` (title, §1), `README.md` (title), `docs/design_doc.md` (title), `docs/paper/paper.md` (if W1.2 wired it) | `scripts/bootstrap.sh` | `--name` flag or interactive prompt | Human-readable string, ≤80 chars. Example: `SAE Probe Transfer Study`. May contain spaces and capitalization. |
| `{{PROJECT_SLUG}}` | `pyproject.toml` (`name` field) | `scripts/bootstrap.sh` | `--slug` flag or interactive prompt | Kebab-case, matches `^[a-z][a-z0-9-]*[a-z0-9]$`. Example: `sae-probe-transfer`. Validated by bootstrap; rejects on mismatch. |
| `{{MISSION_ONE_LINE}}` | `AGENTS.md` §1 Mission | `scripts/bootstrap.sh` | `--mission` flag or interactive prompt | ≤120 chars. The scientific goal in one sentence. Example: `Test whether linear probes trained on SAE features of a 1B model transfer to a 7B model.` |
| `{{PROJECT_DESCRIPTION}}` | `README.md` (under title) | `scripts/bootstrap.sh` | `--description` flag or interactive prompt | ≤200 chars. Public-facing one-paragraph description. May differ from mission (mission = scientific goal; description = pitch for someone landing on the repo). |
| `{{RESEARCH_QUESTION}}` | `docs/design_doc.md` (§Research Question) | `/interview` (during `/init-project` step 2-3) | Q1 answer from the 8-question interview | 1–2 sentences. Must have a yes/no answer. Example: `Do linear probes trained on SAE features at layer 12 of a 1B model achieve >0.7 AUC when evaluated on the matching layer of a 7B model?` |
| `{{PROJECT_TYPE}}` | `docs/design_doc.md` (§Project Type) | `/interview` (during `/init-project` step 2-3) | Q8 answer | One of: `pipeline`, `within-distribution`, `novel`. Lower-case, no quotes. Gates everything downstream (curation, derisk depth, lit-review necessity). |
| `{{PAPER_TITLE_PLACEHOLDER}}` | `docs/paper/paper.md` (title heading) | `/interview` (during `/init-project` step 3) — *if W1.2 wired this placeholder* | Working title (often = `{{PROJECT_NAME}}` early on) | Free-form string. Falls back to `{{PROJECT_NAME}}` if interview didn't surface a separate paper title. |
| `{{CLAIMS_PLACEHOLDER}}` | `docs/paper/paper.md` (§Abstract / §Contributions) | `/interview` (during `/init-project` step 3) — *if W1.2 wired this placeholder* | Derived from Q1 + Q5 (research question + falsifier) | 1–3 bullet claims, each one sentence. May be left as `<!-- TODO: fill once first results land -->` if interview surfaced no crisp claims yet. |

## Who fills what — at a glance

| Filler | Placeholders | Step in /init-project |
|---|---|---|
| `scripts/bootstrap.sh` | `PROJECT_NAME`, `PROJECT_SLUG`, `MISSION_ONE_LINE`, `PROJECT_DESCRIPTION` | Pre-condition (must run before /init-project) |
| `/interview` (driven by /init-project) | `RESEARCH_QUESTION`, `PROJECT_TYPE`, `PAPER_TITLE_PLACEHOLDER`, `CLAIMS_PLACEHOLDER` | Step 2 (interview) → Step 3 (substitution commit) |
| `/warm-start` | None directly — populates AGENTS.md §References block which is a `<!-- /warm-start populates this section -->` marker, not a `{{VAR}}` | Step 4 |
| `/distill-context` | None directly — appends a §Prior Art subsection to `docs/design_doc.md` | Step 5 |
| `/curate-template` | None — operates on files, not placeholders | Step 6 |

## Marker blocks (not `{{VAR}}` but populated similarly)

These use HTML comment markers instead of `{{VAR}}` because they're block-level (multiple bullets / paragraphs), not single tokens:

| Marker | File | Populated by | Format |
|---|---|---|---|
| `<!-- /warm-start populates this section -->` | `AGENTS.md` §2 References | `/warm-start` | Bullet list: `- references/<name>/ — <one-line why> (source: <url>, license: <SPDX>)` |
| `<!-- /interview populates this section -->` | `AGENTS.md` §3 Success criteria | `/interview` (via /init-project step 2 or 7) | 1–3 bullets describing pass/fail criteria for the project |

## Edge cases the orchestrator must handle

- **Placeholder named here but absent in the file.** W1.2 may not have wired every placeholder by the time `/init-project` runs (parallel waves). Strategy: read the file, regex-find existing `{{VAR}}` instances, only fill what's present. Don't invent placeholders that aren't there.
- **Placeholder present but no value available.** E.g. `{{CLAIMS_PLACEHOLDER}}` when interview produced no crisp claims. Strategy: substitute with `<!-- TODO: fill once first results land -->` rather than leaving the raw `{{...}}` token.
- **Same placeholder in multiple files.** `{{PROJECT_NAME}}` appears in 4 files. Strategy: bootstrap.sh handles all 4 in one sed pass; /init-project never re-substitutes `{{PROJECT_NAME}}` (bootstrap did it).
- **User edited a substituted value by hand.** E.g. they renamed the project after bootstrap. Strategy: not our problem — /init-project does not re-read flag values. The user-edited value is canonical.
- **A value contains characters that break sed.** Strategy: use the Edit tool with exact-string replace, not shell sed. Bootstrap.sh has its own escaping; /init-project should not call sed at all.

## Future placeholders (reserved, not yet wired)

These are reserved for later waves and skills; `/init-project` should ignore them if absent:

- `{{LICENSE_SPDX}}` — for a future `LICENSE` template (e.g. `MIT`, `Apache-2.0`).
- `{{AUTHOR}}` / `{{AUTHOR_EMAIL}}` — for `pyproject.toml` author block.
- `{{REPO_URL}}` — for `README.md` clone instructions.
- `{{DOMAIN_TAG}}` — for `AGENTS.md` if we later auto-tag the domain in §1.

When a new placeholder is added in a future wave, append a row to the table above, update the "Who fills what" section, and ensure the file containing the placeholder has the `<!-- HINT: -->` comment.
