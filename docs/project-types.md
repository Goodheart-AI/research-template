# Project Types

The kind of project you are doing changes what the model is good for. Pick one in `docs/design_doc.md`. Don't run a novel-R&D project as if it were pipeline automation, or vice versa.

## 1. Pipeline automation
Glue, scripts, dashboards, scrapers, data wrangling — things you wouldn't have bothered coding before because the effort wasn't worth it.

- **Cost:** cheap. Often minutes.
- **Model relationship:** the model just does it. Give it the I/O and constraints; verify the output looks right. Light spec, light grilling.
- **Watch for:** scope creep into "let's build infrastructure" — resist; this is supposed to stay cheap.

## 2. Within-distribution variation
A new dataset, a fine-tuning API call, a swapped baseline, an ablation on existing infra. The shape is known; you're varying a parameter.

- **Cost:** easy. A bit of code on top of what exists.
- **Model relationship:** the model is comfortable here — it has seen this pattern. Reuse repo patterns, keep the diff small, verify against the prior run.
- **Watch for:** assuming "easy" means "don't verify". A within-distribution change can still introduce a silent bug. Run the verification.

## 3. Novel R&D
A genuinely new question, method, or system. The model has no template for it.

- **Cost:** unforecastable. 70–80% is de-risking before any real code.
- **Model relationship:** the model is "stupid out of distribution" — it will confidently produce plausible-looking wrong things. Its value is *not* the code: it's that it asks the right clarifying questions, does the literature review, and gives you a baseline to jump off. Lots of upfront grilling (use `/interview`), lots of iteration, lots of "is this surprising result actually a bug?".
- **Watch for:** treating the model's first implementation as ground truth. De-risk in a notebook first (`docs/research-workflow.md`). Build infrastructure only after you understand the problem.

## Why this matters for context engineering
Pipeline and within-distribution work fits in one session with a thin spec. Novel R&D needs the full artifact hierarchy (`design_doc.md` → `roadmap.md` → `TODO.md` → `handoff.md`) because no single session holds the whole problem, and the model needs durable scaffolding to not drift.
