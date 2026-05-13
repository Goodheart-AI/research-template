# Distillation prompt template

Use this prompt structure to turn a pile of context into a prior-art memo. The output sections below are the contract — every distillation should produce all five.

---

## Required output sections

### 1. Classification

A flat list, one entry per input item. Format:

```
- [paper] Bricken et al. 2023, "Towards Monosemanticity" — claim: SAEs recover monosemantic features on a 1L transformer; method: top-k SAE on residual stream.
- [repo]  anthropics/sae-lens — implements SAE training + analysis; MIT.
- [blog]  Neel Nanda, "An Extremely Opinionated Annotated List of My Favourite Mech Interp Papers" — survey, ranked.
- [thread] @NeelNanda5 2024-02 — "feature splitting is a quirk of overcomplete SAE training, not a fundamental property."
- [note]  internal slack from $colleague — "we tried gated SAEs on 7B, MSE got 30% worse, gave up."
```

If a paper's claim doesn't fit on one line, the entry is too verbose — compress.

### 2. Cluster summary

Group entries into 3–7 sub-areas. Format per cluster:

```
**SAE training methods.** Top-k (Bricken 2023), gated (Rajamanoharan 2024), JumpReLU (Anthropic 2024). All target reconstruction-MSE / L0 tradeoff. Disagreement: whether L1 sparsity penalty causes feature shrinkage (Wright & Sharkey argue yes; Bricken disputes).
**Probe transfer.** Alain & Bengio 2016 (linear probes), Belrose 2023 (tuned lens transfers across layers, not models).
**...**
```

If you only have 1–2 entries in a cluster, ask whether it belongs in a neighboring cluster. Singletons survive only if they're load-bearing (e.g. the single counterexample to the field's consensus).

### 3. One-paragraph synthesis

3–6 sentences. What does the field collectively believe? Where are the open questions? Not a summary of each cluster — a synthesis *across* them. Example:

> The field has converged on SAEs as the standard tool for decomposing transformer activations into interpretable features, with active disagreement on the exact training objective (top-k vs gated vs L1) but consensus that overcomplete dictionaries are necessary. Probe-based methods are well-understood for single models but transfer poorly across model scales; Belrose's tuned lens works across layers within one model but not across model families. The open question — whether features identified via SAE at one scale predict features at another — sits at the intersection of these two literatures and is what motivates this project.

### 4. The gap

One paragraph. What is the user's research question NOT addressed by any source? This is the wedge. Be specific:

> None of these sources studies whether SAE features trained on a 1B model retain their identity when the same prompts are run through a 7B model from the same family. Bricken's work is confined to single-model studies; Belrose's tuned lens transfers between layers but not models; no public work isolates the "feature identity across scale" question. The gap is real and small enough to attack in one paper.

If you can't write this paragraph, the user's question is either already answered (point them at the closest source) or too vague to attack (push them back to `/interview`).

### 5. Strongest baseline to beat

One line. Format:

```
Baseline: Bricken 2023 monosemanticity scores (avg 0.71 on 1L gpt2). If we don't beat or robustly match this on the cross-scale probe task, we don't have a story.
```

This is the "if-not-this-then-no-paper" target. The user should leave with one number to chase.

### 6. Gotchas (extracted to docs/notes.md)

A separate block, not in the memo. Format:

```
## Gotchas surfaced 2026-05-13 from distill-context
- SAE training dataset shuffling: Anthropic's pipeline shuffles by sequence not token; naive token-level shuffles change the recovered features. (Bricken 2023, footnote 14.)
- Gated SAE on >1B: not in public code as of 2024-09 — DIY off the paper.
- "feature death" rate of 5–15% is expected at training end; don't debug it as a bug.
```

These are in-the-weeds traps that don't belong in design_doc but the next agent will hit.

---

## Worked example: 5-paper pile on "SAE feature interpretability"

Input (pretend the user pasted these):

1. Bricken et al. 2023, "Towards Monosemanticity"
2. Cunningham et al. 2023, "Sparse autoencoders find highly interpretable features in language models"
3. Rajamanoharan et al. 2024, "Improving Dictionary Learning with Gated Sparse Autoencoders"
4. Wright & Sharkey 2024, "Addressing feature suppression in SAEs"
5. Anthropic 2024 May, "Scaling Monosemanticity" (Claude 3 Sonnet)

