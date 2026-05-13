# Workshop Workflow

> **What this file owns**: the workshop runbook (pre-flight, bootstrap walkthrough, /init-project table, RESEARCH_GUARD explainer, inner-loop worked example). The state contract lives in [../WORKFLOW.md](../WORKFLOW.md). The method/philosophy lives in [research-workflow.md](research-workflow.md).

> **tl;dr**: this is the end-to-end workflow for using the research-template. It fits inside a workshop session (about 90 minutes hands-on, with most of it spent on the inner loop). It implements the artifact hierarchy from the Mila Quebec agentic-research blog (Perez/Chua/Hughes, 2026-05) and the Goodheart research-mode principles in `AGENTS.md`.

Two audiences: the workshop attendee who is going to walk this with us live, and Future You who picked up a research-template repo and needs a refresher on what the standard moves are.

## At a glance

```
gh repo create <slug> --template goodheart-ai/research-template
└── ./scripts/bootstrap.sh             # 30 sec: name, slug, mission, uv sync, first commit
    └── claude → /init-project         # 10-15 min interactive setup:
        ├── /interview                  # grilling: project type, MVE, baselines, mgmt surface
        ├── /curate-template            # slim skills/hooks to your domain
        ├── (placeholders filled)
        ├── /warm-start <ref-urls>      # clone references into references/
        ├── /distill-context            # paper pile → prior-art memo (optional)
        ├── /to-roadmap                 # vertical-slice TDD plan
        ├── /review-plan                # second model checks principles
        └── (commit + ready summary)
└── inner loop: /derisk → write failing test → implement → /verify → commit → repeat
    └── (principle_judge hook runs on every Write|Edit if RESEARCH_GUARD=1)
```

The middle section (`/init-project`) is interactive grilling. The lower section is the steady-state research-mode loop you live in for weeks.

## Pre-flight (5 minutes)

What you need before starting:

- **Anthropic API key.** Used by `/review-plan` (second opinion via `second_opinion` alias) and the optional `principle_judge` hook (via `code_judge` alias). Export `ANTHROPIC_API_KEY`. OpenAI and Google keys are optional but unlock `/cross-verify` (council of three models).
- **GitHub CLI**, authenticated. `gh auth status` should show you logged in. `gh repo create` needs this.
- **uv**, installed. `brew install uv` on macOS, or `curl -LsSf https://astral.sh/uv/install.sh | sh` anywhere else. We never use raw `pip` / `poetry` / `conda` in this template (the `enforce_uv` hook will block you).
- **10 minutes of uninterrupted time.** `/init-project` is conversational. If you hop away mid-step the wizard pauses fine, but the discoveries you'd flag in `/interview` go cold fast.

You do NOT need: Docker, a GPU, a published OpenReview account, or anything Anthropic-specific (Claude Code works with Codex / Cursor / continue.dev too: `AGENTS.md` is the cross-tool canonical, `CLAUDE.md` is a thin shim).

## Step 0: Clone the template (1 minute)

```bash
gh repo create my-saes-probe-study \
  --template goodheart-ai/research-template \
  --public  # or --private
cd my-saes-probe-study
```

If the GitHub template isn't published yet (during the workshop, it lives in this monorepo), fall back to:

```bash
git clone https://github.com/goodheart-ai/research-template my-saes-probe-study
cd my-saes-probe-study
rm -rf .git && git init -q
```

The `--template` path is preferred because GitHub prefills the repo metadata and gives you a clean linear history starting at your first commit.

## Step 1: Bootstrap (30 seconds)

```bash
./scripts/bootstrap.sh
```

Interactive prompts:

- **Project name** (human-readable): e.g. `SAE Probe Transfer Study`.
- **Project slug** (kebab-case, used in `pyproject.toml`): e.g. `sae-probe-transfer`. Validated against `^[a-z][a-z0-9-]*[a-z0-9]$`.
- **One-line mission** (<=120 chars): e.g. `Test whether probes on SAE features transfer across model scale`.
- **One-line description** (<=200 chars, longer summary): e.g. `Compare linear probes trained on residual stream vs SAE features across 1B-7B models`.

