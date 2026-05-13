# Customization Guide

End-to-end walkthrough: how to take a fresh clone of this template to a project that's ready for its first experiment in about 15 minutes. Also covers the moves you make later: adding a skill, slimming the library when your project pivots, warm-starting from someone else's repo, and digesting a pile of prior art into a usable memo.

## Section 1. The 15-minute path

The whole flow is two commands and a chat.

```bash
gh repo create sae-probe-transfer-study --template goodheart-ai/research-template
cd sae-probe-transfer-study

./scripts/bootstrap.sh \
  --name "SAE Probe Transfer Study" \
  --slug "sae-probe-transfer" \
  --mission "test whether sparse-autoencoder features transfer across base/instruct model pairs" \
  --description "Probing transfer of SAE features across Llama-3-8B base/instruct."

claude
> /init-project
```

Example transcript (compressed):

```
> /init-project
ok, AGENTS.md has the bootstrap placeholders filled. running step 2.

step 2: /interview. I'll ask you 8 questions.

Q1: what's the research question, in one sentence?
> do SAE features trained on Llama-3-8B-base recover the same concepts when probed on Llama-3-8B-instruct?

Q2: pipeline / within-distribution / novel?
> within-distribution. baseline is well-studied; we're varying the model pair.

Q3: what does "it works" look like quantitatively?
> >=70% of base SAE features have a measurable probe in instruct, with cosine sim >0.6 on average.

Q4: domain? (interp / evals / governance / agency / generic)
> interp

[Q5-Q8 continue: prior art, planned methods, key references, anti-success criteria]

drafting docs/design_doc.md and docs/roadmap.md. committing each.

step 4: warm-start? any reference codebases?
> https://github.com/anthropic-ai/saes-paper-repro, https://github.com/EleutherAI/sae

cloning both into references/, writing _summary.md per repo, updating AGENTS.md §References.

step 5: do you have a pile of papers to distill?
> yes, see ~/Downloads/sae-bibliography.md (12 papers + 3 blog posts)

running /distill-context. 5 clusters identified. appending to design_doc.md §Prior Art.

step 6: curate skill library to interp + within-distribution?
> yes

archiving 3 skills (evals/, governance/, agency-specific bits) and 1 hook to docs/{skills,hooks}-archive/.

step 7: final AGENTS.md pass.
step 8: ready. suggested next action: /derisk to find the cheapest first experiment.

git log:
  chore(curate): archive 3 skills + 1 hook for within-distribution/interp
  lit: distilled prior-art memo from 15 sources
  warm-start: pulled saes-paper-repro, sae into references/
  docs(agents): final init pass
  docs: substitute interview placeholders
  docs(roadmap): drafted from interview
  docs(design_doc): drafted from interview
  chore: initialize SAE Probe Transfer Study from ai-safety research template
```

That's the whole flow. Total wall time: 10-15 minutes of conversation plus a few minutes of background clones and edits.

## Section 2. What `/init-project` does step-by-step

The wizard runs 8 steps and produces one commit per major step so `git log` reads like savegames.

| Step | What runs | Files written |
|------|-----------|---------------|
| 1. Sanity check | Confirm `bootstrap.sh` ran (no leftover `{{PROJECT_NAME}}`). Abort if not. | none |
| 2. Interview | `/interview` inline. 8 questions: question, project type, success criteria, domain, prior art, methods, references, anti-success. | `docs/design_doc.md`, `docs/roadmap.md` (two commits) |
| 3. Placeholder fill | Substitute `{{RESEARCH_QUESTION}}`, `{{PROJECT_TYPE}}`, `{{PAPER_TITLE_PLACEHOLDER}}`, `{{CLAIMS_PLACEHOLDER}}` from interview answers. | `docs/design_doc.md`, `docs/paper/paper.md` |
| 4. Warm-start | Optional. `/warm-start <urls>` for 1-3 reference repos. Skips if user says no. | `references/<name>/`, `references/<name>/_summary.md`, AGENTS.md §References |
| 5. Distill | Optional. `/distill-context` if user has a pile of papers/threads/notes. | `docs/design_doc.md` §Prior Art, `docs/notes.md` |
| 6. Curate | Optional. `/curate-template` to archive irrelevant skills/hooks. | `docs/skills-archive/`, `docs/hooks-archive/`, `.claude/settings.json` |
| 7. Final AGENTS pass | Re-read AGENTS.md, tighten any stale sections, confirm §1-3 are full. | `AGENTS.md` |
| 8. Ready summary | Print what's set up, what's archived, suggested next action (`/derisk`). | none |

