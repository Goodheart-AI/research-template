---
name: reverse-engineer-codebase
description: First-touch pass on an inherited or forked research codebase. Walks a structured inventory, distills what's actually load-bearing into docs/codebase-patterns.md, and seeds docs/CONTEXT.md so future agents inherit the inferred conventions instead of re-deriving them.
when_to_use: First touch on a forked/inherited research codebase, before writing any code against it.
user-invocable: true
argument-hint: "[path to cloned reference repo OR root of current project]"
domain: core
project_types: [pipeline, within-dist]
criticality: medium
---

# Purpose
An empty repo is a huge generation space and the model is at its worst there (Mila). An inherited repo is the opposite problem: too much misleading context if you don't first work out what's live vs cruft, what's a real convention vs one file's habit, and what the data splits actually look like. This skill is the structured first-touch pass. Read the codebase, distill what's load-bearing, output a tight `docs/codebase-patterns.md`, and seed `docs/CONTEXT.md` with the domain vocabulary you inferred. **Doesn't refactor. Doesn't write code. Reports.**

# Workflow
1. Restate what's in the path: "this looks like [type of project] — repo X, fork Y, intern's repo from Z, the paper's own code, …". Confirm with the user before walking.
2. Walk the inventory in `references/what-to-extract.md`. For each section, run the listed `find` / `grep` / `wc` / `git log` commands and record findings in working memory — not in the repo yet.
3. Cross-reference with `docs/paper/paper.md` if present. Mini paper↔code anchor: what method does the paper claim? Does the code implement it? Full pass is `/anchor-paper-to-code`; here you only flag.
4. Identify the **live subset**:
   - Scripts referenced in `README` / `Makefile` / `pyproject.toml` scripts table.
   - Files touched recently (`git log --since='1 month ago' --name-only`).
   - Modules with inbound imports (`grep -r "from <mod>"`).
   - Files with no inbound imports AND no recent activity → cruft candidates.
5. Draft `docs/codebase-patterns.md`. One page. Terse. Entry points, module boundaries, config conventions, data flow, test patterns, known traps. Every claim cites `path:line` so future agents can navigate.
6. Seed `docs/CONTEXT.md`. Every domain term you saw repeatedly in the code/docs/comments goes into the glossary with a one-sentence project-specific gloss. Use the existing section structure (project terms, AI-safety-standard terms with this project's gloss).
7. Show both files. Iterate with the user until the inferred conventions match what they actually meant.
8. Commit them as their own commit: `docs: codebase-patterns from reverse-engineering [repo-name]`. This is a savegame future agents will load.

# Rules
- **Read code, don't write it.** The output of this skill is two markdown files, not a refactor.
- Cite file paths and line numbers in `docs/codebase-patterns.md`. A pattern without a citation is a guess.
- Flag specifically — these become inputs to `/golden-principles-audit`:
  - Silent fallbacks (`try/except: pass`, `except.*: return None`, `except: continue`).
  - Hardcoded model IDs (literal `claude-*`, `gpt-*`, `gemini-*`, `o1`/`o3`/`o4`, `llama-*`, `qwen-*`, `mistral-*`) outside `config/models.json`.
  - Fabricated-data smells (`synthetic_data`, `mock_response`, `fake_`, `placeholder_`, `assert True`).
  - Missing or implicit eval splits.
- The output is a one-pager. If you find yourself writing 5 pages, you're refactoring in your head — stop.
- Need **2+ instances** before something is "a pattern". A single file is a habit, not a convention.
- Reference paper anchor is a flag, not a fix. Drift goes into `docs/notes.md`, not a silent rewrite.

# Read first
- `references/what-to-extract.md` — the inventory checklist with commands.
- `references/anti-patterns.md` — what NOT to do when reverse-engineering.
- `docs/CONTEXT.md` — the file you'll be seeding (note the existing section structure).
- `docs/safety-patterns.md` — AI-safety-specific gotchas to flag during the inventory.
- `docs/paper/paper.md` if present — for the mini paper↔code anchor check.

# Anti-patterns
- **Refactoring while inventorying.** Wrong skill — that's `/spec-builder` + `/plan` after this one finishes.
- **Treating comments as ground truth without checking the code.** Comments rot first.
- **Inferring conventions from a single file.** Two instances minimum.
- **Skipping the data-split inspection.** AI-safety contamination starts there. The held-out set is almost never as held-out as the codebase claims.
- **Seeding `docs/CONTEXT.md` with generic terms** like "model", "config", "loss". Only terms with a project-specific gloss go in.
- **Promoting `docs/codebase-patterns.md` to load-bearing without the user confirming.** Inferred conventions are hypotheses until the user signs off.