Then it substitutes `{{PROJECT_NAME}}`, `{{PROJECT_SLUG}}`, `{{MISSION_ONE_LINE}}`, `{{PROJECT_DESCRIPTION}}` across `AGENTS.md`, `README.md`, `pyproject.toml`, `docs/design_doc.md`, `docs/paper/paper.md`, runs `uv sync`, and commits:

```
chore: initialize SAE Probe Transfer Study from ai-safety research template
```

**Non-interactive form** (for CI / scripts):

```bash
./scripts/bootstrap.sh \
  --name "SAE Probe Transfer Study" \
  --slug "sae-probe-transfer" \
  --mission "Test whether probes on SAE features transfer across model scale" \
  --description "Compare linear probes trained on residual stream vs SAE features across 1B-7B models"
```

If the script fails on a leftover `.venv/`, it cleans it up before `uv sync` retries.

## Step 2: `/init-project` (10-15 minutes interactive)

```bash
claude
> /init-project
```

This walks **10 steps**. The user is on the keyboard the whole time but each step is bounded and each step produces a commit so `git log` reads like savegames.

| # | Step | What happens | Time | Commit |
|---|---|---|---|---|
| 1 | Sanity-check | Confirm bootstrap ran (no leftover `{{PROJECT_NAME}}`). Abort if not. | instant | - |
| 2 | `/interview` | One question at a time. You answer. Agent records to `docs/design_doc.md` + `docs/roadmap.md`. | 5-10 min | `interview: clarify project (v1)` |
| 3 | `/curate-template` | Agent shows which skills/hooks it'll archive based on your domain answer. You confirm. | 1 min | `curate: slim library (archived N skills, M hooks)` |
| 4 | Placeholders | Confirm `{{RESEARCH_QUESTION}}`, `{{PROJECT_TYPE}}`, `{{PAPER_TITLE_PLACEHOLDER}}`, `{{CLAIMS_PLACEHOLDER}}` substituted from interview. | instant | - |
| 5 | `/warm-start <url>` | Optional. Clone 1-3 reference repos into `references/<name>/`, analyze each. | 1-2 min | `warm-start: pulled <names>` |
| 6 | `/distill-context` | Optional. Paste pile of papers/threads/notes, get a structured prior-art memo. | 3-5 min | `lit: distilled prior-art memo from <N> sources` |
| 7 | `/to-roadmap` | Generates `docs/roadmap.md` (vertical slices ordered by complexity) + `docs/TODO.md` (V0 TDD tasks). | 1 min | `plan(roadmap): vertical-slice plan` |
| 8 | `/review-plan` | Second model checks the plan against the principles checklist. Report appended to `docs/notes.md`; inline comments in `docs/roadmap.md` if changes are needed. | 30 sec | `review(plan): <verdict>` |
| 9 | Final `AGENTS.md` pass | Tighten §1-§3, confirm `§References` populated by `/warm-start`, audit for remaining `{{...}}`. | 30 sec | `docs(agents): final init pass` |
| 10 | Ready summary | Print what's set up, what's archived, suggested next move (`/derisk`). | instant | - |

If `/review-plan` (step 8) flags problems, `/init-project` pauses and you iterate on the roadmap before continuing.

### Sample `/interview` transcript (3 Q&A turns shown)

```
Q1: what's the research question, in one sentence?
> do linear probes trained on SAE features of a 1B model transfer to a 7B model with comparable accuracy?

Q2: pipeline / within-distribution / novel?
> within-distribution. baseline (linear probes on residual stream) is well-studied; we're varying the feature space.

Q3: what does "it works" look like quantitatively? what's the falsifier?
> works:  >=70% of base-SAE-feature probes still have AUC > 0.7 on the 7B model.
> falsifier: <30% transfer, or transfer correlates with feature sparsity in a way that says we're measuring overfit not transfer.

[Q4 domain, Q5 prior art, Q6 baselines, Q7 management surface (Linear vs markdown), Q8 anti-success criteria]
```

The "management surface" question (Q7) is the new one: do you want task tracking in `docs/TODO.md` (markdown, default) or in Linear (optional integration)? This determines how `/to-roadmap` writes its output.

### Sample `docs/roadmap.md` snippet (after `/to-roadmap`)

