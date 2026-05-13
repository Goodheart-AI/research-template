# {{PROJECT_NAME}}
<!-- HINT: {{PROJECT_NAME}} filled by scripts/bootstrap.sh from --name flag. -->

{{PROJECT_DESCRIPTION}}
<!-- HINT: {{PROJECT_DESCRIPTION}} filled by scripts/bootstrap.sh from --description flag (≤200 chars). -->

Built on the AI-safety research template: optimized for the research loop, not
production. Wired with a multi-model anti-cheat review setup, a 9-part
AGENTS.md, and a rhythm of skills that mirrors the de-risk → specify →
implement → verify method. Cross-tool: works with Claude Code, Codex, Cursor,
Aider.

## The Rhythm

```
  ┌────────────────────────────────────────────────────────────────────┐
  │  interview ──► derisk ──► spec ──► plan ──► review ──► implement   │
  │  (idea)      (cheapest   (handoff   (TODO    (DIFFERENT  (writer)  │
  │              MVE)        ready)     break)    model)               │
  │                                                          │         │
  │              handoff ◄── verify ◄────────────────────────┘         │
  │              (next agent) (DIFFERENT model on critical claims)     │
  └────────────────────────────────────────────────────────────────────┘
```

Orchestrated by `/research-rhythm`. State contract in `WORKFLOW.md`.

## Quickstart

```bash
# 1. Create your project from this template
gh repo create my-project --template goodheart-ai/research-template
cd my-project

# 2. Bootstrap (interactive: prompts for name, mission, slug)
#    Also autocopies .env.example -> .env so the anti-cheat router has keys.
./scripts/bootstrap.sh
#    or non-interactive:
./scripts/bootstrap.sh --name "My Project" --slug "my-project" \
                      --mission "one-line mission" \
                      --description "one-line description"

# 3. Fill .env with at least ANTHROPIC_API_KEY (recommended: + OPENAI_API_KEY for anti-cheat reviewer).

# 4. Open Claude Code and run the setup wizard
claude
> /init-project   # or /reverse-engineer-codebase if forking; /research-rhythm if lost
```

`/init-project` walks 8 steps: grilling interview, project type, optional `/warm-start <github-url>` to clone reference repos, optional `/distill-context` to digest a pile of papers, optional `/curate-template` to slim skills/hooks to your domain, fill remaining placeholders, first real commit.

In under 15 minutes from clone to first experiment.

## What gets customized

The wizard fills these for you so you don't start from a blank page:

- `.env` (autocopied from `.env.example` by bootstrap; you paste API keys — minimum `ANTHROPIC_API_KEY`; add `OPENAI_API_KEY` and/or `GOOGLE_API_KEY` to enable real anti-cheat reviewer ≠ implementer).
- `AGENTS.md` sections 1-3 (mission, references, success criteria) from the grilling interview.
- `docs/design_doc.md` (research question, project type, prior art if you ran `/distill-context`).
- `docs/paper/paper.md` (title and 1-3 claims from the interview).
- `docs/CONTEXT.md` (project-specific glossary — `/reverse-engineer-codebase` seeds this when forking; otherwise grows as you add terms).
- `references/` populated by `/warm-start` with shallow-cloned reference codebases and per-repo `_summary.md`.
- `.claude/skills/` and `.claude/hooks/` slimmed by `/curate-template` to your project type and domain. Archived items move to `docs/skills-archive/` and `docs/hooks-archive/` and are reversible via `/curate-template restore <name>`.
- One commit per step so `git log` reads like savegames.

## Skills Reference

| Skill | When | Output |
|---|---|---|
| `/init-project` | Wizard for fresh clones | Walks the 8-step setup |
| `/interview` | New research direction | `design_doc.md`, `roadmap.md` |
| **`/reverse-engineer-codebase`** | Forking an existing repo | `docs/CONTEXT.md`, `docs/codebase-patterns.md` |
| `/warm-start` | Clone reference repos under `references/` | Per-repo `_summary.md` |
| `/distill-context` | Digest a pile of papers/PDFs | Prior-art memo |
| `/curate-template` | Slim skills/hooks for project type | Archives + commit |
| `/derisk` | Cheapest MVE for an uncertainty | `experiments/YYMMDD_*/hypothesis.md` |
| `/experiment` | One run, recorded | `experiments/_index.md` row |
| `/literature-review` | Prior art / refs | `docs/paper/refs.bib` updated |
| `/spec-builder` | Worth committing to a direction | `docs/spec-N.md` |
| **`/grill-with-docs`** | Plan looks shaky vs glossary/ADRs | Hardened plan + possible ADR |
| `/plan` | Breaking a spec into TODOs | `docs/plan.md`, `docs/TODO.md` rows |
| `/review` | After plan or implementation | Inline critique, model identity printed |
| `/verify` | Result claimed | Pass/fail with logs |
| `/cross-verify` | Critical number, surprising result | Council vote (3 families) |
| `/anchor-paper-to-code` | Paper vs code drift | Diff report |
| `/handoff` | End of a TODO | `docs/handoff.md` + CHANGELOG entry |
| **`/research-rhythm`** | Don't know what's next | Routes you to the right state |
| **`/adr-write`** | Load-bearing decision | `docs/adr/NNNN-*.md` |
| **`/golden-principles-audit`** | Has the project drifted? | Drift report vs AGENTS.md + ADRs |
| `/skill-creator` | The 2× rule trips | New skill scaffold |

