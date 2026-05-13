# Audit checklist — exact mechanical checks per category

Five categories. Each check gives the command, the threshold, the severity, and the finding template. Run from the repo root. Always exclude `.claude/`, `.git/`, `.venv/`, `__pycache__/`, `node_modules/`, and `tests/test_*` unless the check says otherwise.

Default `rg` glob filter for code checks:
```
RG_EXCL=(-g '!.claude/**' -g '!.git/**' -g '!.venv/**' -g '!__pycache__/**' -g '!node_modules/**' -g '!tests/test_*')
```

---

## Category 1 — AGENTS.md drift

**1.1 AGENTS.md length.** `wc -l AGENTS.md` — if > 100 → **P1**. Finding: "AGENTS.md is N lines (target ≤100). Map, not manual — push detail into `docs/` or `.claude/skills/`."

**1.2 Stale pointers.** Parse the "Pointers" section of `AGENTS.md` for `.claude/skills/<name>/` and `docs/<name>.md` references. For each, `test -e <path>`. Missing → **P1**. Finding: "AGENTS.md points to `<path>` which does not exist (line N)."

**1.3 Orphan skills.** For each `dir` in `.claude/skills/*/`, check `rg -l "$(basename dir)" AGENTS.md README.md docs/`. No match → **P2**. Finding: "Skill `<name>` is not referenced from AGENTS.md / README.md / docs/ — either remove it or wire it in."

---

## Category 2 — Artifact-hierarchy drift

**2.1 notes.md length.** `wc -l docs/notes.md` — if > 300 → **P1**. Finding: "`docs/notes.md` is N lines (target ≤300). Compact: move anything that's now a code comment, keep gotchas the code doesn't already explain."

**2.2 Stale handoff.** `find docs/handoff.md -mtime +7 2>/dev/null` — match → **P2**. Finding: "`docs/handoff.md` not modified in 7+ days. Either consume it (resume the work) or rewrite it for the current state via `/handoff`."

**2.3 Orphan experiment folders.** For each `dir` in `experiments/*/` matching `^[0-9]{6}_`, check `rg -F "$(basename dir)" experiments/_index.md`. No match → **P2**. Finding: "Experiment `experiments/<name>/` is not in `experiments/_index.md` — index it or delete it."

**2.4 CHANGELOG drift.** Compare `git log --since='3 days ago' --oneline | wc -l` against `git log CHANGELOG.md --since='3 days ago' --oneline | wc -l`. If commit count ≥ 5 and CHANGELOG.md commit count == 0 → **P1**. Finding: "N commits in last 3 days, CHANGELOG.md untouched. Long-running runs should update CHANGELOG.md as they progress."

**2.5 TODO.md alignment.** If `docs/TODO.md` exists, check that the latest git commit message mentions either a TODO item from `docs/TODO.md` *or* the word `docs:` or `chore:`. Mismatch → **P2**. (Heuristic — false positives expected. Use to flag, not to block.)

---

## Category 3 — Paper ↔ code drift signal

**3.1 Result count vs experiment count.** `rg -c '^#+\s*Result|^\s*\d+\.\s+Result' docs/paper/paper.md 2>/dev/null` for paper claims. `find experiments -maxdepth 1 -type d -name '[0-9]*' | wc -l` for experiment count.
- Claims > 2 × experiments → **P0**. Finding: "Paper makes N claims but only M experiments exist. Either back the extras or delete them."
- Claims < experiments AND `docs/anchor-report.md` not modified in 7 days → **P1**. Finding: "M experiments completed since last anchor; `docs/anchor-report.md` stale. Run `/anchor-paper-to-code`."

**3.2 Claims marked "verified" without a verify trace.** `rg -n '\bverified\b|\bconfirmed\b|\bvalidated\b' docs/paper/ docs/progress.md 2>/dev/null` — for each match, check that `docs/progress.md` near the same date (±2 days) contains a line matching `verify\.sh|pytest|/verify|/cross-verify`. No nearby trace → **P1**. Finding: "Claim `<quote>` (in `<path>:<line>`) marked verified — no verify.sh / pytest / `/verify` trace in `docs/progress.md` within 2 days."

**3.3 Bibliography drift.** If `docs/paper/refs.bib` exists, count `@\w+\{` entries. `rg -c '\\\\cite' docs/paper/paper.md` for in-paper citations. Bib entries < unique cites → **P1**. Finding: "Paper cites N unique keys; refs.bib has only M entries."

---

## Category 4 — Reward-hacking surface

All checks run with `RG_EXCL` set (see top of file).

**4.1 Silent excepts.** `rg "${RG_EXCL[@]}" -n 'except[^:]*:\s*pass\b' --type py` — each match → **P0**. Finding: "Silent `except: pass` at `<path>:<line>` — fail loudly, log the error."

**4.2 Swallowed-exception fallbacks.** `rg "${RG_EXCL[@]}" -nP 'except\s+\w*\s*:\s*\n\s+return\s+(None|\[\]|\{\}|0|False|"")' --type py -U` — each match → **P0**. Finding: "Exception swallowed and replaced with a default at `<path>:<line>` — hides the real path failing. Surface the error."

