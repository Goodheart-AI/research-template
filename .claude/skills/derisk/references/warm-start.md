# Warm-start: port, don't build

An empty repo is a huge generation space and the model is at its worst there. Before writing from scratch, assume someone has already built ~80% of what you need.

## The move
1. **Find the closest repo.** The paper's own code, a benchmark harness (Control Arena, an eval suite), a mech-interp library, a baseline implementation. The `/interview` step should have surfaced 2–3 candidates (question 4).
2. **Clone it into `references/`.** Keep it out of your source tree so it stays obviously "not ours":
   ```bash
   git clone <url> references/<name>
   ```
   Record what it is and why in `AGENTS.md` § References (section 2).
3. **Run it unmodified first.** Reproduce its reported result on its own data. If you can't, *that's the de-risk finding* — the gap (tokenizer mismatch, dependency drift, missing checkpoint) is the thing to chase before anything else. See the `260512_reproduce-baseline` entry in `experiments/_index.md` for the pattern.
4. **Change the few lines you actually need.** Swap the dataset, the model alias, the metric. Don't refactor it. Don't make it pretty. It's a reference, not your codebase.
5. **Run it on your case. Look at the output.** Now you have a baseline and you understand the problem shape.

## Why this beats from-scratch
- The reference *is* a spec — it encodes decisions you'd otherwise re-derive (and re-derive wrong).
- A strong baseline is the single most useful artifact in early research. Warm-starting hands you one for free.
- The 80% Bug Rule cuts both ways: if your from-scratch result disagrees with the reference, the bug is almost always in your code, not theirs.

## When not to warm-start
- Genuinely no prior art exists (rare — double-check the lit review).
- The reference is so far from your case that porting it costs more than a clean 50-line notebook.
- License forbids it. (Reading and learning from it is still fine; copying code is not.)

When you do go from scratch: start in a notebook cell, not a package. Graduate to real structure only after de-risk hands you a stable hypothesis.
