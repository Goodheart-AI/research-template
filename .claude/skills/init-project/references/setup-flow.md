# /init-project — the 10-step protocol

Each step below: **what it does**, **example transcript**, **artifacts**, **skip conditions**, **failure modes**.

The step order is deliberate: `/interview` first (so we know domain + project_type + management surface), then `/curate-template` (slim the skills before warm-start pulls more in), then warm-start / distill, then `/to-roadmap` (vertical-slice plan), then `/review-plan` (different-model check), then finalize.

---

## Step 1 — Sanity-check bootstrap

**What it does.** Verifies `./scripts/bootstrap.sh` ran. Reads `AGENTS.md`; if `{{PROJECT_NAME}}` or `{{MISSION_ONE_LINE}}` remain unsubstituted, abort. Also confirms `git log -1` shows the initial bootstrap commit.

**Transcript.**
> **agent:** Checking that bootstrap ran… `grep -c '{{' AGENTS.md` → 0. Initial commit found: *"chore: initialize SAE Probe Transfer Study from ai-safety research template"*. Looks good.

**Artifacts.** None — read-only.

**Skip conditions.** Never skip. This is the safety gate.

**Failure modes.**
- `{{...}}` placeholders remain → emit: `"AGENTS.md still has {{PROJECT_NAME}} placeholders. Run ./scripts/bootstrap.sh first."` Halt.
- No git repo → emit: `"This isn't a git repo. Run ./scripts/bootstrap.sh first."` Halt.
- Repo is dirty (uncommitted changes from a partial init) → ask: "I see uncommitted changes from a prior init. Roll back with `git reset --hard HEAD` and retry, or commit them first?" Wait.

---

## Step 2 — Run `/interview` inline

**What it does.** Invokes `/interview` in the current chat (not as a subagent). The full grilling sequence runs through; the user answers one at a time. The interview surfaces:
- **Project type** (pipeline / within-dist / novel) — gates curation depth.
- **Domain tag** (interp / evals / governance / agency / generic) — drives curation filter.
- **Management surface** (TODO.md / Linear / GitHub Issues / other) — drives `/to-roadmap` output format in step 7.
- The Seed-inspired questions (constitution non-negotiables, tools/infra) if interview's `question-sequence.md` has them.

**Transcript.**
> **agent:** I'm going to grill you through ~10 questions, one at a time. First: in one sentence, what question is this project trying to answer?
> **user:** Whether linear probes trained on SAE features of a 1B model transfer to a 7B model.
> **agent:** [restates, asks Q2 about positive/negative result] …
> *(many more turns)*
> **agent:** Last one — how will you track tasks? (a) `docs/TODO.md` markdown + git commits — simplest, (b) Linear, (c) GitHub Issues, (d) other?
> **user:** TODO.md.
> **agent:** Drafting `docs/design_doc.md` and `docs/roadmap.md`…

**Artifacts.**
- `docs/design_doc.md` — populated with research question, MVE, hypothesis, falsifier, prior art, project type, management surface (recorded in a `<!-- mgmt-surface: ... -->` comment).
- `docs/roadmap.md` — phased plan ordered by uncertainty-reduction.
- Two commits: `docs: design doc` and `docs: roadmap`.

**Skip conditions.** If `docs/design_doc.md` already has substantive content (>50 non-comment lines, no `{{RESEARCH_QUESTION}}` remaining), ask: "design_doc already populated — re-run /interview, or skip to step 3?" Default: skip.

**Failure modes.**
- User answers "I don't know" to project type → offer the 3 options with 1-sentence descriptions; let them pick. If still unsure, default to `novel` (most upfront grilling, safest fallback).
- User wants to batch all answers → push back once ("one at a time — the point is to surface what you know, not feel productive"); if they insist, capitulate but flag in the design_doc that the interview was rushed.
- Interview takes >45 min → offer to checkpoint: commit what's drafted with `wip:` prefix and resume later.

---

## Step 3 — Run `/curate-template`

**What it does.** Slims the loaded skill library and hook set to match the project's domain + project type, using the (`domain`, `project_types`, `criticality`) frontmatter that W1.1 added to every SKILL.md. Reversible via `/curate-template restore`. This step is **before** warm-start so the warm-start skill itself (and the references it lands) aren't archived; only governance/agency/etc.-irrelevant skills are.