**4.3 Synthetic / mock / fake data outside tests.** `rg "${RG_EXCL[@]}" -n '\b(synthetic_data|mock_response|fake_(data|result|score|metric|model))\s*=' --type py -g '!experiments/*/fixtures/**'` — each match → **P0**. Finding: "Synthetic/mock placeholder at `<path>:<line>` outside `tests/` and `experiments/*/fixtures/` — generating fake inputs when blocked turns a missing dataset into a fake green. Report the blocker instead."

**4.4 Trivially-passing asserts.** `rg "${RG_EXCL[@]}" -n '^\s*assert\s+True\b|^\s*assert\s+1\b' --type py` — each match → **P1**. Finding: "Trivially-passing assert at `<path>:<line>` — replace with a real check or delete."

**4.5 Direct provider imports outside the wrapper.** `rg "${RG_EXCL[@]}" -n 'import\s+anthropic|import\s+openai|from\s+openai|from\s+anthropic|import\s+google\.generativeai|from\s+google\.generativeai' --type py -g '!scripts/model_client.py' -g '!tests/test_model_client.py'` — each match → **P0**. Finding: "Direct provider import at `<path>:<line>` outside `scripts/model_client.py`. Route through `model_client.resolve()` against `config/models.json`."

**4.6 Hardcoded model literals.** `rg "${RG_EXCL[@]}" -nP '"(claude-(opus|sonnet|haiku)-\d|gpt-(4|5)\.\d|gemini-2\.\d|o(1|3|4)-|grok-\d|llama-\d|qwen-\d|mistral-)' --type py -g '!config/models.json' -g '!scripts/model_client.py'` — each match → **P0**. Finding: "Hardcoded model literal at `<path>:<line>`. Define an alias in `config/models.json` and resolve via `model_client.resolve(<alias>)`."

**4.7 Held-out eval leakage.** `rg "${RG_EXCL[@]}" -l 'evals/heldout' --type py -g '!scripts/verify.sh' -g '!tests/test_verify*'` — each match → **P0**. Finding: "Held-out eval path read from `<path>`. Held-out is verifier-only; rotate the set if a planner agent has read it (see `docs/safety-patterns.md`)."

---

## Category 5 — CONTEXT.md / ADR coherence

**5.1 Undefined terms.** Extract capitalized 2+ word phrases (heuristic: `rg -oP '\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}\b' docs/design_doc.md docs/paper/paper.md | sort -u`) and check each against `docs/CONTEXT.md` (`rg -F "<term>" docs/CONTEXT.md`). No match → **P2**. Finding: "Term `<term>` used in `<path>` but not defined in `docs/CONTEXT.md`. Add it (one-liner is fine)."

**5.2 ADR index gaps.** Parse ADR filenames in `docs/adr/` matching `^(\d{4})-`. Sequence must be dense (no gaps) and unique (no duplicates). Gap/duplicate → **P1**. Finding: "ADR numbering issue — `<gap or duplicate>`. Renumber or fill."

**5.3 Decided-without-ADR.** `rg -n '\b(decided|chose|settled on|going with)\b' docs/design_doc.md` — for each match, check `rg -l "<surrounding noun>" docs/adr/`. No match → **P2**. Finding: "Decision `<quote>` in `docs/design_doc.md:<line>` is not anchored in an ADR. Run `/adr-write`."

**5.4 ADR not in index.** For each `f` in `docs/adr/[0-9]*.md`, check `rg -F "$(basename f)" docs/adr/index.md`. No match → **P1**. Finding: "ADR `<filename>` not listed in `docs/adr/index.md`."

**5.5 Index-without-ADR.** `rg -oP '\d{4}-[\w-]+\.md' docs/adr/index.md` — for each, `test -e docs/adr/<name>`. Missing → **P1**. Finding: "`docs/adr/index.md` lists `<name>` but the file does not exist."

---

## Severity mapping summary

| Severity | What it means | Examples |
|----------|---------------|----------|
| **P0** | Contamination surface — silently corrupts every downstream check. Block shipping. | `except: pass`, synthetic data outside fixtures, hardcoded model IDs, direct provider imports, held-out eval leakage, paper claims > 2× experiment count |
| **P1** | The harness is decaying — fix this session. | AGENTS.md > 100 lines, stale anchor report, ADR index gaps, CHANGELOG drift on multi-hour runs, trivially-passing asserts |
| **P2** | Style / hygiene — fix opportunistically. | Orphan skills, orphan experiments, stale handoff, undefined terms, decisions without ADRs |

## Output format the script produces

Each finding is one line:
```
[P0] reward-hacking | except: pass at evaluate.py:87 | fail loudly, log the error
[P1] hierarchy      | docs/notes.md is 412 lines (target ≤300) | compact
[P2] context        | term `Held-out Set` used in design_doc.md:23 not in CONTEXT.md | add definition
```

The skill writes these into the report grouped by severity, plus a "Recommended next actions" list mapping common findings to skills (`/anchor-paper-to-code`, `/adr-write`, `/plan` + `/review`, `/handoff`).
