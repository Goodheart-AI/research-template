---
name: curate-template
description: Slim the .claude/skills/ and .claude/hooks/ to only what's relevant to this project's domain and type. Moves filtered entries to docs/skills-archive/ and docs/hooks-archive/ (reversible).
when_to_use: "After `/interview` surfaces project type + domain. Run once at init. Re-run if project direction shifts (e.g. pivoting from interp to evals). Restore via `/curate-template restore <name>`. Inspect via `/curate-template show`."
user-invocable: true
disable-model-invocation: true
argument-hint: "[restore <name>] | [show]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: medium
---

# Purpose
Cut the skill/hook surface down to what *this* project actually uses, so Claude Code's auto-discovery doesn't surface irrelevant skills (which pollute context and confuse routing). Curation is **archive, not delete** — every filtered item is reversibly moved to `docs/skills-archive/<name>/` or `docs/hooks-archive/<file>.py`. Use `git mv` so history follows.

# Read first
- `references/curation-rules.md` — exhaustive filter logic, edge cases (novel-R&D forces `lit` retention, etc.), and the 2x2 project-type × domain matrix showing what gets archived in each cell.
- `references/settings-edit.md` — how to safely edit `.claude/settings.json` to deregister an archived hook (Python `json` module, never regex).
- `.claude/hooks/_manifest.yaml` — the hook registry: each hook's `required` flag, `domain`, and the settings.json event it lives under (PreToolUse / PostToolUse / SessionStart / Stop).

# Modes

This skill has three modes, dispatched by the first argument:

- **(no args)** — interactive curate flow (the 9 steps below).
- **`restore <name>`** — bring `<name>` back from archive (skill or hook). Reverse of curate. Reads the manifest to know which settings.json event a hook re-registers to.
- **`show`** — print current state: which skills/hooks are active, which are archived. Read-only; no file moves.

# Workflow (default — interactive curate)

1. **Read manifests.** Parse every `.claude/skills/*/SKILL.md` frontmatter for `domain` / `project_types` / `criticality`. Parse `.claude/hooks/_manifest.yaml` for hook entries. Build two in-memory lists.

2. **Ask the user two questions.** "What project type is this — pipeline, within-dist, or novel?" and "What domain(s) — pick from {core, research-method, lit, interp, evals, governance, agency, infra}? Multiple OK." If `/interview` has already populated `docs/design_doc.md`, prefill from there and confirm.

3. **Compute archive set.** Apply the rules in `references/curation-rules.md`:
   - Skill is candidate-for-archive iff `criticality != core` AND (skill's `domain` not in user-domains OR none of skill's `project_types` matches user-project-type). With special-case overrides (novel-R&D keeps `lit`, etc.).
   - Hook is candidate-for-archive iff `required == false` AND hook's `domain` not in user-domains.

4. **Preview to user.** Show the candidate-for-archive list as a table: `name | domain | criticality | reason`. Ask: "Archive all? Keep some? Add others?" Allow manual per-item override before any file moves.

5. **Move files.** For each confirmed archive target:
   - **Skills**: `git mv .claude/skills/<name>/ docs/skills-archive/<name>/`
   - **Hooks**: `git mv .claude/hooks/<file>.py docs/hooks-archive/<file>.py` AND remove the hook's entry from `.claude/settings.json` (use the Python pattern in `references/settings-edit.md`).

6. **Update `.claude/hooks/_manifest.yaml`.** Add an `archived: true` flag (or move the entry under an `archived:` top-level key — pick one and be consistent across curate/restore). Skill archival doesn't touch a central manifest; the move itself is the source of truth.

7. **Commit.** Single commit: `chore(curate): archive <N> skills + <M> hooks for <project-type>/<domain>`. Include in the commit body the full list with reasons.

8. **Restore mode (`/curate-template restore <name>`).** Look up `<name>` in `docs/skills-archive/` or `docs/hooks-archive/`. `git mv` back to original location. For hooks: re-add the entry to `.claude/settings.json` under the correct event (PreToolUse / PostToolUse / SessionStart / Stop) per the manifest. Commit: `chore(curate): restore <name>`.

9. **Show mode (`/curate-template show`).** Print two tables: **Active** (skills under `.claude/skills/`, hooks in `.claude/settings.json`) and **Archived** (skills under `docs/skills-archive/`, hooks under `docs/hooks-archive/`). No file moves. Useful before a re-curate or when picking up a partially-curated repo.

# Failure modes to surface

- Bare `.gitkeep` in archive dir means nothing's archived yet (expected on a fresh template). Don't error.
- Settings.json malformed JSON → abort with the parse error, do not move anything (you'd orphan a hook).
- Hook file referenced in settings.json but missing on disk → log warning, skip; do not crash.
- User picks zero domains → abort with "pick at least one domain (`core` if unsure)".