**Transcript.**
> **agent:** Now that I know we're `interp` + `novel`, I'll slim the skill library. Candidates for archive: anything whose `criticality` isn't `core` and whose `domain` isn't in {core, lit, interp, research-method}. Reversible with `/curate-template restore <name>`. Proceed?
> **user:** Yes.
> **agent:** Invoking `/curate-template`…
> *(/curate-template shows preview, user confirms, files moved to `docs/skills-archive/`)*

**Artifacts.** Files moved from `.claude/skills/<name>/` to `docs/skills-archive/<name>/` (and hooks similarly). Updated `.claude/settings.json` if hooks were archived. Commit from `/curate-template`: `curate: slim skill library to <domain> / <project-type> (archived N skills, M hooks)`.

**Skip conditions.** Fewer than 3 archival candidates → log "nothing meaningful to archive for <domain>/<project_type>; skipping" and continue. User says no → skip.

**Failure modes.** User changes mind later → `/curate-template restore <name>` brings the skill back. If `/curate-template` doesn't exist yet (parallel waves not landed), log "curate skill not present; deferring" and continue.

---

## Step 4 — Substitute remaining placeholders

**What it does.** Replaces interview-derived placeholders. See `references/placeholder-map.md` for the full table. At minimum: `{{RESEARCH_QUESTION}}` and `{{PROJECT_TYPE}}` in `docs/design_doc.md`. If W1.2 added paper placeholders, also `{{PAPER_TITLE_PLACEHOLDER}}` and `{{CLAIMS_PLACEHOLDER}}` in `docs/paper/paper.md`.

**Transcript.**
> **agent:** Substituting `{{RESEARCH_QUESTION}}` → "Whether linear probes trained on SAE features of a 1B model transfer to a 7B model" in `docs/design_doc.md`. `{{PROJECT_TYPE}}` → `novel`. Committing.

**Artifacts.** Modified `docs/design_doc.md`, possibly `docs/paper/paper.md`. One commit: `docs: substitute interview placeholders`.

**Skip conditions.** No remaining `{{...}}` in those files → log "all placeholders already substituted" and continue.

**Failure modes.**
- A placeholder named in the map doesn't actually exist in the file (W1.2 partial) → log and skip that one; don't fabricate placeholders.
- User-provided value contains characters that break sed (newlines, slashes) → use Edit tool with exact-string replace instead of shell sed.

---

## Step 5 — Offer warm-start

**What it does.** Asks the user if there are reference codebases to clone. Per the Mila blog ("empty repo = huge generation space"), this is the highest-leverage step for novel projects.

**Transcript.**
> **agent:** Are there 1–3 existing codebases I should clone into `references/` so we can learn from them? Paste GitHub URLs, or say "no prior art."
> **user:** Yeah, https://github.com/anthropics/sae-lens and https://github.com/EleutherAI/sae
> **agent:** Invoking `/warm-start https://github.com/anthropics/sae-lens https://github.com/EleutherAI/sae`…
> *(/warm-start runs — licenses checked, clones, summaries, AGENTS.md §References updated)*

**Artifacts.**
- `references/<name>/` directories (one per cloned repo).
- `references/<name>/_summary.md` for each.
- Updated `AGENTS.md` §References block.
- `docs/notes.md` entry, dated.
- Commit from `/warm-start`: `warm-start: pulled <names> into references/`.

**Skip conditions.** User says "no prior art" → create `references/_no-prior-art.md` (if absent) with: "Going from scratch; copy structure from the lab-default architecture template before reaching for production patterns." Add a dated `docs/notes.md` entry: "No warm-start; first experiment will scaffold structure ad-hoc." Commit: `docs: note no-prior-art start`.

**Failure modes.**
- A URL has an unfriendly license (proprietary / GPL when project is permissive) → `/warm-start` rejects it; offer to skip that one and continue with the others.
- Clone fails (network, private repo) → warn, skip, continue.
- All URLs rejected → fall through to the "no prior art" branch.

---

## Step 6 — Offer context distillation

**What it does.** Asks if the user has a pile of papers, threads, or notes to turn into a structured prior-art memo. Most useful for `novel` projects; `pipeline` and `within-dist` rarely need it.

**Transcript.**
> **agent:** Do you have a pile of papers, blog posts, or notes I should distill into a prior-art memo in `docs/design_doc.md`?
> **user:** Yeah, here's a folder of arxiv PDFs and a long Slack thread — `~/research/sae-probes/`.
> **agent:** Invoking `/distill-context ~/research/sae-probes/`…