Skills in **bold** are new in this revision.

## Docs Reference

| File | What it holds | Who updates it |
|---|---|---|
| `WORKFLOW.md` | State contract: which skill runs each transition; multi-model rule | Edit when the rhythm itself changes |
| `AGENTS.md` | 9-part cross-tool agent map (≤100 lines) | Edit when a rule is load-bearing enough to live at top of every session |
| `docs/research-workflow.md` | The method (de-risk → spec → implement → verify) | Stable; edit rarely |
| `docs/CONTEXT.md` | Project glossary (ubiquitous language) | Per new domain term; `/reverse-engineer-codebase` seeds it |
| `docs/adr/` | Architecture decision records | One file per load-bearing decision; `/adr-write` creates them |
| `docs/agent-roles.md` | What role each model plays (writer/reviewer/verifier/council) | Stable; update when routing changes |
| `docs/safety-patterns.md` | AI-safety-specific patterns (held-out evals, contamination, reward hacking surface) | Stable; edit rarely |
| `docs/agent-skills-guide.md` | How to make a skill (2× rule, progressive disclosure, chaining) | Stable |
| `docs/customization-guide.md` | What the `/init-project` wizard fills in (and how to override) | Stable |
| `docs/design_doc.md`, `roadmap.md`, `TODO.md`, `notes.md`, `handoff.md`, `progress.md` | Artifact hierarchy (slow → fast) | Per task |

## The 9-Part AGENTS.md (with the `CLAUDE.md` shim)

The most important file in this repo is `AGENTS.md` — the canonical, **cross-tool** agent instructions (works with Claude Code, Codex, Cursor, Aider, etc., per the agentskills.io standard). It follows a 9-part structure designed for research:

| Part | Purpose |
|------|---------|
| **1. Mission** | What is this project trying to achieve? |
| **2. References** | Baseline repos, papers, reference implementations |
| **3. Success criteria** | How do you know it is working? |
| **4. Validation commands** | What to run to verify |
| **5. Progress memory** | CHANGELOG.md or docs/progress.md for cross-session continuity |
| **6. Allowed autonomy** | What the agent can do freely |
| **7. High-risk areas** | What requires human approval |
| **8. Style rules** | Code conventions, package manager, formatting |
| **9. Common traps** | Failed approaches and known gotchas (grows over time) |

Keep `AGENTS.md` under 100 lines. Put detail in `docs/` and `.claude/skills/`. This is a map, not a manual.

