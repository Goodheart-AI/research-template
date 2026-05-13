---
name: quick-start
description: Zero-question 30-second setup. Agent picks generalist defaults (novel R&D, core domain, RESEARCH_GUARD off), writes stub design_doc + TODO, commits, prints ready summary. Escape hatch to /init-project when you have time to be grilled.
when_to_use: After ./scripts/bootstrap.sh completes AND you want to code in 30 seconds without an interview. Workshop demos. First-time template kicks. Throwaway repos. NOT for real research — use /init-project for that.
user-invocable: true
disable-model-invocation: true
domain: core
project_types: [pipeline, within-dist, novel]
criticality: core
argument-hint: "[optional: one-line pitch to seed the stub design doc]"
---

# Quick Start

The 30-second alternative to `/init-project`. Picks generalist defaults so you can start hacking immediately. When you're ready for real grilling, run `/interview` or `/init-project` to replace what this seeded.

## When to use
- Workshop demo where you can't sit through 15 min of grilling.
- Fork of an existing codebase you'll explore via `/reverse-engineer-codebase`.
- Throwaway repo for a one-off experiment.
- Template kicks — you want to commit *something* and figure out the design later.

## When NOT to use
- Real research project with a novel R&D component → `/init-project` (you need the grilling).
- You already have a design doc somewhere else → `/interview` to import it.
- You're not sure if you have time for the full grilling → start here; you can always `/init-project` later.

## Workflow (6 steps, ~30 s)

1. **Sanity-check bootstrap ran.** Read `AGENTS.md` line 1. If it still contains the literal string `{{PROJECT_NAME}}`, abort with: `run ./scripts/bootstrap.sh first`. Confirm `git log -1 --format=%s` is a bootstrap commit (subject starts with `chore: initialize`). If either check fails, stop and tell the user.

2. **Write stub `docs/design_doc.md`** (overwrite if present). Use the project name from AGENTS.md (already substituted by bootstrap) as the title. All other sections are TODO markers pointing at `/interview`. Verbatim text in `references/quick-start-defaults.md` — substitute `<PROJECT_NAME from AGENTS.md>` with the actual name parsed from AGENTS.md.

3. **Write stub `docs/TODO.md`** (overwrite if present). One initial task: "run `/interview` then `/to-roadmap`". Verbatim text in `references/quick-start-defaults.md`.

4. **Leave RESEARCH_GUARD off.** Don't export it, don't touch the env. Just mention it in the ready summary as opt-in for AFK runs.

5. **Commit.** `git add docs/design_doc.md docs/TODO.md && git commit -m "chore(quick-start): stub design doc + TODO with generalist defaults"`.

6. **Print the ready summary.** Verbatim text in `references/quick-start-defaults.md`.

If the user passed an `argument-hint` (a one-line pitch), drop it into the stub design doc as a single italic line right under the title — but still leave the Research Question section as TODO. Don't try to be clever; the whole point is that `/interview` does the real work later.

## Defaults applied
- `project_type: novel` — most cautious. `/interview` may downgrade to `within-dist` or `pipeline`.
- `domain: core` — no skills curated out. `/curate-template` can slim later.
- `RESEARCH_GUARD: off` — opt-in via `export RESEARCH_GUARD=1` when going AFK.
- No warm-start, no distill-context, no plan review. Run `/init-project` if you want any of those.

## Escape hatch
If you ran `/quick-start` and now realize the project needs real grilling, run `/init-project`. It will detect the quick-start stub (TODO markers in design_doc, one-task TODO.md), ask if you want to replace it, then run the full 10-step flow.

See `references/quick-start-defaults.md` for the exact stub text + ready summary.
