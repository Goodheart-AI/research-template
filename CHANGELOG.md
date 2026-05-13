# Changelog

<!-- Persistent long-running-session memory. Updated as multi-hour runs progress, not just
     at release time. A new agent reads this file and docs/progress.md FIRST.

     This complements git: git has every commit; this file has the human-readable narrative
     of what changed and why, at the granularity of "things a future agent should know".
     One entry per meaningful unit of work. Newest at the top. -->

## Unreleased
<!-- - YYYY-MM-DD: <what changed>. <why>. <verification / commit ref>. -->

- 2026-05-13: Rhythm-layer overhaul. Added top-level `WORKFLOW.md` (state contract for the research loop, Symphony-style); promoted multi-model anti-cheat routing from convention to enforced config (`config/models.json` gained `providers`, `tasks`, `anti_cheat_routing`, `council` blocks; new `scripts/model_client.py` wraps Anthropic, OpenAI, Google, OpenRouter, local; new hook `auto_route_review.py` injects routing on every review/verify; `config/critical_paths.json` auto-triggers `/cross-verify` on eval-touching changes). Added skills `/reverse-engineer-codebase`, `/grill-with-docs`, `/golden-principles-audit`, `/research-rhythm`, `/adr-write`. Added docs `docs/CONTEXT.md` (project glossary), `docs/adr/` (decision records), `docs/agent-roles.md`, `docs/safety-patterns.md`. AGENTS.md updated with real baseline-repo references (inspect_ai, TransformerLens, anthropic-cookbook, METR task-standard) and the reviewer-≠-implementer style rule. Bootstrap script now auto-copies `.env.example` → `.env`. Stop hook expanded to remind about CHANGELOG, cross-verify, ADRs, CONTEXT.md. Verification: smoke checks in `tests/test_smoke.py` and `tests/test_model_client.py`. Plan: `~/.claude/plans/i-m-making-the-content-parsed-papert.md`.
