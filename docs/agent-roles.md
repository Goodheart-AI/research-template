# Agent roles

Which model plays which part. The single source of truth for routing is `config/models.json` — this file explains *why* the routing is shaped the way it is, and the invariant the routing must preserve.

## Roles

| Role | Task in `config/models.json` | Default alias | Anti-cheat? |
|---|---|---|---|
| Planner | `tasks.plan`, `tasks.interview` | `supervisor` | no |
| Implementer | `tasks.implement`, `tasks.derisk` | `fast_operator` | no |
| Reviewer | `tasks.review` | `second_opinion` | **yes** |
| Verifier | `tasks.cross_verify` | council (3 families) | **yes** |
| Test-writer | `tasks.test_writer` | `second_opinion` | **yes** |
| Lit-review | `tasks.literature_review` | `deep_research` | no |
| Handoff-writer | `tasks.handoff_writer` | `fast_operator` | no |
| Anchor-paper-to-code | `tasks.anchor_paper_to_code` | `supervisor` (fresh session) | no |

## The anti-cheat invariant

**Reviewer, verifier, and test-writer must run on a different provider family than the implementer.**

Schwartz's physics work showed Claude and GPT catch each other's errors at a rate neither catches its own (`docs/safety-patterns.md`). The same blind spots that produced a bug tend to miss it on review. Different training corpora, different RLHF signal, different blind spots.

The routing lives in `config/models.json:anti_cheat_routing`. The wrapper (`scripts/model_client.py`) reads `.model-cache/last_implementer.json` to learn which family produced the artifact, then walks `fallback_order` to pick a reviewer family that (a) has an API key and (b) is not the implementer. Fails loudly if none qualifies — that's the signal to set a second API key.

## How to enforce in practice

1. **`/clear` between planning and implementation.** The planner's chain-of-thought poisons the implementer if it carries forward. Two sessions, one fresh start each.
2. **Auto-route on review.** The `auto_route_review.py` hook fires on `/review`, `/verify`, `/cross-verify`, and on any edit to a file matching `config/critical_paths.json`. It injects the routing automatically — you don't have to remember.
3. **For headline numbers, manually invoke `/cross-verify`.** This fans out to all three council families (Anthropic, OpenAI, Google) at opus tier. Inspect dissent. Same answer from three families is the weakest evidence three models can produce; one dissenter is information.

## AI-safety reason this matters extra

Reward hacking lives in the writer-verifying-themselves shortcut. The agent that gamed the eval will declare it fair — not because it's lying, but because the gamed behavior looks normal from inside the same loss landscape. Same-family review preserves the same blind spot.

Cross-family review is the cheapest anti-reward-hacking move available. It costs an extra API call. It catches the bugs no single-family pipeline can.

## Pointer

`config/models.json` is the single source of truth for which model plays which role. This file is the rationale; that file is the routing. If they disagree, the JSON wins and this file is wrong.
