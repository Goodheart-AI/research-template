# Research-mode principles (2026-05-12)

Distilled from the Mila "Agentic Research Best Practices" pattern and the workshop. These deepen `2026-03-23-template-principles.md` with the research-specific stance.

1. **Research code ≠ production code.** Optimize for reproducibility and clarity, not extensibility or cleverness. No API-stability, legacy-path, or scalability concerns unless explicitly asked. Code should be explicit to the reader; simple patterns over complex ones; comments explain WHY.
2. **Fail loudly — no silent fallbacks.** A graceful fallback is a reward-hacking move: it makes tests pass while the real path never runs. Surface bugs. Log richly so the logs feed the agent's own debug loop.
3. **Minimal viable experiment.** Maximize bits learned per unit effort. De-risk in a notebook with hacky, copy-pasted code; don't build infrastructure before you understand the problem. 70–80% of a project is de-risking.
4. **A surprising result is probably a bug** — in code, data, hardware, or the reference implementation — before it's a discovery. Bias toward "find the bug" (the 80% Bug Rule).
5. **The model that wrote the code doesn't verify it.** Separate the test-writer from the code-writer so the tests aren't cheats to make the code pass.
6. **Council of models for critical calcs.** Claude + GPT + Gemini via `config/models.json` aliases. 2-of-3 agree → high confidence; split → a human adjudicates.
7. **Warm-start by porting a reference repo** rather than building from scratch. An empty repo gives the agent too large a generation space; a fork or set of stubs constrains it usefully.
8. **Git as savegames.** Each `docs/TODO.md` item = one commit with a detailed message. Use `git log` / `git bisect` to answer "when did this metric change?".
9. **File structure as memory.** `CLAUDE.md` is a map, not a manual (<100 lines): pointers to skills and `docs/`. `notes.md` / `TODO.md` update fast; `design_doc.md` / `paper.md` are slow-changing anchors.
10. **Project type changes the model relationship.** Pipeline automation: the model just does it. Within-distribution variation: easy, a bit of code on existing infra. Novel R&D: the model is "stupid out of distribution" — its value is asking the right questions and giving a baseline, not the code. See `docs/project-types.md`.
11. **The ratchet applies to skills too.** Hit a bug-class or a repeated workflow twice → update `CLAUDE.md` and the relevant skill so the third time is one command.