```markdown
# Roadmap: SAE Probe Transfer Study

Vertical slices ordered by **complexity, not by phase**. Each slice ends in
an end-to-end working pipeline. We add capability, not infrastructure.

## V0: Smoke (end-to-end, hardcoded everything)
- Load 1B model, extract residual stream activations on 100 prompts.
- Train a linear probe on a single hand-labeled axis (e.g. sentiment).
- Evaluate AUC on 50 held-out prompts.
- **Exit criterion**: see a number, not a 0.5-AUC bug.

## V1: Add SAE features
- Replace residual stream with SAE feature activations (sae-lens loader).
- Same probe, same eval. Compare AUC vs V0.

## V2: Add the 7B target model
- Run V1 pipeline on the 7B model. Side-by-side AUC table.

## V3: Sweep probe tasks
- Add 5 more probe tasks from a labeled benchmark.
- Aggregate transfer metric across tasks.

## V4: Stress tests
- Adversarial: probe on shuffled-label control. Should be near-chance.
- Robustness: probe accuracy vs feature sparsity / norm.
```

Note: V0 is intentionally crude. The point is to see a number end-to-end before you build anything well. (See the 80% Bug Rule in [research-workflow.md](research-workflow.md) for the "why".)

## Step 3: The inner loop (TDD vertical slices)

After `/init-project`, you have:

- `docs/design_doc.md` filled (mission, MVE, hypothesis, falsifier, prior art).
- `docs/roadmap.md` with N verticals ordered by complexity.
- `docs/TODO.md` listing **Vertical 0's TDD tasks** specifically. Each task is shaped as `write failing test for X` or `make X test pass`.
- `references/` with 1-3 reference codebases analyzed and summarized.
- A clean `git log` ready to be added to.

The inner loop per TODO:

1. **Read `docs/TODO.md`.** Current task is `write failing test that asserts <X>`. Read the design doc's success criteria so the test reflects the hypothesis, not just the implementation's own output.
2. **Write the test.** Run it. It should FAIL (no implementation yet). If it passes, the test is wrong: it doesn't actually assert what you want.
3. **Commit.** `git add tests/test_X.py && git commit -m "test: failing test for <X>"`.
4. **Read TODO again.** Next task is `make <X> test pass`.
5. **Implement the minimal code** to make the test pass. Resist the urge to generalize.
6. **Run `/verify` or `./scripts/verify.sh`**: fast scoped check (ruff format + lint + scoped pytest). For critical calculations, `/cross-verify` to run a council of three model families.
7. **If `RESEARCH_GUARD=1` is set**, the `principle_judge` hook fires on every Write|Edit and may block the change with structured feedback (see Step 4). Address the violation and retry.
8. **Commit.** `git add . && git commit -m "feat: <X> passes the smoke test"`.
9. **Update `docs/TODO.md`**: strike the completed task; move to the next.
10. **After Vertical 0 is done end-to-end**, `/review` the work (anti-cheat: routes to a different model family than the one that wrote the code), then `/to-roadmap` to refresh `TODO.md` with Vertical 1's tasks.

### Worked example: V0 task = "Load 1B model and extract residuals on 100 prompts"

Two TDD tasks, three commits:

```bash
# Task 1: write failing test
# tests/test_extract_residuals.py:
#   def test_extract_returns_shape_n_x_d():
#       acts = extract_residuals("dummy-1B", ["hello world"] * 100)
#       assert acts.shape[0] == 100
#       assert acts.shape[1] > 0  # any nonzero d_model

uv run pytest tests/test_extract_residuals.py
# FAILED: ModuleNotFoundError: no module named 'src.extract'  ✓ expected

git add tests/test_extract_residuals.py
git commit -m "test: failing test for residual extraction"

# Task 2: implement
# src/extract.py:
#   def extract_residuals(model_name: str, prompts: list[str]) -> torch.Tensor:
#       model = load_model(model_name)
#       return torch.stack([model.residual_at_layer(p, layer=-1) for p in prompts])

uv run pytest tests/test_extract_residuals.py
# PASSED ✓

./scripts/verify.sh
# ruff: clean. mypy: clean. pytest: 1 passed.

git add src/extract.py
git commit -m "feat: residual extraction (V0 task 1) passes smoke test"
```

Three commits, one vertical-slice atom of progress. `git log --oneline` reads like a story.

## Step 4: `RESEARCH_GUARD=1` (optional, recommended for AFK work)

