# {{PROJECT_NAME}}
<!-- HINT: {{PROJECT_NAME}} filled by scripts/bootstrap.sh from --name flag (human-readable project title). -->


> **Research mode, not production mode.** This is a *research codebase*: optimize for reproducibility and clarity over extensibility and cleverness. No API-stability, legacy-path, or scalability concerns unless explicitly asked. (In Seed terms, this is an *Intent Spec*.) The operating method is `docs/research-workflow.md`: **De-risk → Specify → Implement → Verify**. Read it before experiment work.
>
> AGENTS.md is a **map, not a manual** — keep it ≤100 lines. Detail lives in `docs/` and `.claude/skills/`. When a rule turns out to be load-bearing, add it here; when a *workflow* turns out to be, update the relevant skill (the ratchet — it applies to skills too).
>
> This is the cross-tool agent file (works with Claude Code, Codex, Cursor, etc.). Claude Code's `CLAUDE.md` imports this file via `@AGENTS.md`; anything Claude-specific goes there, not here.

## 1. Mission
<!-- HINT: {{MISSION_ONE_LINE}} filled by scripts/bootstrap.sh from --mission flag (≤120 chars; the scientific goal, one sentence). -->
{{MISSION_ONE_LINE}}

## 2. References
<!-- HINT: Populated by /warm-start (clones reference repos into references/ and appends bullets here). Edit by hand if not using /warm-start. Warm-start, don't build from scratch — an empty repo is a huge generation space; a forked one constrains the agent toward something that works. -->
- AI-safety evals: `inspect_ai` (https://github.com/UKGovernmentBEIS/inspect_ai) — the AISI eval framework.
- Mech interp: `TransformerLens` (https://github.com/TransformerLensOrg/TransformerLens).
- Anthropic cookbook (general agent patterns): https://github.com/anthropics/anthropic-cookbook.
- METR task standard (autonomy evals): https://github.com/METR/task-standard.
- Project-specific reference: clone into `references/<name>/` and name it here (or let `/warm-start` populate).

## 3. Success criteria
<!-- HINT: Populated by /interview during /init-project. Edit by hand if not using the interview flow. -->
<!-- /interview populates this section -->

## 4. Validation commands
```bash
./scripts/verify.sh          # fast: ruff format + lint + pytest
./scripts/verify.sh --full   # full: routes through the coordinator
uv run pytest -q tests/      # scoped: one test file
```

## 5. Progress memory
- `docs/progress.md` — completed tasks, **failed approaches and WHY they failed**, accuracy tables, known limitations. A new session reads this first; failed approaches stop the agent retrying dead ends.
- `CHANGELOG.md` — persistent memory for long-running (multi-hour) runs; update as the run progresses.
- `docs/notes.md` — discoveries, gotchas, library/hardware quirks, reference-impl findings; periodically compacted (keep only what isn't yet in the code as a comment).
- Artifact hierarchy, slow → fast changing: `docs/paper/paper.md` & `docs/design_doc.md` (anchors) → `docs/roadmap.md` → `docs/TODO.md` → `docs/plan.md` (per-TODO, created by `/plan`; not a template file) → `docs/notes.md` / `docs/handoff.md` (per-TODO) → the code. Use git like savegames: each TODO = one commit with a detailed message; `git log` / `git bisect` to find "when did this metric change?". Working prompt when a metric regresses: *"Metrics for this experiment shifted in the past N days. My theories are X, Y, Z. Walk the git history (commit messages + diffs) and tell me when these changes were made so we can diagnose what produced the result."* Converges in ~20 min on what would otherwise be a day of solo bisection.

## 6. Allowed autonomy
The agent may freely: run scoped tests and lints; create files in `experiments/`; vibe-code *disposable* de-risk experiments (the code doesn't matter, only the result); edit code under a clear spec + verification; search papers and references; format and clean up code; commit each TODO separately.

## 7. High-risk areas (ask first)
- Changing experimental methodology or evaluation logic.
- Adding new dependencies; modifying data-preprocessing pipelines.
- Architectural decisions that are hard to reverse.
- Repo-wide commands (`supervisor_lite.py` enforces this); destructive git/filesystem commands (`pre_bash_block_destructive.py` blocks the worst).
- Editing `docs/CONTEXT.md` glossary or `docs/adr/` decision records without explicit ask — these are the load-bearing language of the project; changes should go through `/grill-with-docs` → `/adr-write`.

## 8. Style rules
- `uv` for all Python — no raw pip / poetry / conda.
- Resolve models via `config/models.json` aliases — **never hardcode provider IDs or `import anthropic` / `import openai`** (`enforce_model_aliases.py` blocks it).
- **Fail loudly. No silent fallbacks.** No `try/except: pass`, no graceful degradation, no synthetic-data-when-blocked. Surface the error with rich logging — the logs feed the next debug loop. (A silent fallback is a reward-hacking move: it makes the test pass while the real path never runs.)
- Reproducibility & clarity > clever design & efficiency. Simple over clever. Comments explain WHY, not WHAT. Don't delete an existing comment unless the logic changed and the comment is now wrong.
- Keep diffs small and reviewable. Each TODO in `docs/TODO.md` = one commit.
- Align work with `docs/design_doc.md` and `docs/paper/paper.md`. If your work would deviate from them, surface the deviation before proceeding.
- Use a *different* agent to plan vs to implement (don't pollute the implementation context with the planning conversation).
- Reviewer ≠ implementer by default. When `/review` or `/verify` fires, `config/models.json:anti_cheat_routing` selects a different model family from the one that wrote the code. The `auto_route_review.py` hook injects this routing recommendation on every review/verify prompt. Don't override without recording an ADR.
- **Correct through the chat, not by editing the file yourself.** If you spot a bug in the agent's output, tell the agent — give the exact desired change in the conversation. Direct file edits leave the agent's context believing the old version exists, and the next prompt against that file reasons over a stale mental model and produces strange behaviour. Narrow exception: when you are explicitly closing the session and moving on.
- **Destructive ops emit an inspectable script.** Migrations, mass deletes, schema changes, large filesystem manipulations — the agent writes a `.sh` or `.py` file to disk and stops. You read the script, optionally `/cross-verify` it with a second family, and only then execute. Working memory mutates between turns; disk is static and reviewable. (Pairs with `pre_bash_block_destructive.py` — the blocker is the floor, the emitted-script pattern is the ceiling.)
- **Plan two passes when the shape is unclear.** A rough working pass teaches you the right abstraction in a way upfront design cannot; then the second pass writes the version you keep. Often cheaper than fighting for one-shot. The throwaway slice still earns its keep — it points the spec at the right thing.

## 9. Common traps
<!-- Add your project's known gotchas here over time — this section grows. -->
- Claiming "verified" without running the verification step.
- Building infrastructure before understanding the problem (the cheapest de-risking experiment comes first).
- Accepting a surprising result without checking for bugs — it's probably a bug in code, data, hardware, or the reference implementation, not a discovery (the 80% Bug Rule). Excitement is evidence of bullshit.
- Adjusting parameters to match expected outputs instead of finding the actual error.
- The agent that wrote the code also "verifying" it (separate the two — avoids test-cheating).
- Giant rewrites when a small patch is enough; gambling on "one more prompt" instead of stepping back to plan; hiding uncertainty in confident language.
- Terminology drift — a plan or doc uses a `docs/CONTEXT.md` term to mean something subtly different than the glossary says (`/grill-with-docs` catches this; a recurring drift is a `/golden-principles-audit` finding).
- Horizontal-phase plans ("first data, then model, then eval") instead of vertical slices ending in an end-to-end working pipeline. The seams only show up at the end. `/plan` rejects this shape; `/spec-builder`'s plan section enforces vertical slices.
- Fake tests written after the code: tautology assertions (`assert result is not None`), mocks of the thing under test, hardcoded expectations matching the implementation's own output. Test-first per slice via `/tdd-loop` (different agent writes the failing test before any code) prevents this; see `docs/safety-patterns.md` "Fake tests" section.
- **One bad prompt, one hundred bad lines.** Contamination compounds: future agents read the bad code as canon and extend it. Cleanup gets expensive fast. Catch the bad instruction up front (`/review-plan`, `/grill-with-docs`) rather than in cleanup. The compliance data is on your side — strict AGENTS.md takes mistake rate from ~41% (no rules) to ~3% (12 rules); the cost of writing the rule is nothing compared to the cleanup it prevents.

## Pointers (file structure as memory)
- State contract: `WORKFLOW.md` (transitions, artifacts, anti-cheat per state). The orchestrator: `/research-rhythm`.
- New project? `/interview`. Forking an existing codebase? `/reverse-engineer-codebase` → `docs/codebase-patterns.md` + seeds `docs/CONTEXT.md`.
- De-risk → `/derisk`. Spec → `/spec-builder` (run `/grill-with-docs` first if anchors are mature). Plan → `/plan` (vertical slices only).
- Per-slice loop → `/tdd-loop` (test-writer agent writes failing test → implementer turns it green → reviewer revert-and-checks). Anti-cheat across three families.
- Review → `/review` (anti-cheat: different family). Verify → `/verify` (or `/cross-verify` for critical claims; council of 3 families). Anchor paper to code → `/anchor-paper-to-code`.
- Load-bearing decision → `/adr-write` → `docs/adr/NNNN-*.md`. Lit review → `/literature-review`.
- Periodic drift sweep → `/golden-principles-audit` (reports to `docs/agent-learnings/`). Build your own skill → `/skill-creator` (+ `docs/agent-skills-guide.md`).
- Roles: `docs/agent-roles.md`. Glossary: `docs/CONTEXT.md`. ADR log: `docs/adr/`. AI-safety patterns: `docs/safety-patterns.md`. Routing: `config/models.json` (single source of truth for model IDs).
- Method: `docs/research-workflow.md`. Tool choice: `docs/tool-decision-framework.md`. Project types: `docs/project-types.md`. Code conventions: `docs/style-guide.md`. Multi-agent coordination: `scripts/coordinator.py`. Critical paths: `config/critical_paths.json`.

## Context engineering
Agents work best at 100–300K tokens; AGENTS.md ~100 lines is part of that budget. Restart chats below ~40% context; compact with an explicit hint when you must; keep errors in context (they teach the model); don't few-shot yourself into a rut with repetitive examples.

## When blocked
Ask for the smallest missing piece of context. Propose 2–3 paths with tradeoffs. Recommend the cheapest experiment to resolve the uncertainty.
