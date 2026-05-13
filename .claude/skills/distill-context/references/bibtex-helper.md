# BibTeX helper — converting URLs / DOIs to citation entries

This skill optionally appends BibTeX entries to `docs/paper/refs.bib` after distilling a pile of context. Only do this when the user opts in (the bibliography is downstream — most projects don't need it until they're writing up).

## Where entries go

- File: `docs/paper/refs.bib`. Create it if absent (one-line header comment `% Bibliography for {{PROJECT_NAME}}`, then entries).
- Append, don't rewrite. Check for duplicate citekeys before adding.

## Citekey convention

`firstAuthorYearKeyword` — all lowercase, no punctuation, keyword is the first content word of the title that isn't a stopword.

Examples:
- Bricken et al. 2023, "Towards Monosemanticity" → `bricken2023monosemanticity`
- Cunningham et al. 2023, "Sparse autoencoders find highly interpretable features…" → `cunningham2023sparse`
- Rajamanoharan et al. 2024, "Improving Dictionary Learning with Gated Sparse Autoencoders" → `rajamanoharan2024gated`
- Anthropic 2024 May, "Scaling Monosemanticity" (org as author when no individual lead) → `anthropic2024scaling`

If two papers collide (same first author + year + keyword), append a letter: `bricken2023monosemanticitya`, `bricken2023monosemanticityb`.

## Conversion paths by source

### arxiv

Easiest: the arxiv abstract page has a "BibTeX" link at the bottom-right that produces a citation directly.

CLI alternatives:
```bash
# Using arxiv2bibtex (no install): just paste the arxiv ID into arxiv2bibtex.com
# Or with the arxiv-bibtex CLI:
pipx install arxiv-bibtex && arxiv-bibtex 2309.08600

# Or via the arxiv API + a one-liner (no extra deps):
curl -s "https://export.arxiv.org/abs/2309.08600" | grep -A 30 "bibtex"
```

Rewrite the citekey to match the project convention (the default arxiv citekey is the arxiv ID, which is opaque).

### DOI (journal papers)

```bash
curl -LH "Accept: application/x-bibtex" "https://doi.org/10.1145/3531146.3533231"
```

This returns a BibTeX entry directly. Rewrite the citekey if needed.

### Semantic Scholar

For papers with an S2 ID:

```bash
curl -s "https://api.semanticscholar.org/graph/v1/paper/<paperId>?fields=externalIds,title,authors,year,venue" | jq .
```

Or use the Semantic Scholar paper page — its "Cite" button produces BibTeX.

### Blog posts / threads (not really bibtex-able)

Use a `@misc` entry:

```bibtex
@misc{nanda2024featuresplitting,
  author = {Neel Nanda},
  title  = {Feature splitting is a quirk of overcomplete SAEs},
  year   = {2024},
  note   = {Twitter thread, \url{https://x.com/NeelNanda5/status/...}},
}
```

Threads, blog posts, and internal notes don't really belong in `refs.bib`. Prefer to surface them in `docs/notes.md` only — the bibliography is for things that have stable URLs you'd cite in the paper.

### Repos (anthropics/sae-lens, etc.)

Same pattern as misc:

```bibtex
@misc{anthropic2023saelens,
  author = {{Anthropic}},
  title  = {SAE Lens: Sparse Autoencoder Library},
  year   = {2023},
  note   = {\url{https://github.com/anthropics/sae-lens}},
}
```

Only add a repo to refs.bib if it's being cited as a software artifact in the paper. Otherwise leave it as a reference in AGENTS.md `§References` (populated by `/warm-start`).

## Quality checks before commit

1. **No duplicate citekeys.** `grep -c "^@" docs/paper/refs.bib` should equal `grep -c "^  *title" docs/paper/refs.bib` if you're sane.
2. **All entries have year, author, title.** Anything else is optional but `venue` / `journal` / `eprint` helps later.
3. **Citekey matches convention.** Reject opaque arxiv-ID citekeys; rewrite them.
4. **No raw URLs in the title.** They go in `note` or `url` fields.

## When to skip BibTeX

If the user has no paper yet, skip it. Carrying a refs.bib through the de-risk phase is overhead. The skill's default behavior is *ask before adding* — the bibliography earns its place when there's actual prose referencing it.