When you're going to leave Claude Code running on a longer task (an overnight de-risk experiment, or a multi-hour vertical you're not watching), enable the LLM-judge sensor:

```bash
export RESEARCH_GUARD=1
```

What this does: every `Write` or `Edit` tool call goes through `.claude/hooks/principle_judge.py` (a PreToolUse hook), which submits the proposed change to the `code_judge` model alias (Haiku-tier by default: fast, cheap, opinionated). The judge checks the change against the principles in `.claude/hooks/principles.md`. If it detects a violation, it blocks the edit with `exit 2` and structured feedback that gets injected into the agent's next-turn context, so the agent self-corrects.

**The 8 starter principles** the judge looks for:

1. **Silent fallback**: `try: ... except: <do something else silently>`. The fallback masks the real bug.
2. **`try/except: pass`**: same problem, more obvious.
3. **Retry without diagnose**: looping on a failing call without surfacing the error first.
4. **Hardcoded model ID**: literal `gemini-2.5-flash` / `claude-opus-4-7` strings instead of going through `config/models.json`.
5. **Direct provider import**: `import anthropic` / `import openai` outside `scripts/model_client.py`.
6. **"Verified" without checking**: a comment or commit message claims something was verified when no verification step ran.
7. **Synthetic data when blocked**: a function returns plausible-looking fake numbers when the real call fails. Reward-hacking move.
8. **Test that asserts the implementation's own output**: `assert result is not None` with no shape/value claim; mocks of the thing under test.

