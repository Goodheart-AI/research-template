---
name: distill-context
description: Take a wall of context (papers, threads, raw notes, URLs) and distill into a structured prior-art memo in docs/design_doc.md §Prior Art plus initial gotchas in docs/notes.md.
when_to_use: At project init when you have a folder of papers / a long thread / scattered Slack notes about the area but no synthesis. Or mid-project when you've collected new prior art and need to integrate it.
user-invocable: true
argument-hint: "<paste content inline, or path to a markdown/text file>"
domain: lit
project_types: [novel, within-dist]
criticality: medium
---

# Purpose
Turn a pile of unstructured context — papers, repos, threads, scattered notes — into a useful prior-art memo. Cite the *idea*, not the person. Distill, don't dump.

# Read first
- `references/distill-prompt.md` — the structured distillation prompt + worked example
- `references/bibtex-helper.md` — converting arxiv URLs / DOIs to BibTeX citekeys

# Workflow
1. **Receive context.** Either inline paste or a path argument. If a path: read the file. Cap input at ~20k tokens — if larger, split into chunks and chain (distill each chunk, then synthesize across).
2. **Classify each entry.** Per item: paper / repo / blog post / thread / personal note. For papers: extract title, authors, year, claim, method.
3. **Cluster.** Group entries by sub-area (e.g. "SAE training", "probe transfer", "circuit discovery"). Aim for 3–7 clusters; collapse singletons unless they're load-bearing.
4. **Identify the gap.** What is the user's research question NOT addressed by any of these? Where do sources disagree? What's the strongest baseline to beat ("if we don't beat this, we don't have a story")?
5. **Write the prior-art memo.** Append to `docs/design_doc.md` under a new `## Prior Art` subsection (insert after `## Broader Context`, before `## Project Type`). Format: per-cluster bullet list → one-paragraph synthesis → "Gap" paragraph → "Strongest baseline to beat" line.
6. **Surface gotchas to `docs/notes.md`.** In-the-weeds traps that don't belong in the design doc (e.g. "Anthropic's SAE paper shuffles dataset by sequence not token — gotcha if you reproduce naively"). Date-stamped block.
7. **Optionally update `docs/paper/refs.bib`** (only if user opts in). Create the file if absent. See `references/bibtex-helper.md` for citekey conventions and fetch commands.
8. **Commit.** `git add -A && git commit -m "lit: distilled prior-art memo from <N> sources"`.

# Rules
- Distill, don't dump. A bullet that just repeats a paper's abstract is failure.
- Tone is research-flavored: claims separated from evidence; uncertainty marked explicitly.
- Never write into `docs/paper/paper.md` directly — the paper is downstream of design_doc.
- If the pile is single-source (one paper), this skill is overkill — point the user at `/literature-review` or just have them read it.
- Surface disagreements between sources as their own bullet — they're the most informative input to the gap analysis.

# Anti-patterns
- Citing the person rather than the idea ("As Bricken et al. show…" → "Sparse autoencoders recover monosemantic features at ~10k features per residual stream layer (Bricken 2023)").
- Treating recency as importance — a 2020 paper that nailed the question still wins.
- Skipping the gap paragraph because "it's obvious" — write it out; the act of writing it is the value.
- Pulling in everything the user pasted. Cut entries that don't earn their place in the memo.