Output:

```
## Prior Art (added 2026-05-13)

### Classification
- [paper] Bricken et al. 2023, "Towards Monosemanticity" — claim: SAEs recover monosemantic features on a 1L transformer; method: top-k SAE on residual stream.
- [paper] Cunningham et al. 2023 — claim: SAEs find interpretable directions in Pythia-70M and Pythia-410M; method: L1-penalized SAE.
- [paper] Rajamanoharan et al. 2024 — claim: gated SAEs match top-k MSE with simpler optimization; method: gated activation function.
- [paper] Wright & Sharkey 2024 — claim: L1 penalty causes feature suppression; method: theoretical + empirical analysis on synthetic data.
- [paper] Anthropic 2024-05 "Scaling Monosemanticity" — claim: SAEs recover meaningful features at Claude 3 Sonnet scale; method: top-k SAE on multiple layers.

### Cluster summary
- **SAE training objectives.** Top-k (Bricken, Anthropic 2024), L1 (Cunningham), gated (Rajamanoharan). Disagreement: Wright & Sharkey argue L1 systematically suppresses features; Bricken disputes. Gated approaches are partial responses to the suppression critique.
- **Scaling SAEs.** Bricken (1L), Cunningham (70M–410M), Anthropic 2024 (Claude 3 Sonnet, multi-billion). All three report that the method scales — but the *features themselves* are not directly compared across scales.
- **Interpretability claims.** All five claim recovered features are human-interpretable; only Cunningham and Anthropic 2024 attempt large-scale automated interpretation. Wright & Sharkey raise concerns about which features are spurious.

### Synthesis
The SAE literature has converged on overcomplete sparse dictionaries as the standard decomposition tool, with active methodological debate over training objectives (top-k vs L1 vs gated) and a settled empirical claim that the method scales from toy to frontier models. The disagreement is not about *whether* SAEs work but about whether L1-trained features faithfully represent the underlying computation or are biased by the penalty. No public work directly compares the same prompts' SAE features across model scales within a family.

### The gap
None of these sources isolates "feature identity across scale" — given two models in the same family at different sizes, do the SAE features recovered from prompts retain their meaning? Bricken/Cunningham/Anthropic each train SAEs at one scale and interpret in isolation. Wright & Sharkey questions whether features are stable under training-objective changes, but not under scale changes. Our research question — does linear probe on 1B-scale SAE features transfer to 7B-scale features of the same family — sits in this gap.

### Strongest baseline to beat
Cunningham 2023 reports 68% feature interpretability on Pythia-410M with L1-SAE. If we can't match this on the 7B probe-transfer task, we don't have a story.
```

Append to `docs/notes.md`:

```
## Gotchas surfaced 2026-05-13 from distill-context (SAE prior art)
- Bricken 2023 dataset shuffling: by sequence, not token. Naive token-shuffles change recovered features. (footnote 14.)
- Cunningham's L1 SAE has documented "feature death" at ~10% by training end — don't debug, expected.
- Anthropic 2024 paper does NOT release Claude 3 Sonnet SAE weights. Public replication will need open-weights model (Llama-3 family is closest).
- Wright & Sharkey's "suppression" result is on synthetic data — open question whether it transfers to real LM activations.
- Rajamanoharan's gated-SAE public code: github.com/google-deepmind/gated-sae, license Apache-2.0, but only tested up to 2B params.
```

---

## When the input is huge (>20k tokens)

Chain:
1. Split the input into chunks (one chunk per logical group — e.g. "papers", "threads", "notes").
2. Run the distillation prompt on each chunk; output goes to a scratch file under `docs/notes-scratch-<timestamp>/`.
3. Synthesize across the scratch outputs in a final pass — same five sections, but the inputs are the per-chunk classifications/clusters.
4. Delete the scratch files after the final memo is committed.

Don't try to fit a 100k-token pile into one prompt. The synthesis quality collapses past ~25k of input.