**Fail-open behavior.** The hook is designed to never block on its own infrastructure failures. API failure / timeout / config error → `exit 0` (don't block on infra). It only blocks on a positive violation finding from the judge.

**Escape hatch.** For a file the judge keeps flagging incorrectly, add `# noqa: research-guard` at the top of the file. The hook will skip judgment for that file. Use sparingly: every `noqa` is a debt you owe the future you.

**Default off.** Without `RESEARCH_GUARD=1` set, the hook silently does nothing. Most ad-hoc / interactive work doesn't need it; it shines when you're 4 hours into an AFK run and the agent's instinct to "be helpful" starts adding silent fallbacks because that's what most code on GitHub does.

To turn it off mid-session: `unset RESEARCH_GUARD`. To make it permanent for the repo: add it to `.envrc` (if you use direnv) or your shell profile, scoped to the repo path.

## Step 5: End of session

When you wrap for the day:

```bash
# 1. Update docs/notes.md with discoveries you made today.
#    (Especially gotchas about library versions, hardware quirks,
#     reference-impl bugs: the things that took >1h to figure out.)

# 2. Update docs/progress.md: completed tasks, failed approaches and WHY,
#    accuracy tables if you ran any.  Next session reads this first.

# 3. If you're mid-vertical and someone else (or future-you) will pick this up:
#    /handoff
#    → writes docs/handoff.md with current state, files modified, blockers,
#      and resume instructions.

git add docs/
git commit -m "session: <one-line summary of what changed today>"
```

`docs/handoff.md`, `docs/progress.md`, and `docs/notes.md` are the **fast-changing memory layer**. `docs/design_doc.md` and `docs/paper/paper.md` are the **slow-changing anchors**. The artifact hierarchy in `AGENTS.md` §5 is the canonical order: paper / design_doc → roadmap → TODO → plan → notes / handoff → code.

## Where things get archived

The curation system (`/curate-template`) is the one place the template moves files OUT of the active library:

- **Skills:** `.claude/skills/<name>/` → `docs/skills-archive/<name>/`. Claude Code's auto-discovery does not look inside `docs/`, so archived skills do not pollute context.
- **Hooks:** `.claude/hooks/<name>.py` → `docs/hooks-archive/<name>.py`. Also: the corresponding entry is removed from `.claude/settings.json`.

Both moves use `git mv` so history follows. Restoration is `/curate-template restore <name>` (which also re-registers any hook in `settings.json` based on the manifest). See `docs/customization-guide.md` §Curating the skill library for the full mechanics.

## Cheat sheet

The reference card. Print this, tape it next to your monitor, never re-read the rest of this doc.

| Skill | Use for | Aliases / notes |
|---|---|---|
| `/quick-start` | 30s, agent picks defaults — fast path for workshops, forks, throwaway repos. Escape hatch to `/init-project` later. | - |
| `/init-project` | One-time setup wizard (10 steps). | - |
| `/interview` | Grilling: clarify a research idea before any code. | Called by `/init-project` step 2. Can also be run standalone mid-project when scope shifts. |
| `/curate-template` | Slim skills/hooks to your domain. Show / curate / restore modes. | `/curate-template show` is read-only. |
| `/warm-start <url>` | Clone & analyze a reference repo into `references/`. | Up to 3 URLs per invocation. License-check is automatic. |
| `/distill-context` | Paper pile → prior-art memo in `docs/design_doc.md` §Prior Art. | Cap ~20k tokens; larger piles get chunked. |
| `/to-roadmap` | Vertical-slice TDD plan. Writes `docs/roadmap.md` + `docs/TODO.md`. | Verticals ordered by complexity, not by phase. |
| `/review-plan` | Second-model principles check of the roadmap. | Uses `second_opinion` alias. Output appended to `docs/notes.md`. |
| `/derisk` | Cheapest experiment that reduces uncertainty. | Used at the top of each vertical. Output: a 1-page experiment plan or a notebook. |
| `/experiment` | Design the MVE (minimum viable experiment) for a specific question. | Output: a runnable `experiments/<date>-<slug>/` folder. |
| `/spec-builder` | Write a handoff-ready research spec (for a slice or a paper section). | Bigger artifact than `/experiment`. Used when a result needs to be reproducible by someone else. |
| `/verify` | Route between fast / cross-model / manual verification. | Default routes to `./scripts/verify.sh`. |
| `/cross-verify` | Council of models on a critical calculation. | 2-of-3 agree → high confidence. Used when a result feels surprising. |
| `/anchor-paper-to-code` | Diff `docs/paper/paper.md` claims vs the codebase. | Run before publishing or before a major commit on `paper.md`. |
| `/skill-creator` | Make your own skill (the 2× rule: encode the second time you re-type the prompt). | Prompts for `domain` / `project_types` / `criticality`. |
| `/handoff` | Write `docs/handoff.md` at end of session or mid-vertical. | Resume instructions for next agent (or next-you). |

Three skills are new in this overhaul (`/to-roadmap`, `/review-plan`, `/curate-template` post-Phase 2 enhancements). Everything else has been here since the original 8-skill set.

## Where to learn more

In rough order of how often you'll want to consult them:

- **`docs/customization-guide.md`**: how to add skills, restore archived ones, re-curate after a pivot, distill a new context pile.
- **`docs/research-workflow.md`**: the deeper philosophy: 80% Bug Rule, Graduation Pattern, MVE, when to leave research mode.
- **`docs/project-types.md`**: pipeline vs within-distribution vs novel-R&D. Each type wants a different skill loadout.
- **`docs/agent-skills-guide.md`**: the 2× rule, progressive disclosure, when to make a skill vs a doc.
- **`docs/safety-patterns.md`**: common AI-safety anti-patterns (fake tests, test-cheating shapes, model-as-judge gotchas).
- **`AGENTS.md`**: the 9-part research-mode agent instructions. Map, not manual; ≤100 lines.
- **`WORKFLOW.md`**: the state contract: which transition is legal from which state, which artifact gets produced.
- **`docs/tool-decision-framework.md`**: when to grep vs read, when to use a subagent vs do it inline, when to compact vs clear.
- **`docs/agent-roles.md`**: the implementer / reviewer / verifier split, and how `config/models.json:anti_cheat_routing` enforces it.

## One-paragraph recap

`./scripts/bootstrap.sh` gives you a substituted, `uv sync`'d, committed repo in 30 seconds. `/init-project` walks 10 conversational steps to grill the question, optionally warm-start from references, optionally distill prior art, generate a vertical-slice TDD plan, and get that plan reviewed by a different model: in about 15 minutes. The inner loop is TDD per vertical, one commit per task, `git log` as savegames. `RESEARCH_GUARD=1` adds a small fast LLM judge on every code edit when you're going AFK. The 80% Bug Rule and "fail loudly, no silent fallbacks" are the two principles the whole thing optimizes for. If the workshop only leaves you with one habit, make it the inner loop: failing test, implement, verify, commit, next.