`CLAUDE.md` is a thin Claude-Code shim: a one-line `@AGENTS.md` import (Claude Code's syntax for inlining a referenced file into context at session start) plus a comment block where Claude-Code-specific additions go. If nothing here is unique to Claude Code, `CLAUDE.md` is just that single `@AGENTS.md` line. **Edit `AGENTS.md`, not `CLAUDE.md`.**

## Repo Map

```
AGENTS.md                     # canonical 9-part agent instructions, cross-tool (edit first)
CLAUDE.md                     # thin shim: `@AGENTS.md` + (optional) Claude-Code-only additions
WORKFLOW.md                   # state contract: skills × states × anti-cheat invariants
CHANGELOG.md                  # cross-session memory; a new agent reads this + docs/progress.md first
.env.example                  # template for API keys (copied to .env by bootstrap)
.claude/
  settings.json               # hook registrations
  hooks/                      # deterministic guardrails (enforce_uv, secret_scan, auto_lint, supervisor_lite, auto_route_review)
  skills/                     # reusable research workflows (see Skills Reference)
config/
  models.json                 # task-to-model routing (aliases, not IDs); includes anti_cheat_routing
  mcp-servers.json            # recommended MCP servers
  critical_paths.json         # files whose edits trigger heavier review
scripts/
  bootstrap-project.sh        # one-command init: uv sync, git init, .env scaffold
  verify.sh                   # canonical verification (self-guarding)
  coordinator.py              # multi-agent serialization (now also handles cross-verify jobs)
  model_client.py             # unified client; resolves config/models.json aliases
docs/                         # durable method docs + the artifact hierarchy
  research-workflow.md        # de-risk, specify, implement, verify; artifact hierarchy; operational tips
  CONTEXT.md                  # project glossary (ubiquitous language)
  adr/                        # architecture decision records; index.md + 0001-template.md
  agent-roles.md              # which model plays writer/reviewer/verifier/council
  safety-patterns.md          # AI-safety-specific patterns (held-out evals, contamination, reward hacking)
  project-types.md            # pipeline / within-distribution / novel R&D — pick one in design_doc.md
  tool-decision-framework.md  # when to use which surface/model
  style-guide.md              # code conventions
  prompting-guide.md          # prompt templates and patterns
  agent-skills-guide.md       # when to build your own skill (the 2x rule); progressive disclosure
  adding-new-tools.md         # how to evaluate and adopt tools
  design_doc.md               # SLOW anchor: research question, methods, project type, architecture
  roadmap.md                  # medium-term objectives, derived from design_doc.md
  TODO.md                     # FAST: current work items; each = one commit; code landmarks
  notes.md                    # FAST: in-flight discoveries, library quirks (periodically compacted)
  handoff.md                  # written at the end of each TODO; consumed by the next agent
  progress.md                 # cross-session progress memory
  paper/
    paper.md                  # paper skeleton (abstract -> intro -> ... -> appendices)
    refs.bib                  # BibTeX; /literature-review populates this
  agent-learnings/            # dated principle notes (e.g. 2026-05-12-research-mode-principles.md); /golden-principles-audit writes here
experiments/                  # per-experiment artifacts
  _index.md                   # one paragraph per run, grouped by research phase
  _template.md                # per-run detail page (date, git hash, command, log path, result, next)
tests/                        # test suite
```

## When to deviate

- **No paper yet?** Defer `docs/paper/paper.md`; keep `docs/design_doc.md` as the anchor. `/anchor-paper-to-code` is a no-op until the paper exists.
- **No reference repo to fork?** Skip `/reverse-engineer-codebase`. Start with `/interview`, but expect to spend extra rounds in `/derisk` — the empty-repo generation space is large; cheap experiments are how you constrain it.
- **Pipeline automation project?** Skip the spec phase. `/interview` → write code → `/verify`. Don't pay the artifact-hierarchy tax.
- **Within-distribution variation?** Thin spec, reuse repo patterns, but still run `/verify`. The pattern of "easy → skip verification" is where silent bugs live.
- **Novel R&D?** Use the whole hierarchy. 70–80% of the project is `/derisk`. Resist the urge to build infrastructure before learning the key thing.

See `docs/research-workflow.md` and `docs/project-types.md` for the full method.

## What to Customize First (after the wizard)

Most of step 1 (mission, references, success criteria, research question, claims) is auto-filled by `/init-project`. Run that first, then touch the surfaces it can't infer.

1. `./scripts/bootstrap.sh && /init-project` (auto-fills `AGENTS.md` sections 1-3, `docs/design_doc.md`, `docs/paper/paper.md`, copies `.env.example` → `.env`)
2. `.env` (paste API keys — minimum `ANTHROPIC_API_KEY`; recommended + `OPENAI_API_KEY` for anti-cheat reviewer)
3. `config/models.json` (your preferred model routing; defaults are sane)
4. `config/mcp-servers.json` (your MCP servers)
5. `docs/style-guide.md` (your code conventions)
6. `.claude/skills/experiment/SKILL.md` (your domain-specific experiment template)
7. `scripts/verify.sh` (your real verification commands)

The other artifact-hierarchy files (`docs/roadmap.md`, `docs/TODO.md`, `docs/notes.md`, `docs/handoff.md`, `experiments/_index.md`) are scaffolds with `<!-- ... -->` guidance. Fill them as the project moves; let a planning agent derive `roadmap.md` and `TODO.md` from `design_doc.md`.

## Multi-Agent Coordination

When 2+ agents work on this repo simultaneously, serialize heavy commands through `scripts/coordinator.py` (`enqueue` / `run-now` / `status`); the `supervisor_lite.py` hook blocks repo-wide heavy commands automatically. `/cross-verify` is also a coordinator job type — the council of three model families runs serially through the coordinator so no two heavy verifiers collide.

## Philosophy

- Correctness over speed; de-risk before overbuilding (70-80% of a project is de-risking)
- Research code ≠ production code: reproducibility and clarity over extensibility and cleverness
- Fail loudly — a silent fallback is a reward-hacking move
- Write for humans AND agents; file-structure-as-memory (`docs/research-workflow.md`)
- A surprising result is probably a bug — in code, data, hardware, or the reference impl — before it's a discovery
- The model that wrote the code doesn't verify it; council of models for the numbers that matter
- Less instruction is better instruction (ETH Zurich: auto-generated agent files hurt performance)
- Build your own skill the second time you re-type a prompt (`docs/agent-skills-guide.md`)
