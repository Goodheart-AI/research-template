# What to extract — the inventory checklist

Run each section against the path. Record findings in working memory. Aggregate into `docs/codebase-patterns.md` at the end — not as you go.

## 1. Entry points — what does this repo actually run?

```bash
find . -name "main.py" -o -name "run_*.py" -o -name "train_*.py" -o -name "eval_*.py" -maxdepth 3
find . -name "Makefile" -o -name "justfile" -o -name "tasks.py" -maxdepth 2
cat pyproject.toml | grep -A 20 '\[project.scripts\]'
cat README.md | grep -E '^(##|\s*\$|\s*python|\s*uv run|\s*make)' | head -40
```

Outputs: the 1–5 commands a user actually runs. If `README` and `Makefile` disagree, flag the drift.

## 2. Module boundaries — what's a package vs a script vs a one-off?

```bash
tree -L 2 -d -I '__pycache__|.venv|.git|node_modules'
find . -maxdepth 3 -name "__init__.py" | wc -l
```

For each top-level module, who imports it?

```bash
for mod in $(ls src/ 2>/dev/null || ls .); do
  count=$(grep -r "from $mod" --include="*.py" . | wc -l)
  echo "$count  $mod"
done | sort -n
```

Modules with `0` inbound imports + no entry-point usage are cruft candidates. Don't delete — flag.

## 3. Config conventions — where do hyperparams live?

```bash
find . -name "*.yaml" -o -name "*.toml" -o -name "*.json" -maxdepth 3 | grep -vE '(\.venv|node_modules|\.git)'
grep -rE "argparse|typer|click|hydra|@dataclass" --include="*.py" -l | head
```

Decide which of: argparse, typer, Hydra, plain dataclass, env vars, YAML. If three coexist, that's a finding.

## 4. Data flow — input → preprocess → model → eval → output

Trace one example end-to-end. Where is data loaded? Where does the train/val/test split happen? Where does eval execute? Are splits explicit, or "first 90% / last 10%" implicit-and-bad?

```bash
grep -rE "load_dataset|read_csv|read_parquet|from_pretrained|DataLoader" --include="*.py" -l
grep -rE "train_test_split|val_split|test_split|holdout|heldout" --include="*.py"
```

## 5. Test patterns — does this repo have a verification harness?

```bash
ls tests/ 2>/dev/null
find . -name "test_*.py" -o -name "*_test.py" -maxdepth 4 | head
cat .github/workflows/*.yml 2>/dev/null | grep -E "pytest|ruff|mypy|uv run"
```

Note: are tests real (assert real outputs) or smoke (assert nothing crashes)? `grep -rE "assert True|assert.*is not None$" tests/` is a fast smell check.

## 6. Live vs cruft

```bash
git log --since='1 month ago' --name-only --pretty=format: | sort -u | head -50    # touched recently
git log --since='6 months ago' --until='1 month ago' --name-only --pretty=format: | sort -u   # touched then dropped
```

Files touched-then-dropped + no inbound imports = strong cruft candidates. Flag, don't delete.

## 7. Data splits — the highest-bug-surface section (AI-safety lens)

```bash
grep -rE "train|val|test|heldout|holdout" --include="*.py" -n | grep -iE "split|seed|random_state"
grep -rE "seed\s*=\s*[0-9]+" --include="*.py" -n          # are seeds pinned?
ls evals/ data/ 2>/dev/null
```

Questions to answer:
- Where is the split defined?
- Is the seed pinned in code or "whatever NumPy defaults to"?
- Is the held-out set actually held out, or has it been grepped during development?
- Are eval prompts/templates committed, or fetched live at runtime (capability uplift surface)?

Eval contamination starts here. This is what `/grill-with-docs` Q4 will trace back to.

## 8. Model IDs — fail-loud sweep

```bash
grep -rEn "(claude-[0-9a-z\.\-]+|gpt-[0-9a-z\.\-]+|gemini-[0-9a-z\.\-]+|o[1-4]-[a-z0-9\-]+|llama-[0-9a-z\.\-]+|qwen[0-9a-z\.\-]+|mistral-[0-9a-z\.\-]+)" --include="*.py" --include="*.ts" --include="*.json" .
```

Every literal outside `config/models.json` is a finding. Routes to `/golden-principles-audit` after this skill.

## 9. Reward-hacking surface

```bash
grep -rEn "try:\s*$" --include="*.py" -A2 . | grep -B1 -E "except.*:\s*(pass|continue|return None|return\s*$)"
grep -rEn "synthetic_data|mock_response|fake_|placeholder_|FAKE_|DUMMY_" --include="*.py" .
grep -rEn "#\s*(TODO|FIXME|HACK|XXX)" --include="*.py" . | head -30
grep -rEn "assert True\b|assert 1\s*==\s*1" --include="*.py" .
```

Each hit is a candidate. Flag with `path:line` in `docs/codebase-patterns.md` § Known traps.

## 10. Reference paper anchor (mini)

Is `docs/paper/paper.md` present? If yes:
- Read the methods section.
- For each method named in the paper, does a code module/script/function name match?
- If a paper method has no code implementation → flag.
- If a code module isn't justified by any paper method → flag.

This is the cheap version. The full pass is `/anchor-paper-to-code`.

## Output shape — `docs/codebase-patterns.md` (one page, terse)

```
# Codebase patterns — [repo name]

## Entry points
- `path:line` — what it does.

## Module boundaries
- `src/foo/` — used by [callers]. Load-bearing.
- `src/bar/` — no inbound imports, last touched [date]. Cruft candidate.

## Config conventions
- Hyperparams live in `config/*.yaml`, loaded via Hydra in `train.py:42`.

## Data flow
- Load: `data/loader.py:load()` → splits at `data/split.py:23` (seed pinned `path:line`).
- Eval: `eval/run.py:main()` reads `evals/heldout/`.

## Test patterns
- `tests/test_*.py`, pytest, `uv run pytest` in CI (.github/workflows/test.yml).

## Known traps (for /golden-principles-audit)
- `path:line` — silent fallback, swallows `RuntimeError`.
- `path:line` — hardcoded `claude-3-5-sonnet-20241022` literal.
- `path:line` — `synthetic_data = [...]` used in test (real path never wired).

## Drift flags (vs docs/paper/paper.md)
- Paper method "X" — no code module.
- Code module `y/` — not justified by paper.
```
