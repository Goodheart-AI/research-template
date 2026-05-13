# Research Workflow

This is the default operating method for the repo.

## Why this exists
Agentic coding makes it cheap to build and iterate. The main failure mode shifts from "too little implementation" to "too much poorly-directed implementation." This workflow preserves rigor while accelerating iteration.

## First, name the project type
Before anything else, decide whether this is **pipeline automation**, **within-distribution variation**, or **novel R&D** — the kind of project changes what the model is good for and how much grilling it needs up front. See `docs/project-types.md`. Record the answer in `docs/design_doc.md`.

## Warm-start
You should almost never start from an empty repo. An empty repo gives the agent too large a generation space; a messy repo gives it misleading context. Either fork an existing reference codebase, or provide one (or a set of stubs — class/function signatures with bodies unimplemented) for the agent to draw architecture and method details from. Name the reference in `docs/design_doc.md`.

## The artifact hierarchy
A continuum of text files, each mutating at a different rate. Slow-changing files anchor the project; fast-changing files track its current state. Top to bottom:

| File | Rate | Purpose |
|------|------|---------|
| `docs/paper/paper.md` (+ `refs.bib`) | rarely | The final product. Supersedes `design_doc.md` once it exists. |
| `docs/design_doc.md` | rarely | Research question, methods, project type, high-level architecture. The stable intention. |
| `docs/roadmap.md` | slowly | Linear set of medium-term objectives, derived from `design_doc.md`. |
| `docs/TODO.md` | fast | Current work items. Each ≤20% of a context window; each = one commit; with code landmarks. |
| (per-task `plan.md`) | fast | Optional: a planning agent's breakdown of one objective into TODOs. Skippable for small projects. |
| `docs/notes.md` | fast | In-flight discoveries, library quirks, cluster traps. Periodically compacted. |
| `docs/handoff.md` | per-TODO | Written at the end of each TODO, consumed by the next agent. |
| `CHANGELOG.md` + `docs/progress.md` | per-unit | Cross-session memory. A new agent reads these first. |

`CLAUDE.md` sits above all of it as the map (pointers, not content). Reference codebases and the verification suite are external anchors that don't change. Per-TODO loop: pass TODO → agent implements → verify → record learnings in `notes.md` → agent writes `handoff.md` → fresh agent picks up the next TODO.

## Control plane

This repo treats the file system as the control plane. Artifact hierarchy + `docs/TODO.md` + `experiments/_index.md` are the durable state; the agent picks the next unchecked TODO whose preconditions are met. No external state required.

Symphony pattern (optional): if you'd rather use Linear or GitHub Issues as the control plane, set `LINEAR_API_KEY` in `.env` and run a Symphony-style orchestrator that mirrors TODO rows to issues. Linear becomes a *view*; markdown stays the source of truth. For research, prefer markdown unless the team is already on Linear.

State transitions per skill are codified in `WORKFLOW.md` (the state contract).

## The four phases

1. **Initialize**: `./scripts/bootstrap.sh && /init-project` (one-time; runs interview, warm-start, curation, placeholder fill, first commit). See `docs/customization-guide.md`.

### 1. De-risk
Start by asking:
- What is the core uncertainty?
- What would actually change my mind?
- What is the cheapest experiment that could answer that?

The first goal is not polish. It is uncertainty reduction. Clone existing repos, make slight modifications, run scripts, look at results. This is where vibe coding is appropriate: disposable experiments where you do not care about the code, only the results.

### 2. Specify
Once the direction is worth pursuing, build a spec:
- Objective
- Success criterion
- Constraints
- Required files or libraries
- Expected outputs
- Verification plan
- Risks and confounders

A good spec is handoff-ready. Another human or model should be able to execute it. Use "grilling mode" where the AI asks you questions until the spec is thorough.

### 3. Implement
Only after the spec is clear. This is the graduation from vibe coding to agentic engineering.

Implementation guidance:
- Keep diffs reviewable
- Prefer the simplest viable design
- Avoid adding dependencies without justification
- Leave a visible trail of what changed
- Work on the next problem while the agent implements

### 4. Verify
Do not trust interesting results without explicit verification.

