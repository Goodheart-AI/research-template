# Anti-patterns — reverse-engineering

What NOT to do when running through `references/what-to-extract.md`. Each of these is a failure mode that has happened on real inherited research code.

## Don't refactor while inventorying
The skill is read-only. The moment you start renaming, splitting files, or "fixing" anything, you've left this skill and entered `/spec-builder` + `/plan` territory. Without an inventory first, refactors land on top of patterns you haven't understood yet and the next agent inherits *your* slop on top of the previous one's slop.

## Don't trust comments without checking the code
Comments rot first. A docstring that says "loads the held-out eval" should be verified against what the function actually reads. If the comment and the code disagree, the code wins; flag the drift.

## Don't infer the model is correct just because it runs
A script that completes without crashing is not evidence the result is right. Loud failures are rare in research code; silent wrongness is the default. The 80% Bug Rule applies during reverse-engineering too — the first plausible-looking result is the one to suspect.

## Don't summarize what's there — extract what's load-bearing
"There's a `train.py`, an `eval.py`, and a `utils.py`" is not useful output. "`train.py` is the entry point used by CI; `eval.py` is referenced only by the deprecated `bench.sh` (cruft candidate); `utils.py` has no inbound imports outside `train.py`" is.

## Don't grep for what you expect; grep for what's there
If you go looking for "the train/test split" and only grep `train_test_split`, you'll miss the project that hand-rolls slicing at `data/loader.py:87`. Sweep broadly first (`grep -rEi "split|holdout|heldout|train|val|test"`), then narrow. The thing you expect to find is exactly the thing that will be named something else here.

## Don't skip the data-split pass
Every other section is recoverable. Eval contamination is not — once a held-out set has been read by an agent in development, the number you report from it is suspect forever. Spend disproportionate time here, even if the rest of the codebase looks clean.

## Don't seed `docs/CONTEXT.md` with generic terms
"Model", "config", "loss", "loader" don't go in. Only terms with a *project-specific* gloss: "the probe" (a specific linear classifier with a specific training set), "the safety claim" (a specific operationalization in a specific eval), "the held-out set" (a specific path with specific rotation rules). Generic terms in `CONTEXT.md` are noise that future agents must skim past.

## Don't promote `docs/codebase-patterns.md` to load-bearing without user sign-off
Inferred conventions are hypotheses. If you commit the file and immediately have a downstream agent reference it as ground truth, you've laundered a guess into a fact. Show it to the user, let them push back, iterate, *then* commit. The commit message is "from reverse-engineering [name]" — humble framing on purpose.

## Don't conflate "the paper says X" with "the code does X"
The mini paper↔code anchor in step 10 surfaces drift; it doesn't resolve it. Resolution is `/anchor-paper-to-code`. If you try to fix the drift inline here, you'll either rewrite the code (wrong skill) or rewrite the paper (definitely wrong skill).

## Don't skip the model-ID sweep because "it's just a research repo"
Hardcoded model IDs in research code are the most common reason a "reproduced" result drifts when the underlying model gets deprecated or aliased. Every literal outside `config/models.json` is a future drift bug. Flag now, fix in `/golden-principles-audit`.

## Don't reverse-engineer a repo larger than ~5k LoC in one session
If the path is genuinely large, scope the skill to one subsystem at a time — `src/data/`, then `src/eval/`, then `src/models/`. A one-pager covering 50k LoC is a one-pager covering nothing.
