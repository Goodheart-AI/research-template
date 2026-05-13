# The 11 rhythm stages

For each state: the signal that detects it, the next skill, the exact command, the anti-cheat invariant for the transition, and the stage-specific traps. Pick the **most-blocking** state when several fit (priority: handoff > cross-verify > review > verify > anchor > audit > plan > spec > derisk > inherited > new).

The format is fixed so future tooling (`.claude/hooks/research_rhythm.py`) can parse it.

## state-new

Signal:
- `docs/design_doc.md` missing OR only commented placeholders (substantive lines < 20).
- `docs/roadmap.md` missing.
- `git log --oneline` shows only template/scaffold commits.

Next skill: `/interview`

Exact command: `/interview <your research question in 1-2 sentences>`

Anti-cheat invariant: none yet — interview is single-model grilling. Family diversity kicks in at `/spec-builder`.

What NOT to do:
- Skip Q5 (the falsifier). A hypothesis with no falsifier isn't a hypothesis.
- Draft `docs/design_doc.md` before all 8 questions are answered — the gaps fill with plausibility.

## state-inherited

Signal:
- `docs/design_doc.md` exists and substantive, `references/<repo>/` present, `docs/codebase-patterns.md` does NOT exist.

Next skill: `/reverse-engineer-codebase`

Exact command: `/reverse-engineer-codebase references/<repo-name>`

Anti-cheat invariant: none yet — single-model summarization. The output (`docs/codebase-patterns.md`) is the warm-start anchor.

What NOT to do:
- `/derisk` against a forked repo whose conventions you haven't catalogued — the agent will fight the existing architecture.
- Skip writing `docs/codebase-patterns.md`. The artifact survives `/clear`; an in-chat summary doesn't.

## state-direction

Signal:
- `docs/design_doc.md` substantive, AND no `docs/hypothesis.md`, AND no `experiments/YYMMDD_derisk_*` folders.

Next skill: `/derisk`

Exact command: `/derisk <the single uncertainty to resolve>`

Anti-cheat invariant: none yet — de-risk is vibe-coding, single model, disposable. The *result* matters, not the code.

What NOT to do:
- Build infrastructure or construct an eval set. Both are one-way doors — defer to `/spec-builder`.
- Commit the de-risk code as keeper code. File it under `experiments/YYMMDD_derisk_<name>/` and update `experiments/_index.md`.

## state-spec

Signal:
- `docs/hypothesis.md` exists (or design_doc has a confirmed hypothesis section), at least one resolved `experiments/*/derisk_*`, AND no `docs/spec.md` / `docs/specs/<name>.md`.

Next skill: `/spec-builder` — run `/grill-with-docs` first if scope or terminology is uncertain.

Exact command: `/spec-builder <objective in one sentence>` (or `/grill-with-docs` first)

Anti-cheat invariant: the spec-writer should be a **different model family** from the eventual implementer. Get the spec in a fresh session before handing off.

What NOT to do:
- Implement code in this state. The spec is the deliverable; a spec without a verification plan is a wish.
- Leave critical paths unmarked. `critical_paths:` is what `/cross-verify` gates on.

## state-plan

Signal:
- `docs/spec.md` exists; `docs/plan.md` missing or older than the spec; no implementation commits since the spec landed.

Next skill: `/plan`

Exact command: `/plan <which TODO from the spec>`

Anti-cheat invariant: planner ≠ implementer. Plan in one session, hand to a different session/family for implementation (`AGENTS.md` §8).

What NOT to do:
- Start implementing. The plan is the deliverable; implementation is the next state.
- Plan in the same context where you'll implement — the planning back-and-forth biases the implementation.

## state-impl

Signal:
- `docs/plan.md` fresh (newer than `docs/spec.md`); no commits matching the plan's TODO since it was written.

Next skill: HAND OFF to a fresh agent in a **different family** for implementation. Do not stay in this session.

Exact command: open a new session in the other family (`fast_operator` vs `second_opinion` per `config/models.json`), point it at `docs/plan.md`, run implementation there.

Anti-cheat invariant: **planner ≠ implementer**. Same family makes the same mistakes (`AGENTS.md` §8).

What NOT to do:
- Implement in the planning session, or skip the family switch because the other model is slower/costlier — that's the load-bearing part of the rhythm.
- Write tests as the implementer. That's the reviewer's job; anti-cheat is broken if implementer also writes the test.