Anything skipped (warm-start, distill, curate) leaves the relevant skill available to re-run later: `/warm-start <url>` when you discover a new reference; `/curate-template` after a project pivot.

## Section 3. Adding a new skill

### When to make one

The 2x rule, from `docs/agent-skills-guide.md`: the **second** time you write the same prompt scaffold by hand, encode it. Once is a one-off. Twice is a pattern. The third time should be one command, not a re-typed wall of context.

Don't make a skill for generic advice ("write tests"), one-shot tasks, or anything that's really just a doc. Skills encode workflows: a sequence of steps with a clear trigger and output.

### How to scaffold one

Use `/skill-creator`. It writes `.claude/skills/<name>/SKILL.md` with the right frontmatter and a procedure stub.

You MUST set the three manifest fields. The curation system reads them.

```yaml
---
name: probe-fit
description: Fit a linear probe on SAE activations, with the standard accuracy/CE-loss/sparsity reporting pattern.
when_to_use: When you have SAE activations and a labeled probe task. Common in interp work.
user-invocable: true
domain: interp                          # core | research-method | lit | interp | evals | governance | agency | infra
project_types: [within-dist, novel]     # any subset of: pipeline | within-dist | novel
criticality: medium                     # core | high | medium | low. core skills are never archived.
---
```

`/skill-creator` prompts you for `domain`, `project_types`, and `criticality` when scaffolding. Defaults if you skip: `research-method`, `[pipeline, within-dist, novel]`, `medium`.

### Submitting a skill upstream

If a skill you wrote is general enough that other research projects would want it, propose it upstream. Open a PR against `goodheart-ai/research-template` with this template in the description:

```markdown
## What this skill does
One paragraph. What workflow does it encode?

## When does it trigger
Plain-English description of the trigger. Examples of user prompts that should invoke it.

## Why upstream
- Used it >=3 times across 2+ projects (this is the bar)
- Generalizes beyond my specific domain (or: extends an existing skill's coverage)
- Documented anti-patterns and at least one worked example

## Manifest fields
- domain:
- project_types:
- criticality:

## Worked example
Inline transcript of one invocation, abbreviated.
```

The bar for upstream is: used >=3 times, across 2+ projects, with worked examples. Skills that are only ever used in your project belong in your project's `.claude/skills/`.

## Section 4. Curating the skill library

`/curate-template` slims `.claude/skills/` and `.claude/hooks/` to only what your project actually uses. Auto-discovery in Claude Code surfaces every skill in your repo; pruning the irrelevant ones reduces context pollution and keeps routing accurate.

### Show mode

```
/curate-template show
```

Prints two tables: **Active** (skills under `.claude/skills/`, hooks registered in `.claude/settings.json`) and **Archived** (skills under `docs/skills-archive/`, hooks under `docs/hooks-archive/`). Read-only; no file moves. Run it before re-curating or when you pick up a partially-curated repo and want to see the state.

### Curate mode (default)

```
/curate-template
```

Reads every skill's frontmatter and the hook manifest, asks for your project type and domain (prefilled from `docs/design_doc.md` if `/interview` already ran), shows the candidate-for-archive list as a table, and asks for confirmation before moving anything. Files move via `git mv` so history follows.

### Restore mode

```
/curate-template restore probe-fit
```

Moves `<name>` back from archive to its original location. For hooks, also re-registers the entry in `.claude/settings.json` under the correct event (PreToolUse / PostToolUse / SessionStart / Stop) using the manifest as ground truth. Commit: `chore(curate): restore probe-fit`.

### Manual restore

If you know exactly what you want and don't want the wizard, you can `git mv` directly:

```bash
git mv docs/skills-archive/probe-fit/ .claude/skills/probe-fit/
git commit -m "chore: restore probe-fit skill manually"
```

For hooks you'll also need to add the entry back to `.claude/settings.json` by hand.

### When to re-curate

- **Project pivots.** If your domain shifts from `interp` to `evals`, the skills you need shift too. Re-run `/curate-template` and confirm the new pruning.
- **You realize you archived something you actually need.** Use `restore`, don't fight the wizard.
- **You've added several new skills.** Curate once more so the active set stays tight.

