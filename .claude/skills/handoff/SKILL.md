---
name: handoff
description: Write docs/handoff.md at the end of a TODO so a fresh agent (or you, after a context reset) resumes cold without re-deriving anything.
when_to_use: At the end of a TODO item, before /clear or /compact, when a long run is about to stop, or when handing the project to a collaborator.
user-invocable: true
argument-hint: "[what the next session should focus on]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: medium
---

# handoff

Durable state survives a `/clear` or a compaction; conversational state ("I'll remember this") does not. Write it down.

Fill `docs/handoff.md` (the template is already there) from the current state:

1. **Status** — which TODO this is, % done, what phase (de-risk / specify / implement / verify).
2. **Completed work** — what landed, with file paths and commit hashes (`git log --oneline -10`).
3. **Current step** — what's in progress *right now*, exactly where you stopped.
4. **Blockers** — anything unresolved that needs a decision; for each, the cheapest experiment to resolve it.
5. **Files modified** — `git diff --stat main..HEAD`, plus uncommitted changes (`git status --porcelain`).
6. **Resume instructions** — literally: "read `docs/progress.md`, read this file, skip the completed steps, continue from Current step."
7. **Failed approaches** — copy anything you learned this session into `docs/notes.md` and into the "Failed approaches — don't retry" section of `docs/TODO.md`, so the next agent doesn't repeat them.
8. **CHANGELOG entry** — after writing `docs/handoff.md`, append a one-line entry to `CHANGELOG.md`:
   `- YYYY-MM-DD: <TODO-ref> — <one-line summary>. Files: <key paths>. Commit: <sha>.`
   The CHANGELOG is the persistent cross-session memory; a handoff that doesn't update it is invisible to next session's context-load hook.

Then commit `docs/handoff.md` (plus the updated `docs/notes.md` / `docs/TODO.md` / `CHANGELOG.md`) as the closing commit of this TODO.

# Anti-patterns
- Duplicating what's already in `docs/progress.md`, `CHANGELOG.md`, or the design doc — reference them by path instead.
- Vague resume instructions ("continue the work"). Point at the exact next file and the exact next step.
- Forgetting the failed approaches. The whole point of a handoff is that the next agent doesn't burn a session re-discovering a dead end.
- If the next session is a *different kind* of work (implement → write-up), say so and name the relevant skill (`/anchor-paper-to-code`, `/verify`, `/literature-review`).

# Terminal — and how the next session resumes
This is the last step in the 5-skill workflow (`/init-project → /derisk → /tdd-loop → /verify → /handoff`). Do NOT chain into another skill. The next session inherits the context automatically:

- `session_start_load_context.sh` (a SessionStart hook) reads `docs/progress.md` + `CHANGELOG.md` at the top of every new Claude Code session in this repo.
- The new session's first turn arrives with the failed-approaches list, the current vertical, the current TODO marked `current`, and the resume instructions you just wrote into `docs/handoff.md`.
- The user's first command next time should typically be `/tdd-loop` (continue the current slice) or `/research-rhythm` (if they want the agent to confirm where the project is). They don't need to re-`/init-project` — that's one-shot.

Your job in this skill is to make that next-session pickup boring: every load-bearing decision should already be written down so the new agent doesn't have to guess.
