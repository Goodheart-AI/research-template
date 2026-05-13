---
name: init-project
description: One-shot setup wizard for a freshly cloned research template — runs grilling, curation, warm-start, distillation, vertical-slice roadmap, plan review, and the first real commits.
when_to_use: After `./scripts/bootstrap.sh` completes AND you want the full grilled flow (~15 min). For a 30-second zero-question setup, use `/quick-start` instead. Also use `/init-project` when picking up a partially-initialized template repo.
user-invocable: true
disable-model-invocation: true
argument-hint: "[optional: one-line project description to skip the first prompt]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: core
---

# Purpose
Walk a freshly bootstrapped research template from "placeholders substituted" to "first TDD task in front of the user" — interactively, with the user in the chat. This is the orchestrator that wires `/interview`, `/curate-template`, `/warm-start`, `/distill-context`, `/to-roadmap`, and `/review-plan` into one ordered flow. Each major step produces ONE commit, so the project's history reads as savegames the user can rewind to.

# Read first
- `references/setup-flow.md` — the detailed 10-step protocol, with example transcripts and skip conditions.
- `references/placeholder-map.md` — every `{{VAR}}` placeholder, where it lives, and who fills it.
- `AGENTS.md` (root) — the canonical agent file; init writes back into it.
- `docs/design_doc.md` — the slow-changing anchor `/interview` populates.
- `docs/project-types.md` — pipeline / within-dist / novel taxonomy you surface to the user in step 2.

# Workflow

1. **Bootstrap (auto-run if needed).** Read `AGENTS.md`. If it still contains `{{PROJECT_NAME}}` or `{{MISSION_ONE_LINE}}`, run `./scripts/bootstrap.sh` yourself via Bash — interactively ask the user for name/slug/mission/description as the script's prompts arise, then pass them through. The user invoked this skill specifically so they don't have to context-switch to a terminal. If `git log` already has the initial commit, skip to step 2.

2. **Run `/interview` inline** (NOT as a subagent — the user wants to chat). Surfaces project type (pipeline / within-dist / novel), domain (interp / evals / governance / agency / generic), and management surface (TODO.md / Linear / GitHub Issues). Output: drafted `docs/design_doc.md` and `docs/roadmap.md`, committed as two commits.

3. **Run `/curate-template`.** Now that domain + project_type are known, slim the skill library and hook set to what this project actually needs. Reversible via `/curate-template restore`. Skip if <3 archival candidates.

4. **Substitute remaining placeholders.** Fill `{{RESEARCH_QUESTION}}` and `{{PROJECT_TYPE}}` in `docs/design_doc.md` (and `{{PAPER_TITLE_PLACEHOLDER}}` / `{{CLAIMS_PLACEHOLDER}}` in `docs/paper/paper.md` if wired) from interview answers. Commit: `docs: substitute interview placeholders`.

5. **Offer warm-start.** Ask: "Are there 1–3 existing codebases I should clone into `references/`?" If yes → `/warm-start <urls>`. If no → write `references/_no-prior-art.md` and a dated `docs/notes.md` entry.

6. **Offer context distillation.** Ask: "Do you have a pile of papers, threads, or notes I should turn into a prior-art memo?" If yes → `/distill-context`. If no → skip silently.

7. **Run `/to-roadmap`.** Convert `docs/design_doc.md` into a vertical-slice TDD plan: `docs/roadmap.md` (updated) and `docs/TODO.md` (Vertical 0, 1, 2…), or Linear/GitHub Issues if the user picked that management surface in step 2. Commit: `plan: vertical-slice roadmap + TODO`.

8. **Run `/review-plan`.** Second-model principles check on the roadmap + design_doc. If `NEEDS_REVISION`, surface the findings and iterate with the user (≤2 rounds). Commit: `review: plan principles check (<status>)`.

9. **Final AGENTS.md pass.** Re-read AGENTS.md, confirm §1–§3 are full and §References is populated. Tighten wording if a section reads stale. Commit: `docs(agents): final init pass`.

10. **Print "ready" summary, then chain into `/derisk`.** What was set up (bullets), what was curated, the 3-line dogfood TODO: "commit 1 = first experiment, commit 2 = first verification, commit 3 = handoff." Then **immediately invoke `/derisk`** with the top uncertainty from the interview as its argument (unless the user explicitly says "stop here"). The whole point of the 5-skill workflow is that the user types `/init-project` once and the agent walks them through the rest — don't dump them back at a blank prompt asking "what's next?".

# Next step
After printing the ready summary, invoke `/derisk` automatically. The user picked the 5-skill workflow; respect it. They can interrupt if they want a break.

# Rules
- Interactive: the user is in the chat. Don't fan out subagents for `/interview` — they want to be grilled directly.
- Each major step produces ONE commit. Commit messages are templated; see `references/setup-flow.md`.
- If a step is skipped, say so and why; don't silently bypass.
- Tone: research-flavored, not generic. Echo the principles (fail loudly, MVE, vertical slices, project type gates everything) without lecturing.
- Never run `bun test`, `pytest`, or any test suite during init. The template is empty; tests would either fail or pass meaninglessly.
- `/to-roadmap` and `/review-plan` are referenced by name — those skills land in parallel waves.

# Anti-patterns
- Running `/interview` as a subagent — destroys the chat experience.
- Drafting design_doc before all interview questions are answered (the model fills gaps with fiction).
- Skipping `/review-plan` because "the plan looks fine" — the whole point is a different model catches what this one missed.
- Curating skills before knowing domain/project_type — you'd archive things you actually need.
- Telling the user "looks great" at step 10 without actually verifying the artifacts.