## state-review

Signal:
- Implementation commits landed since `docs/plan.md` (`git log --since=<plan-date> --oneline` non-empty); `docs/review.md` missing or older than latest commit.

Next skill: `/review`

Exact command: `/review HEAD~<N>..HEAD` (range covering the implementation commits)

Anti-cheat invariant: **reviewer ≠ implementer family**. If the implementer was Claude, the reviewer is GPT or Gemini (`config/models.json` `tasks.review`, `anti_cheat: true`).

What NOT to do:
- Review your own implementation; `auto_route_review.py` fires the family switch automatically — don't bypass it.
- Skip the adversarial pass. `/review` is hostile by design — that's the feature.

## state-verify

Signal:
- `/review` passed (latest `docs/review.md` fresh, ends in PASS or resolved-issues list); no `verify.sh` trace in `docs/progress.md` since the review.

Next skill: `/verify`

Exact command: `/verify <files-or-feature>` — followed by `./scripts/verify.sh` for fast scoped checks.

Anti-cheat invariant: verifier touches `evals/heldout/`; implementer never does. Held-out is **verifier-only** (`docs/safety-patterns.md`).

What NOT to do:
- Adjust seeds/thresholds to make the check pass — reward hacking, not debugging. Generate synthetic data when blocked — also reward hacking. Report the blocker.
- Claim "verified" without showing the command and its output. The transcript is the proof.

## state-critical-verify

Signal:
- `/verify` passed; spec marked one or more `critical_paths:` (calculations the paper rests on, surprising results, load-bearing claims); no `/cross-verify` run logged since the verify.

Next skill: `/cross-verify`

Exact command: `/cross-verify <the calculation or claim to council>`

Anti-cheat invariant: council fans out across **different families** — `fast_operator` (Claude), `second_opinion` (GPT), `third_opinion` (Gemini). 2-of-3 → high confidence; split → human adjudicates. No 2-of-Claude.

What NOT to do:
- Run the council across multiple Claude sessions, or let one model see another's answer. Same family + shared context = echo, not council.
- Treat a passing council as proof. It's *trustworthy*, not *proven*; surprising results stay caveated.

## state-anchor

Signal:
- `docs/paper/paper.md` modified recently (`find docs/paper/paper.md -mtime -7`), OR `docs/anchor-report.md` older than newest `experiments/YYMMDD_*/` folder.

Next skill: `/anchor-paper-to-code`

Exact command: `/anchor-paper-to-code`

Anti-cheat invariant: anchor is computed by a different family from the one that wrote the paper section. Paper-vs-code drift is the kind of thing the implementing family rationalizes away.

What NOT to do:
- Anchor in the same session that just edited the paper. The anchor needs fresh eyes.
- Skip the anchor because "the paper hasn't changed much" — small edits silently break code references (figure numbers, table refs, equation labels).

## state-handoff

Signal:
- TODO complete (latest commit subject matches a TODO from `docs/TODO.md`), AND `docs/handoff.md` older than that commit or missing.
- OR session about to `/clear` / `/compact`, OR context past 60% with ≥3 steps remaining.

Next skill: `/handoff`

Exact command: `/handoff <what the next session should focus on>`

Anti-cheat invariant: handoff carries durable state across the family boundary. Always include failed approaches — the next family skips dead ends.

What NOT to do:
- Hand off without listing failed approaches and file paths of completed work. Vague handoffs cost the next session a full re-derivation.
- Tell the user "context is getting large, start a fresh session" without writing the handoff yourself. That's work you can do.

## state-audit

Signal:
- No `docs/agent-learnings/YYYY-MM-DD-golden-principles-audit.md` from the last 7 days.
- OR multi-agent run just finished (multiple authors in `git log --since='1 day ago'`).
- OR the user said "feels drifty" / "audit the repo".

Next skill: `/golden-principles-audit`

Exact command: `/golden-principles-audit` (scope with `--category drift|hierarchy|paper|reward|context`)

Anti-cheat invariant: audit reports, doesn't fix. Findings route into `/plan` + `/review` for the fix — the family that fixes is not the family that found it (where possible).

What NOT to do:
- Auto-fix findings — wrong skill, `/plan` and `/review` own fixes. Skip P0 findings — every downstream verification lies until they're cleared.
- Widen scope to `.venv/`, `.git/`, `node_modules/`. The checklist excludes them; keep it that way.
