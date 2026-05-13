# License allowlist for `/warm-start`

Reference repos vary wildly in license. Cloning is cheap; *porting code* from them changes the legal status of your project. This file is the rule set.

## How to detect the license

GitHub exposes the SPDX identifier via API:

```bash
gh api repos/<owner>/<repo>/license --jq .license.spdx_id
```

That returns one of `MIT`, `Apache-2.0`, `BSD-3-Clause`, `GPL-3.0`, `NOASSERTION`, `null`, etc. **If the API returns `null` or `NOASSERTION`**: GitHub didn't detect a standard LICENSE file. Treat as `Reject` and ask the user whether to override.

For non-GitHub hosts (GitLab, Codeberg, HuggingFace Hub): clone first, then read `LICENSE` / `COPYING` / `LICENSE.md` from the repo root. If absent: `Reject`.

## Whitelist (copy code freely, with attribution)

These are permissive licenses. Porting code does not change your project's license. Attribution is still required (see Attribution Norms below).

- **MIT** — most permissive. Single attribution line satisfies.
- **Apache-2.0** — MIT-equivalent for practical purposes, plus a patent grant. Preserve their `NOTICE` file if present.
- **BSD-3-Clause** — same. Preserve copyright notice + the "no endorsement" clause if you redistribute.
- **BSD-2-Clause** — same as 3-clause, fewer obligations.
- **MPL-2.0** — file-level copyleft. Modifications to MPL-licensed *files* must remain MPL, but you can mix freely with permissive code in *other* files. Treat as whitelist *for whole-file copy*; treat as greylist *for partial copy into a non-MPL file*.
- **ISC** — MIT-equivalent.
- **Unlicense / CC0** — public domain dedication. No attribution legally required, but include it anyway (norm in research).

## Greylist (reference only — do not paste code)

These are *copyleft* licenses. Copying any non-trivial code makes your downstream code subject to the same license. For a research repo that we may want to ship under MIT or keep proprietary, this is usually unacceptable.

- **GPL-2.0**, **GPL-3.0** — strong copyleft. Touching their code GPLs your whole project.
- **LGPL-2.1**, **LGPL-3.0** — weaker (you can *link* freely, but modifications to LGPL files remain LGPL). Still treat as reference-only for the warm-start workflow; you don't get to modify+repackage.
- **AGPL-3.0** — strongest. The viral clause triggers on *network use*, not just distribution.

**Rule for greylist:** clone is fine (reading is allowed). Do NOT paste lines into `src/`. Treat the repo as a *conceptual* reference — read it, learn the architecture, write your own implementation from scratch. The summary in `_summary.md` should note "License: GPL-X — reference only, do not port" in the Caveats section.

## Reject (do not clone unless user explicitly overrides)

- **No LICENSE file** (API returns `null` / `NOASSERTION`) — default is "all rights reserved". You don't have permission to clone for any purpose, let alone port.
- **Proprietary** / custom licenses with field-of-use restrictions (e.g. "non-commercial only", "academic use only") — incompatible with most projects. Read carefully; if in doubt, refuse.
- **"View source" or "Read-only" licenses** — some research labs ship code under a license that allows reading but not running or copying. Refuse.
- **Source-available with patent claims** — some recent licenses (BSL, SSPL, Elastic License) restrict commercial use. Refuse for any project that may be commercialized.

If a user invokes `/warm-start` with a Reject URL, refuse and surface the license name. The user can override with explicit confirmation ("yes, clone for reading only, do not port") — in that case, log the override in `docs/notes.md` so it's auditable later.

## Attribution norms

Every commit that ports code from a reference repo MUST mention the source in its commit message. Pattern:

```
src(<area>): port <thing> from <ref-name>

Adapted from <full-url>@<commit-sha> (<license>).
Path: <their-path> → <our-path>.
Changes: <one-line summary of what we changed>.
```

Example:

```
src(activations): port ActivationRecord from transformer-debugger

Adapted from openai/transformer-debugger@e2b9f3c (MIT).
Path: neuron_explainer/activations/activation_records.py → src/sae_probe/activations.py.
Changes: switched to numpy arrays (was torch tensors); added typed serialization.
```

This is required even for whitelisted licenses. Why:
- Reproducibility — future agents (and reviewers) can trace where a pattern came from.
- Legal hygiene — MIT requires the copyright notice be preserved.
- Norms — research code thrives on attribution; not attributing is rude even when not legally required.

If you port multiple small things from the same source in one commit, list them all. Don't squash attribution.

## Edge cases

- **Multi-license repos** (e.g. "this code is MIT, but the data/ directory is CC-BY-NC"): treat the directory you're porting from, not the repo root. Clone is fine; the summary should call this out.
- **Forks** (e.g. you clone `our-fork/their-repo`): the license is whatever the fork uses, not the upstream. Check via `gh api` on the fork URL.
- **Dual-licensed** (MIT *or* GPL): pick the permissive one.
- **License changed mid-history**: the license that applies is the one at the cloned commit. Pin the commit in the summary so this is auditable.
