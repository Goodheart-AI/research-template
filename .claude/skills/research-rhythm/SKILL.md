---
name: research-rhythm
description: The orchestrator. Detects the current state of the research project from repo signals (git log, presence of `docs/design_doc.md`, `docs/hypothesis.md`, `docs/handoff.md`, `experiments/_index.md` mtime), classifies which of 11 states you're in, and routes you to the next skill with the exact command and the anti-cheat invariant for that transition. Pocock-style: orchestration via rhythm, not via routing magic.
when_to_use: You're lost — you don't know what skill is next. Or you're opening a fresh session and want to know where you are. Triggers on "where am I", "what's next", "what skill", "I'm stuck", "orient me", "next step".
user-invocable: true
argument-hint: "[optional: --new | --inherited | --status]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Skills compose into a rhythm; the rhythm *is* the state machine in `docs/research-workflow.md`. This skill is a thin router over that state machine: read the project state from the repo (not from the conversation), identify where you are, hand back the next skill with the exact command. Pocock's TDD skill orchestrates red/green/refactor; this is the rhythm that orchestrates `/interview` → `/reverse-engineer-codebase` → `/derisk` → `/spec-builder` → `/plan` → implement → `/review` → `/verify` → `/cross-verify` → `/anchor-paper-to-code` → `/handoff` → `/golden-principles-audit`.

# Workflow
1. Read repo signals — live, not from memory. Use shell:
   - `test -e docs/design_doc.md && wc -l docs/design_doc.md` — does the design doc exist and have a non-template body?
   - `test -e docs/codebase-patterns.md` — forked-project signal (output of `/reverse-engineer-codebase`).
   - `git log -1 --format=%s` and `git log --oneline -10` — what's the recent commit shape?
   - `ls experiments/ 2>/dev/null | tail -5` — any active runs?
   - `test -e docs/handoff.md && find docs/handoff.md -mtime -7` — fresh handoff to pick up?
   - `git status --porcelain` and `git diff --stat` — uncommitted work?
   - `test -e docs/hypothesis.md` — has the hypothesis been pinned down?
   - `test -e docs/spec.md` or `ls docs/specs/ 2>/dev/null` — spec written?
   - `test -e docs/plan.md` — per-TODO plan exists?
   - `test -e docs/paper/paper.md && find docs/anchor-report.md -mtime +7 2>/dev/null` — paper-code drift candidate?
   - `find docs/agent-learnings/ -name '*golden-principles-audit*' -mtime -7 2>/dev/null` — recent audit on file?
2. Classify the current state using `references/rhythm-stages.md`. If multiple states fit, pick the most-blocking one in this priority order: **handoff > cross-verify > review > verify > anchor > audit > plan > spec > derisk > inherited > new**. (You can't review what isn't implemented, can't verify what isn't reviewed, can't anchor what isn't verified, can't hand off what isn't anchored.)
3. Print the routing message — five fields, terse:
   - **Current state:** `<state-name>`
   - **Evidence:** the exact signals (file paths + mtimes / commit subjects / line counts) that classified you here.
   - **Next skill:** `/<skill>`
   - **Exact command:** the literal line the user types.
   - **Anti-cheat invariant:** which family-diversity rule applies (planner ≠ implementer? reviewer ≠ implementer? cross-verify council fans out across families? — see `references/rhythm-stages.md`).
4. **Do not invoke the next skill.** Print the command, let the user invoke. This skill routes; it doesn't perform.

# Rules
- This skill **routes**. It does not perform. Even if the next skill is `/handoff` and you have all the context — print the command, stop.
- Always cite signals (`path:mtime` or `commit-sha:subject` or `path:line-count`). A routing decision without evidence is a guess.
- Always state the anti-cheat invariant for the transition. It's the load-bearing part of the rhythm — skip it and the council collapses into echo.
- If multiple states fit, pick the most-blocking one (priority order in step 2). Don't route to `/derisk` if there's an open `/handoff`.
- If implementation is in progress but uncommitted, **do not route to a new skill**. Output: "Commit your in-flight work first (`git add -p && git commit`), then re-run `/research-rhythm`." Uncommitted work is invisible to the next agent.
- Infer state from the **repo**, not the conversation. The repo is the source of truth that survives `/clear` and compaction.
- Re-running `/research-rhythm` on the same state will give the same answer. State changes via skill invocations (`/plan`, `/review`, `/verify`, etc.), not via re-routing.

# Read first
- `references/rhythm-stages.md` — the full 11-state machine with signals, next skills, exact commands, anti-cheat invariants, and stage-specific traps.
- `docs/research-workflow.md` — the method (De-risk → Specify → Implement → Verify) and the artifact hierarchy.
- `docs/project-types.md` — pipeline-automation vs within-distribution vs novel-R&D; novel-R&D states get more grilling.
- `AGENTS.md` Section 8 ("use a different agent to plan vs to implement") — the canonical statement of the family-diversity invariant.

# Anti-patterns
- **Routing without evidence.** "You should run `/verify` next" with no `git log` / file mtime / line count is unfalsifiable. Cite signals.
- **Skipping anti-cheat invariants.** They're not decoration. A spec written and implemented by the same model family is half-checked at best.
- **Running the next skill yourself.** Print the command. The user invokes.
- **Inferring state from conversation history.** Conversation gets compacted and lost; the repo doesn't. Always read fresh signals.
- **Routing to `/spec-builder` when an open `/handoff` is fresher than 24 hours.** Pick up the handoff first.
- **Re-running `/research-rhythm` after a no-op turn hoping for a different answer.** State changes via *other* skill invocations.
- **Treating the rhythm as linear.** It isn't — you'll cycle through review/verify/anchor multiple times per TODO; you'll hit audit on a weekly cadence regardless of where you are.