**Artifacts.** From `/distill-context`: appended §Prior Art subsection in `docs/design_doc.md`, dated `docs/notes.md` entry with gotchas, optionally `docs/paper/refs.bib` updates. One commit: `lit: distilled prior-art memo from <N> sources`.

**Skip conditions.** User says no → skip silently. For `pipeline` projects, agent may proactively skip and log "skipped distill-context (pipeline project, prior-art rarely matters)."

**Failure modes.** Pile is too large (>20k tokens) → `/distill-context` chunks it; init-project doesn't need to handle this.

---

## Step 7 — Run `/to-roadmap`

**What it does.** Turns `docs/design_doc.md` + any prior-art memo into a **vertical-slice TDD plan**. Each slice is end-to-end (data → model → eval → write-up), not a horizontal phase (all-data, then all-model, then all-eval). The output target follows the management surface picked in step 2:

- **TODO.md (default).** Writes `docs/roadmap.md` (verticals overview) + `docs/TODO.md` (numbered tasks, one per first-cut commit).
- **Linear.** Creates issues in the user's Linear team (asks for team slug if not already cached). Each issue title = `[V<N>.<task>] <one-liner>`.
- **GitHub Issues.** Creates issues in the current `origin` repo with the same naming.

Each task is a single-commit-sized unit ordered by uncertainty reduction, not hours.

**Transcript.**
> **agent:** Building vertical slices from the design doc. Vertical 0: ship the smallest end-to-end "1B-only" probe (data → train → eval → 1-line result), to prove the pipeline before we touch the 7B transfer. Vertical 1: introduce the 7B side. Vertical 2: scale tasks. Writing to `docs/TODO.md`…
> *(or, if mgmt surface = Linear: "Creating 9 issues in team GOO with label `sae-probe-transfer`…")*

**Artifacts.**
- `docs/roadmap.md` (updated) and `docs/TODO.md` (created or updated). OR Linear/GitHub issues.
- One commit: `plan: vertical-slice roadmap + TODO` (TODO.md path) or `plan: vertical-slice roadmap (issues in <surface>)` (Linear/GitHub).

**Skip conditions.** If `docs/TODO.md` already has Vertical 0+ tasks not from this run, ask the user: "TODO.md already populated — re-build, or merge?" Default: merge.

**Failure modes.**
- Design doc still has unresolved `{{...}}` placeholders → halt and route back to step 4. A roadmap built on an unsubstituted design doc is fiction.
- `/to-roadmap` produces horizontal phases (a "do all the data, then all the model" plan) → reject and re-prompt with the vertical-slice rule. AGENTS.md §9 forbids horizontal phasing.
- Linear/GitHub auth missing → fall back to `docs/TODO.md` and warn the user to wire creds before next sync.

---

## Step 8 — Run `/review-plan`

**What it does.** Runs a second-model principles check on `docs/design_doc.md` + `docs/roadmap.md` + `docs/TODO.md`. Reviewer family is selected per `config/models.json:anti_cheat_routing` so it's a different family from whichever wrote the plan. Checks for:
- Falsifier present and observable.
- MVE actually minimal (not "build infra first").
- Verticals are vertical (end-to-end), not horizontal phases.
- Project-type-appropriate depth (novel → more lit-review; pipeline → fewer experiments).
- One-way doors flagged.
- Constitution / non-negotiables (if interview captured them) consistent with the plan.

Returns one of: `APPROVED`, `NEEDS_REVISION` (with findings list), or `BLOCKING` (a falsifier or methodology issue).

**Transcript.**
> **agent:** Running /review-plan with the reviewer family from `config/models.json`. Findings: 1 BLOCKING ("Vertical 2 has no falsifier — change in-distribution accuracy is not the same as transfer"); 2 minor. I'll surface them.
> *(agent shows findings; user fixes the falsifier; re-runs review-plan; gets APPROVED)*

**Artifacts.** Possibly modified `docs/design_doc.md` / `docs/roadmap.md` / `docs/TODO.md`. A short report at `docs/agent-learnings/init-review-<date>.md`. One commit: `review: plan principles check (approved)` (or `review: plan principles check (revised)`).

**Skip conditions.** If the user explicitly says "skip review" (rare; flag it in `docs/notes.md`), skip and warn. Otherwise never skip — this is the anti-cheat gate for the plan itself.

