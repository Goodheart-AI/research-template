# Hypothesis card

Copy this into the run folder as `experiments/YYMMDD_<name>/hypothesis.md` and fill every section. An empty section means the experiment isn't ready to run.

## Core claim
What do we think is true? One sentence, stated so it could be wrong.

## Why this matters
What decision would a clean result change? If nothing changes either way, don't run it.

## Smallest useful experiment
The fastest test that could move belief on the claim. Fewest moving parts. If it needs new infrastructure, it's not the smallest — shrink it.

## Success signal
The observable result that would count as positive. A number, a plot, a behavior — decided in advance, not after looking.

## Failure signal
The observable result that would clearly weaken or kill the claim. If you can't name one, the claim isn't falsifiable yet.

## Ambiguous outcome
What a "we learned nothing / need a better experiment" result looks like — so you recognize it instead of forcing a conclusion.

## What would change my mind
The specific result that flips your prior. (Often the same as the failure signal — but be explicit; this is the falsifiability check.)

## Likely confounders / bug surface
If the result lands, where's the bug most likely hiding? Mark the one you fear most.
- implementation bug
- data leakage / train–test contamination
- weak or wrong metric
- wrong baseline
- measurement mismatch (units, splits, eval harness)
- artifact of the setup (ordering, seed, prompt template)
- bad interpretation

## Baseline
What are we comparing against, and what does it score? A strong baseline is the most useful artifact in early research — warm-start one from `references/` if you can.

## Sanity checks to run if it lands
Concrete checks before celebrating: re-run with a different seed; shuffle the data; check the metric on a known case; have `/cross-verify` look for a bug. Surprising → suspect a bug first (80% Bug Rule).