Verification methods:
- Tests and sanity checks
- Baseline comparisons (test oracle: reference implementation the agent checks against)
- Cross-model review (have GPT check Claude's work and vice versa)
- Reproduction checks
- Adversarial review by a second model or human
- Inspection of intermediate artifacts
- Notebook/Jupyter for interactive verification (Goodfire's Scribe, Block's mcp-jupyter)

## The rhythm

The four phases (de-risk → spec → implement → verify) compose into a rhythm of skill invocations:

```
interview → derisk → spec-builder → plan → review (different model) → implement → verify (different model) → handoff
                                  └─ /grill-with-docs (if anchors mature)
                                  └─ /adr-write (if deviation)
                                  └─ /cross-verify (if critical claim)
                                  └─ /anchor-paper-to-code (if paper drift)
                                  └─ /golden-principles-audit (periodic)
```

Family diversity is invariant in the rhythm: planner ≠ implementer ≠ reviewer ≠ verifier (by model family). The `/research-rhythm` skill detects your current state and routes you to the next skill with the exact command and the anti-cheat invariant for that transition.

## The 80% Bug Rule
If an experiment returns a surprising result, assume high probability the bug is in one of: **the code, the data, the hardware, or the reference implementation** — before it is a discovery. Specifically:
- An implementation bug (yours)
- A bug in the reference implementation you're checking against
- A data issue: leakage, wrong split, mislabeled, unshuffled
- A measurement mismatch (wrong metric, wrong axis, off-by-one in evaluation)
- A hardware/environment quirk (nondeterminism, OOM-then-silent-truncation, wrong CUDA, cluster scratch)
- A confounder
- Bad interpretation

That does not mean the result is false. It means it is not yet trustworthy — bias toward "find the bug" first.

## The Graduation Pattern
1. **Vibe-code** a quick prototype to understand the problem shape
2. **Learn** what works and what does not (record in progress.md)
3. **Generate** a requirements doc from what you learned
4. **Build** the real version with clear intent, proper hooks, and verification

Do not skip step 2. The prototype exists to teach you, not to ship.

## Cross-Model Verification
Use a second model to check the first model's work. Schwartz's physics research confirmed: Claude and GPT catch each other's errors. For the hardest problems, neither model alone is sufficient.

Specific patterns to watch for:
- Agent says "verified" without actually checking
- Agent adjusts parameters to match expected outputs rather than finding real errors
- Agent generates synthetic data when blocked instead of reporting the issue
- Agent declares high accuracy from obvious bugs

The model that wrote the code is not the model that should verify it — keep the test-writer and the code-writer separate, or the tests become cheats that make the code pass. See the `cross-verify` skill / `second_opinion` alias in `config/models.json`.

See `docs/agent-roles.md` for the explicit per-task routing and `config/models.json:anti_cheat_routing` for the mechanical rule.

## Council of Models (critical calculations)
For a result that matters — a headline number, a load-bearing derivation, a "did we beat the baseline?" — run it past a council: Claude + GPT + Gemini, via the `config/models.json` aliases (not hardcoded IDs). If 2 of 3 agree, treat it as high-confidence. If they split, a human adjudicates. Cheap insurance on the numbers that go in the paper.

## The Ratchet (applies to skills too)
When you hit the same bug-class or the same re-typed prompt scaffold **twice**, that's the signal to encode it: add the gotcha to `CLAUDE.md` section 9, and if it's a workflow, fold it into the relevant `.claude/skills/<name>/SKILL.md` (or make a new skill — see `docs/agent-skills-guide.md`). The third occurrence should be one command, not a re-derivation.

## Explore → Understand → Distill
Research moves in three modes, and exploration is not failure — its north star is **information gain**, not a working artifact. Explore by reading your data (literally look at the rows; bad data is the most common silent confounder), running cheap probes, and standing up strong baselines before anything fancy. Then understand: what's actually going on, where's the bug, what's the real effect size. Only then distill into clean code, a tight spec, and the paper. A corollary worth keeping pinned: "excitement is evidence of bullshit" — a result that thrills you is exactly the one to suspect first (see the 80% Bug Rule).

## Operational tips
- Cache LLM responses (keyed by prompt+model+params) so reruns are free and deterministic.
- Output `jsonl` from experiments; analyze with pandas. One row per item; never parse stdout.
- Every script takes CLI args (`argparse` / `typer`) — no hardcoded paths, datasets, or hyperparameters.
- Fail fast: in debugging, crash early and loudly rather than limp on with a fallback.
- Shuffle datasets (and pin the seed). An unshuffled split is a classic source of fake signal.
- Sweep learning rate and temperature in log-space, not linear.
- Don't use an instruct/chat model without its chat template — raw-prompting an instruct model gives garbage that looks plausible.
- Name experiment folders `YYMMDD_name` (see `experiments/_template.md`).

## Minimal Viable Experiments
Good MVE:
- Tests one question
- Has a clear success/failure signal
- Is cheap to run
- Is easy to throw away
- Points cleanly to the next decision

Bad MVE: building lots of infrastructure before learning the key thing.

## When to Stop and Rethink
Stop implementation and return to planning when:
- The task keeps expanding
- Verification is still unclear
- You are changing many files without a stable hypothesis
- The model keeps failing in different ways
- You realize you are gambling on "one more prompt"

## Progress Files
Track progress in `docs/progress.md`. Update after each meaningful unit of work. Record:
- Completed tasks
- Failed approaches and WHY they failed
- Accuracy tables
- Known limitations

A new agent session should read this file first. Failed approaches prevent retrying dead ends.

## Cultural Norms
- Clarity beats cleverness
- Small experiments beat vague ambition
- Explicit uncertainty beats fake confidence
- Reusable docs beat tacit chat history
- One day a week reading code manually (do not let the codebase become opaque)