**Failure modes.**
- ≥2 review rounds without convergence → checkpoint with a `wip:` commit and tell the user "I think we need a human re-think on Vertical N before continuing."
- Reviewer family unavailable (no second-provider key in `.env`) → degrade to "same family, fresh context" and warn the user the anti-cheat is weakened.

---

## Step 9 — Final AGENTS.md pass

**What it does.** Re-reads AGENTS.md end-to-end. Confirms §1 Mission, §2 References, §3 Success criteria are populated and consistent. Tightens any wording that reads stale. This is the "you'd be embarrassed to ship the current AGENTS.md" pass.

**Transcript.**
> **agent:** Reading the final AGENTS.md… §1 Mission has the one-liner. §2 References lists sae-lens and EleutherAI/sae with one-line whys. §3 Success criteria reads: "Probes trained on 1B SAE features achieve >0.7 AUC when evaluated on 7B activations across 5 tasks." Good. No edits needed.

**Artifacts.** Possibly modified `AGENTS.md`. One commit: `docs(agents): final init pass`. (If nothing changed, log "no edits needed" and skip the commit.)

**Skip conditions.** If AGENTS.md was modified <2 minutes ago by a prior step and reads clean, can be a no-op commit.

**Failure modes.**
- §2 References empty after step 5 (warm-start skipped, no-prior-art note didn't land) → write a one-line bullet: `- No reference repos; this project starts from scratch.` Commit anyway.
- §3 Success criteria has placeholder text → pull from `docs/design_doc.md` falsifier section.

---

## Step 10 — Print "ready" summary

**What it does.** Prints a final summary: what was set up, what's archived, what's next. Suggests `/derisk` if uncertainty is high (novel projects, or if step 8 flagged residual risk); else suggests jumping straight to Vertical 0's first TDD task. Provides the 3-line dogfood TODO so the user has a clear path to their first commit.

**Transcript.**
> **agent:** Ready. Here's the state:
>
> - Project: **SAE Probe Transfer Study** (`sae-probe-transfer`, novel R&D, interp domain).
> - Design doc + roadmap + TODO committed.
> - Skill library slimmed: 4 skills archived (governance, agency, evals).
> - Warm-started from sae-lens and EleutherAI/sae (see `references/`).
> - Prior-art memo distilled from 14 papers.
> - Plan review: APPROVED (one falsifier sharpened in Vertical 2).
> - AGENTS.md final pass done.
>
> **Next:** because Vertical 0's MVE has genuine uncertainty (will probes train at all on the 1B SAE?), I recommend `/derisk` first — design the cheapest experiment that answers "yes/no" before scaling. Then:
>   1. **Commit 1** — first experiment lands in `experiments/YYMMDD_<name>/`.
>   2. **Commit 2** — first verification (`./scripts/verify.sh` or `/cross-verify` for a critical calc).
>   3. **Commit 3** — `docs/handoff.md` so the next session resumes cleanly.

For low-uncertainty projects (pipeline-automation, well-understood within-distribution variation): "skip /derisk; pick up Vertical 0's first task in `docs/TODO.md` — TDD it via `/tdd-loop`."

**Artifacts.** None — pure output. (No commit.)

**Skip conditions.** Never skip — this is the "you're done" signal.

**Failure modes.**
- Steps 2–9 produced no commits (everything was skipped or failed) → tell the user honestly: "init produced no commits; the template state is unchanged. Re-run `/interview` or report what's wrong."
- Repo is in a weird intermediate state (uncommitted changes from a failed `/warm-start`) → flag it; don't pretend init succeeded.

---

## Commit-message templates

| Step | Commit message |
|---|---|
| 2a | `docs: design doc` |
| 2b | `docs: roadmap` |
| 3 | `curate: slim skill library to <domain> / <project-type> (archived N skills, M hooks)` *(from /curate-template)* |
| 4 | `docs: substitute interview placeholders` |
| 5 (warm-start) | `warm-start: pulled <names> into references/` *(from /warm-start)* |
| 5 (no prior art) | `docs: note no-prior-art start` |
| 6 | `lit: distilled prior-art memo from <N> sources` *(from /distill-context)* |
| 7 | `plan: vertical-slice roadmap + TODO` *(from /to-roadmap)* |
| 8 | `review: plan principles check (<status>)` *(from /review-plan)* |
| 9 | `docs(agents): final init pass` |