Archive directories: `docs/skills-archive/<name>/` and `docs/hooks-archive/<file>.py`. The archive is not a graveyard; it's a parking lot.

## Section 5. Warm-starting from an existing codebase

The Mila Quebec line: "Empty repo equals huge generation space. Find the closest repo and start there." `/warm-start` is the structured version of that move.

```
/warm-start https://github.com/anthropic-ai/saes-paper-repro
```

Flow: license check, shallow clone into `references/<name>/`, structured analysis written to `references/<name>/_summary.md`, AGENTS.md §References updated with a one-liner and the source URL, dated entry in `docs/notes.md` capturing the synthesis across repos, one commit.

### Licensing

`references/license-allowlist.md` (in this template) is the canonical rules file. The one-paragraph version: MIT / Apache-2.0 / BSD are safe to clone and port from with attribution. GPL / AGPL / LGPL trigger a warning because porting code makes your downstream same-licensed. No LICENSE file or proprietary "view-source" code is refused unless you explicitly override. Every commit that ports code from a reference MUST mention the source repo + commit hash in its message; future bisects need this trail.

### "Files worth porting" is informational, not directive

`_summary.md` flags files in the reference that *might* be worth porting. Treat it as a tip, not an order. The point of warm-start is **architectural context** so your code doesn't get hallucinated from scratch. It is not a directive to copy files in. As the Mila blog puts it: "Change the few lines you actually need. Don't refactor it. It's a reference, not your codebase." Decide for yourself what's worth porting and do it as a separate, deliberate commit that attributes the source.

## Section 6. Distilling a context pile

When you start a project with a folder of papers, a long Slack thread, or scattered notes, `/distill-context` turns it into a structured prior-art memo. Cite the **idea**, not the person. Distill, don't dump.

```
/distill-context ~/research/sae-bibliography.md
```

Inputs accepted: inline paste, or a path to a markdown / text file. Cap is ~20k tokens per invocation; larger piles get chunked and synthesized across chunks.

What gets written where:
- `docs/design_doc.md` §Prior Art (new subsection, inserted after §Broader Context, before §Project Type). Per-cluster bullet list, one-paragraph synthesis, "Gap" paragraph, "Strongest baseline to beat" line.
- `docs/notes.md` (dated block). In-the-weeds traps that don't belong in the design doc: e.g. "Anthropic's SAE paper shuffles dataset by sequence not token: gotcha if you reproduce naively."
- `docs/paper/refs.bib` (optional, opt-in). Created if absent. See the skill's `references/bibtex-helper.md` for citekey conventions.

### Clustering

Aim for 3-7 clusters. Group sources by sub-area (e.g. "SAE training", "probe transfer", "circuit discovery"). Collapse singletons unless they're load-bearing. If you've only got one source, this skill is overkill: read the paper directly, or run `/literature-review`.

### Surfacing disagreements

When two sources disagree, that's their own bullet. Disagreements are the most informative input to the gap analysis: they tell you where the open question lives.

## Section 7. Re-running setup

If the first init produced something you don't love, almost everything is reversible.

### Reversible

- **Curation.** `/curate-template restore <name>` or `git mv` directly. Archive is parking, not deletion.
- **Distillation.** `docs/design_doc.md` §Prior Art is just a section; edit or delete it. `refs.bib` is a normal text file.
- **Warm-start.** `rm -rf references/<name>/` (or `git rm -r`). Also remove the AGENTS.md §References bullet. The shallow clone has no special status.
- **Mission, description, slug.** Just edit `AGENTS.md` and `README.md` directly. They're plain markdown.
- **Project type.** Edit `docs/design_doc.md` §Project Type, then re-run `/curate-template` so the skill library matches.

### Not directly reversible (but cheap to redo)

- **Bootstrap's git history.** The first commit message is templated with your project name. If you want to change the name, edit subsequent commits or accept the original commit's wording as historical. The actual project name lives in `AGENTS.md` and `pyproject.toml` and changes there propagate everywhere that matters.
- **`uv sync` results.** If you change the slug after sync, `uv.lock` references the old slug. Re-run `uv sync` after updating `pyproject.toml`.

### If init goes badly enough to start over

```bash
cd ..
rm -rf <project-dir>
gh repo create <project-dir> --template goodheart-ai/research-template
# back to step 1
```

Throwing the project away and re-cloning takes 30 seconds. The bootstrap commit is the only thing you'd lose, and the interview answers are still in your head. Don't fight a bad init; redo it.
