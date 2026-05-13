# Agent Skills Guide

Skills are reusable workflows in `.claude/skills/<name>/SKILL.md`. This repo ships several (`interview`, `experiment`, `derisk`, `literature-review`, `spec-builder`, `plan`, `review`, `verify`). This doc is for when you want to add your own. The workshop's "build your own skill" exercise runs via `/skill-creator`.

## When to make a new skill: the 2× rule
Make a skill the **second time** you write the same prompt scaffold by hand. Once is a one-off. Twice is a pattern — and the third, fourth, fifth time should be one command, not a re-typed wall of context. (This is the ratchet, applied to skills: hit a workflow twice → encode it.)

Don't make a skill for: generic advice ("be careful", "write tests"), one-shot tasks, or anything that's really just a doc. Skills encode *workflows* — a sequence of steps with a clear trigger and output.

## Progressive disclosure
- `SKILL.md` stays **thin**: frontmatter (name, description, trigger), then the minimal procedure. This is what loads into context every time the skill triggers — keep it small for the same reason `CLAUDE.md` is small (context rot; 100–300K token sweet spot).
- Put depth in **supporting files** next to it (`reference.md`, `template.md`, examples) and point to them from `SKILL.md`. They load only when needed. See `.claude/skills/experiment/hypothesis-template.md` for the pattern in this repo.

## Useful mechanics
- **`context: fork`** in the frontmatter runs the skill in a forked context — the skill's work doesn't pollute the parent session. Use it for skills that read a lot of files or generate intermediate noise (codebase search, doc generation from a diff).
- **Dynamic `!`-injection**: a line like `` !`git log --oneline -10` `` in `SKILL.md` injects that command's output at invocation time. Good for skills that need fresh repo state (recent commits, current branch, test status) without the agent running the command manually.

## Philosophy: small, composable, hackable
A skill should be small enough to read in a minute, composable with other skills (one does planning, one does review — chain them), and hackable — a researcher clones this repo and edits `SKILL.md` to fit their lab. Don't build a monolith; build a tool. If a skill is growing a manual, split it.

## Manifest fields (`domain`, `project_types`, `criticality`)

Every SKILL.md frontmatter now carries three tags used by `/curate-template` and `/init-project` for filtering.

- `domain`: one of `core` | `research-method` | `lit` | `interp` | `evals` | `governance` | `agency` | `infra`. Reserve `interp` / `evals` / `governance` / `agency` for future domain-specific skill packs.
- `project_types`: list, any subset of `pipeline` | `within-dist` | `novel`. See `docs/project-types.md` for the taxonomy.
- `criticality`: one of `core` | `high` | `medium` | `low`. `core` skills never get archived by `/curate-template`.

`/skill-creator` prompts you for all three when scaffolding a new skill. Defaults if you skip: `research-method`, `[pipeline, within-dist, novel]`, `medium`.

Hooks use a central `.claude/hooks/_manifest.yaml` (code files don't carry frontmatter naturally). Each hook entry has `required: bool`, `domain: <tag>`, `description: <one-liner>`.

## Reference
Claude Code's skills documentation: <https://docs.claude.com/en/docs/claude-code/skills> — frontmatter fields, discovery, invocation. `/skill-creator` scaffolds a new one interactively.

## Chaining and the rhythm

Skills compose into the rhythm in `WORKFLOW.md`. The right mental model is Pocock's TDD pattern: a top-level skill (`/research-rhythm`) orchestrates lower-level skills, the same way "red-green-refactor" organizes individual test, code, and refactor moves. The orchestrator's job is *state transition*: read the current state from the artifacts on disk (is there a `hypothesis.md` yet? has `/review` run?), pick the next skill, and route. It is not a workflow engine — it's a thin router over a state machine you can read in `WORKFLOW.md`.

**No registry.** Per the Pocock convention, skills are discovered by scanning `.claude/skills/<name>/SKILL.md`. Reference docs are sibling `.md` files in the skill directory (`derisk/references/`, `experiment/hypothesis-template.md`). There is no central index — `find .claude/skills -name SKILL.md` is the index. Don't build a registry; it'll rot.

**The 2× rule, restated.** First time you type a prompt scaffold: do it by hand. Second time: encode it as a skill. Third time: it should already be one command. The corollary: when you find yourself editing a skill to handle a *new* case, that's a sign to split, not extend. A 400-line `SKILL.md` is a manual; a 60-line one is a tool.

**Skill chaining patterns in this template.**
- `/interview` → `/derisk` → `/spec-builder` → `/plan` → `/review` → (implementation) → `/verify` → `/handoff`.
- `/reverse-engineer-codebase` (for forks) → `/grill-with-docs` (against the inferred patterns) → `/spec-builder`.
- Deviation from anchors → `/adr-write` → continue.
- Critical claim → `/cross-verify` (council of 3 families).
- Paper drift → `/anchor-paper-to-code`.
- Periodic → `/golden-principles-audit` → opens TODOs for findings.

If the existing chain doesn't fit your situation, write a new skill via `/skill-creator`. The 2× rule says: if you re-type the same scaffold twice, encode it.
