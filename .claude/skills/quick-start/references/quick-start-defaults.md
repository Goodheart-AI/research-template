# Quick-Start Defaults

The exact text `/quick-start` writes. Edit these defaults to match your lab's conventions if you fork the template.

## Stub `docs/design_doc.md`

Substitute `<PROJECT_NAME from AGENTS.md>` with the project name parsed from line 1 of `AGENTS.md` (already filled in by `./scripts/bootstrap.sh`).

```markdown
# <PROJECT_NAME from AGENTS.md>

> **Generalist defaults, not your real design doc.** /quick-start filled this in
> 30 seconds so you can start hacking. When you're ready for real grilling,
> run /interview (or /init-project for the full flow) to replace this.

Research question: TODO — run /interview to fill in.
Project type: novel  <!-- /quick-start default; /interview may downgrade -->
Domain: core  <!-- /quick-start default; /curate-template can slim later -->

## Research Question
TODO — what question are you asking? Concrete enough that "did we answer it?"
has a yes/no answer.

## Methods
TODO — datasets, models, evaluation, baselines. What would change your mind?

## Broader Context
TODO — why this matters; prior work it builds on or contradicts.

## High-Level Architecture
- Data flow: TODO
- Key modules: TODO
- Reference repo to copy the shape from: TODO (run /warm-start <url>)

## Roadmap
Linear medium-term objectives live in docs/roadmap.md. /quick-start did not
generate one. Run /to-roadmap after /interview.

<!-- /quick-start escape hatch: if any of these TODOs feel load-bearing,
     stop and run /init-project for the full grilled flow before any code. -->
```

## Stub `docs/TODO.md`

```markdown
# TODO

<!-- /quick-start seeded this with one task. Replace with real verticals
     once you've run /interview + /to-roadmap. -->

## Now
- [ ] Run /interview to fill docs/design_doc.md, then /to-roadmap to replace
      this file with Vertical 0 TDD tasks.
      Done when: docs/design_doc.md has no TODO markers; docs/TODO.md lists
      Vertical 0 tasks shaped as "write failing test for X" / "make X test pass".

## Failed approaches — don't retry
<!-- Empty for now. -->
```

## Ready summary (exact print)

```
quick-start done. you're set up with generalist defaults:
  • project type:  novel (most cautious — /interview can downgrade)
  • domain:        core (no skills curated out — /curate-template slims later)
  • RESEARCH_GUARD: off (export RESEARCH_GUARD=1 when going AFK)

artifacts:
  ✓ docs/design_doc.md   (stub with TODO markers pointing at /interview)
  ✓ docs/TODO.md         (one task: run /interview then /to-roadmap)
  ✓ committed:           chore(quick-start): stub design doc + TODO

next move:
  • want to chat?            → /interview  (10 questions, ~10 min, the real grilling)
  • already know the shape?  → start writing failing tests; commit per task
  • want full setup wizard?  → /init-project (10 steps, ~15 min)

the template is ready. happy hacking.
```
