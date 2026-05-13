#!/usr/bin/env python3
"""Manual-invocation engine for the `/golden-principles-audit` skill.

Runs five categories of mechanical drift checks over the research-template repo
and writes a severity-sorted Markdown report under `docs/agent-learnings/`. The
skill orchestrates this script; this script *only* reports — it never edits.

Categories:
  1. AGENTS.md drift           (length, stale pointers, orphan skills)
  2. Artifact-hierarchy drift  (notes.md, handoff.md, experiment index, CHANGELOG)
  3. Paper ↔ code drift signal (result-vs-experiment counts, anchor freshness)
  4. Reward-hacking surface    (silent excepts, mock data, hardcoded models, …)
  5. CONTEXT.md / ADR coherence (undefined terms, ADR index gaps)

Severity: P0 blocks shipping, P1 fix-soon, P2 style. See
`.claude/skills/golden-principles-audit/references/audit-checklist.md` for the
canonical thresholds — this engine implements them.

CLI:
    uv run python .claude/hooks/golden_principles_gc.py
    uv run python .claude/hooks/golden_principles_gc.py --category reward
    uv run python .claude/hooks/golden_principles_gc.py --output /tmp/report.md

Exit 0 always. Failures inside category checks degrade gracefully — a missing
ripgrep, missing file, or unreadable directory becomes a P2 "skipped" line, not
a crash.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Types

Severity = str  # "P0" | "P1" | "P2"

CATEGORIES = ("drift", "hierarchy", "paper", "reward", "context")

EXCLUDE_DIRS = (
    ".claude",
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    ".model-cache",
)

# rg glob excludes (kept in sync with audit-checklist.md).
_RG_EXCL_GLOBS = (
    "-g",
    "!.claude/**",
    "-g",
    "!.git/**",
    "-g",
    "!.venv/**",
    "-g",
    "!__pycache__/**",
    "-g",
    "!node_modules/**",
    "-g",
    "!tests/test_*",
    "-g",
    "!.model-cache/**",
)


@dataclass
class Finding:
    severity: Severity
    category: str
    message: str
    hint: str = ""
    path: str = ""
    line: int | None = None

    def line_for_report(self) -> str:
        anchor = self.path
        if anchor and self.line is not None:
            anchor = f"{anchor}:{self.line}"
        if anchor:
            return f"- [{self.category}] {self.message} — `{anchor}`. {self.hint}".rstrip()
        return f"- [{self.category}] {self.message}. {self.hint}".rstrip()


@dataclass
class AuditState:
    root: Path
    findings: list[Finding] = field(default_factory=list)
    rg_available: bool = False
    next_actions: set[str] = field(default_factory=set)

    def add(self, finding: Finding) -> None:
        self.findings.append(finding)


# ---------------------------------------------------------------------------
# Helpers


def _find_repo_root(start: Path) -> Path:
    here = start.resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "AGENTS.md").is_file() and (candidate / "config" / "models.json").is_file():
            return candidate
    raise RuntimeError(
        f"Could not find repo root (AGENTS.md + config/models.json) walking up from {here}."
    )


def _run_rg(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str] | None:
    """Run ripgrep, returning the completed process or None if rg is unavailable."""
    if not shutil.which("rg"):
        return None
    try:
        return subprocess.run(
            ["rg", *args],
            cwd=str(cwd),
            check=False,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None


def _python_files(root: Path) -> list[Path]:
    """Iterate .py files inside the repo, honoring EXCLUDE_DIRS and tests/test_*."""
    out: list[Path] = []
    for path in root.rglob("*.py"):
        rel_parts = path.relative_to(root).parts
        if not rel_parts:
            continue
        if any(part in EXCLUDE_DIRS for part in rel_parts):
            continue
        name = rel_parts[-1]
        if rel_parts[0] == "tests" and name.startswith("test_"):
            continue
        out.append(path)
    return out


def _safe_relpath(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _line_count(path: Path) -> int | None:
    text = _read_text(path)
    if text is None:
        return None
    return text.count("\n") + (0 if text.endswith("\n") or not text else 1)


def _git_log_count(root: Path, args: list[str]) -> int | None:
    try:
        result = subprocess.run(
            ["git", "log", *args, "--oneline"],
            cwd=str(root),
            check=False,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return sum(1 for line in result.stdout.splitlines() if line.strip())


def _file_mtime_age_days(path: Path) -> float | None:
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None
    return (datetime.now().timestamp() - mtime) / 86400.0


# ---------------------------------------------------------------------------
# Category 1 — AGENTS.md drift


def _audit_drift(state: AuditState) -> None:
    agents_md = state.root / "AGENTS.md"
    if not agents_md.is_file():
        state.add(
            Finding(
                severity="P1",
                category="drift",
                message="AGENTS.md missing",
                hint="Create a ≤100-line map of the project.",
            )
        )
        return

    lines = _line_count(agents_md)
    if lines is not None and lines > 100:
        state.add(
            Finding(
                severity="P1",
                category="drift",
                message=f"AGENTS.md is {lines} lines (target ≤100)",
                hint="Map, not manual — push detail into docs/ or .claude/skills/.",
                path="AGENTS.md",
            )
        )
        state.next_actions.add("Compact AGENTS.md (target ≤100 lines)")

    text = _read_text(agents_md) or ""
    pointer_re = re.compile(r"`?((?:\.claude/skills|docs)/[\w./\-]+)`?")
    seen_pointers: set[str] = set()
    # Markers indicating a path is a runtime/output artifact, not a template file.
    # Skip these to avoid false-positive "missing file" findings.
    runtime_markers = (
        "→",
        "(per-TODO",
        "(per-task",
        "created by",
        "output of",
        "produces",
        "seeds ",
    )
    for match in pointer_re.finditer(text):
        rel = match.group(1).rstrip(".,;:)")
        if rel in seen_pointers:
            continue
        seen_pointers.add(rel)
        # Skip template placeholders (NNNN, *) and glob patterns.
        if "NNNN" in rel or "*" in rel or "<" in rel:
            continue
        target = state.root / rel
        if target.exists():
            continue
        # Inspect the line containing the match for runtime-artifact markers.
        line_start = text.rfind("\n", 0, match.start()) + 1
        line_end = text.find("\n", match.end())
        if line_end == -1:
            line_end = len(text)
        line_text = text[line_start:line_end]
        if any(marker in line_text for marker in runtime_markers):
            continue  # mentioned as an output/produced file, not a missing one
        line_no = text.count("\n", 0, match.start()) + 1
        state.add(
            Finding(
                severity="P1",
                category="drift",
                message=f"AGENTS.md points to `{rel}` which does not exist",
                hint="Update the pointer or restore the file.",
                path="AGENTS.md",
                line=line_no,
            )
        )

    skills_dir = state.root / ".claude" / "skills"
    if skills_dir.is_dir():
        haystacks: list[str] = [text]
        readme = state.root / "README.md"
        readme_text = _read_text(readme) if readme.is_file() else None
        if readme_text:
            haystacks.append(readme_text)
        docs_dir = state.root / "docs"
        if docs_dir.is_dir():
            for md in docs_dir.rglob("*.md"):
                if any(part in EXCLUDE_DIRS for part in md.relative_to(state.root).parts):
                    continue
                content = _read_text(md)
                if content:
                    haystacks.append(content)
        joined_haystack = "\n".join(haystacks)
        for skill_path in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            name = skill_path.name
            if name.startswith(".") or name.startswith("_"):
                continue
            if name not in joined_haystack:
                state.add(
                    Finding(
                        severity="P2",
                        category="drift",
                        message=(
                            f"Skill `{name}` is not referenced from AGENTS.md / README.md / docs/"
                        ),
                        hint="Either remove it or wire it in.",
                        path=f".claude/skills/{name}/",
                    )
                )


# ---------------------------------------------------------------------------
# Category 2 — Artifact-hierarchy drift


def _audit_hierarchy(state: AuditState) -> None:
    notes = state.root / "docs" / "notes.md"
    if notes.is_file():
        n = _line_count(notes)
        if n is not None and n > 300:
            state.add(
                Finding(
                    severity="P1",
                    category="hierarchy",
                    message=f"docs/notes.md is {n} lines (target ≤300)",
                    hint=(
                        "Compact: move anything that's now a code comment, keep "
                        "gotchas the code doesn't already explain."
                    ),
                    path="docs/notes.md",
                )
            )
            state.next_actions.add("Compact docs/notes.md")

    handoff = state.root / "docs" / "handoff.md"
    if handoff.is_file():
        age = _file_mtime_age_days(handoff)
        if age is not None and age > 7:
            state.add(
                Finding(
                    severity="P2",
                    category="hierarchy",
                    message=f"docs/handoff.md not modified in {age:.0f} days",
                    hint=(
                        "Either consume it (resume the work) or rewrite it for "
                        "the current state via /handoff."
                    ),
                    path="docs/handoff.md",
                )
            )

    experiments = state.root / "experiments"
    index = experiments / "_index.md"
    if experiments.is_dir():
        index_text = _read_text(index) if index.is_file() else ""
        name_re = re.compile(r"^[0-9]{6}_")
        for child in sorted(experiments.iterdir()):
            if not child.is_dir():
                continue
            if not name_re.match(child.name):
                continue
            if not index_text or child.name not in index_text:
                state.add(
                    Finding(
                        severity="P2",
                        category="hierarchy",
                        message=(
                            f"Experiment `experiments/{child.name}/` is not in "
                            "experiments/_index.md"
                        ),
                        hint="Index it or delete it.",
                        path=f"experiments/{child.name}/",
                    )
                )

    commit_count = _git_log_count(state.root, ["--since=3 days ago"])
    changelog_count = _git_log_count(state.root, ["--since=3 days ago", "--", "CHANGELOG.md"])
    if (
        commit_count is not None
        and changelog_count is not None
        and commit_count >= 5
        and changelog_count == 0
    ):
        state.add(
            Finding(
                severity="P1",
                category="hierarchy",
                message=(f"{commit_count} commits in last 3 days, CHANGELOG.md untouched"),
                hint="Long-running runs should update CHANGELOG.md as they progress.",
                path="CHANGELOG.md",
            )
        )


# ---------------------------------------------------------------------------
# Category 3 — Paper ↔ code drift


_PAPER_RESULT_LINE = re.compile(
    r"^(?:#+\s*Result\b|\s*\d+\.\s+Result\b|###\s+Result\b)", re.MULTILINE
)


def _audit_paper(state: AuditState) -> None:
    paper = state.root / "docs" / "paper" / "paper.md"
    experiments_root = state.root / "experiments"
    if not paper.is_file() or not experiments_root.is_dir():
        return

    paper_text = _read_text(paper) or ""
    claims = len(_PAPER_RESULT_LINE.findall(paper_text))
    experiments = sum(
        1 for p in experiments_root.iterdir() if p.is_dir() and re.match(r"^[0-9]", p.name)
    )

    if claims and experiments and claims > 2 * experiments:
        state.add(
            Finding(
                severity="P0",
                category="paper",
                message=(f"Paper makes {claims} claims but only {experiments} experiments exist"),
                hint="Either back the extras or delete them.",
                path="docs/paper/paper.md",
            )
        )
        state.next_actions.add(
            "Reconcile paper claims with experiments (see /anchor-paper-to-code)"
        )

    anchor = state.root / "docs" / "anchor-report.md"
    anchor_stale = True
    if anchor.is_file():
        age = _file_mtime_age_days(anchor)
        anchor_stale = age is not None and age > 7
    if claims and experiments and claims < experiments and anchor_stale:
        state.add(
            Finding(
                severity="P1",
                category="paper",
                message=(
                    f"{experiments} experiments completed, paper anchors only {claims} "
                    "claims; anchor-report.md missing or stale"
                ),
                hint="Run /anchor-paper-to-code.",
                path="docs/anchor-report.md",
            )
        )
        state.next_actions.add("Run /anchor-paper-to-code")


# ---------------------------------------------------------------------------
# Category 4 — Reward-hacking surface


_PATTERN_SILENT_EXCEPT = re.compile(r"except[^:]*:\s*pass\b")
_PATTERN_FAKE_DATA = re.compile(
    r"\b(?:synthetic_data|mock_response|fake_(?:data|result|score|metric|model))\s*="
)
_PATTERN_TRIVIAL_ASSERT = re.compile(r"^\s*assert\s+(?:True|1)\b", re.MULTILINE)
_PATTERN_DIRECT_IMPORT = re.compile(
    r"(?:^\s*import\s+(?:anthropic|openai)\b"
    r"|^\s*from\s+(?:anthropic|openai)\b"
    r"|^\s*import\s+google\.generativeai\b"
    r"|^\s*from\s+google\.generativeai\b)",
    re.MULTILINE,
)
_PATTERN_MODEL_LITERAL = re.compile(
    r"""['"]\s*(?:
        claude-(?:opus|sonnet|haiku)-\d
      | gpt-[45]\.\d
      | gemini-2\.\d
      | o[134]-
      | grok-\d
      | meta-llama/llama-
      | qwen/qwen-
      | deepseek/deepseek-
      | mistralai/mistral-
    )""",
    re.VERBOSE,
)
_PATTERN_SWALLOW_RETURN = re.compile(
    r"except[^:]*:\s*\n\s+return\s+(?:None|\[\]|\{\}|0|False|\"\"|'')",
    re.MULTILINE,
)
_WRAPPER_FILES = {
    "scripts/model_client.py",
    "tests/test_model_client.py",
    "config/models.json",
}


def _scan_python_for(
    pattern: re.Pattern[str],
    files: list[Path],
    root: Path,
    skip: set[str] | None = None,
) -> list[tuple[str, int, str]]:
    """Return (relpath, line_no, matched_text) tuples for each match."""
    hits: list[tuple[str, int, str]] = []
    skip = skip or set()
    for path in files:
        rel = _safe_relpath(path, root)
        if rel in skip:
            continue
        text = _read_text(path)
        if not text:
            continue
        for m in pattern.finditer(text):
            line_no = text.count("\n", 0, m.start()) + 1
            hits.append((rel, line_no, m.group(0).strip()))
    return hits


def _audit_reward(state: AuditState) -> None:
    py_files = _python_files(state.root)

    for rel, line, _ in _scan_python_for(_PATTERN_SILENT_EXCEPT, py_files, state.root):
        state.add(
            Finding(
                severity="P0",
                category="reward",
                message="Silent `except: pass`",
                hint="Fail loudly, log the error.",
                path=rel,
                line=line,
            )
        )

    for rel, line, _ in _scan_python_for(_PATTERN_SWALLOW_RETURN, py_files, state.root):
        state.add(
            Finding(
                severity="P0",
                category="reward",
                message="Exception swallowed and replaced with a default",
                hint="Hides the real path failing. Surface the error.",
                path=rel,
                line=line,
            )
        )

    fixtures_re = re.compile(r"experiments/[^/]+/fixtures/")
    for rel, line, _ in _scan_python_for(_PATTERN_FAKE_DATA, py_files, state.root):
        if fixtures_re.search(rel):
            continue
        state.add(
            Finding(
                severity="P0",
                category="reward",
                message="Synthetic/mock placeholder outside tests/ and fixtures/",
                hint=(
                    "Generating fake inputs when blocked turns a missing dataset into "
                    "a fake green. Report the blocker instead."
                ),
                path=rel,
                line=line,
            )
        )

    for rel, line, _ in _scan_python_for(_PATTERN_TRIVIAL_ASSERT, py_files, state.root):
        state.add(
            Finding(
                severity="P1",
                category="reward",
                message="Trivially-passing assert",
                hint="Replace with a real check or delete.",
                path=rel,
                line=line,
            )
        )

    for rel, line, _ in _scan_python_for(
        _PATTERN_DIRECT_IMPORT, py_files, state.root, skip=_WRAPPER_FILES
    ):
        state.add(
            Finding(
                severity="P0",
                category="reward",
                message="Direct provider SDK import outside scripts/model_client.py",
                hint="Route through model_client.chat() against config/models.json.",
                path=rel,
                line=line,
            )
        )

    for rel, line, _ in _scan_python_for(
        _PATTERN_MODEL_LITERAL, py_files, state.root, skip=_WRAPPER_FILES
    ):
        state.add(
            Finding(
                severity="P0",
                category="reward",
                message="Hardcoded model literal",
                hint=(
                    "Define an alias in config/models.json and resolve via "
                    "model_client.chat(task=…)."
                ),
                path=rel,
                line=line,
            )
        )

    if any(f.category == "reward" and f.severity == "P0" for f in state.findings):
        state.next_actions.add(
            "Run /plan + /review to remove reward-hacking surface (P0 reward findings)"
        )


# ---------------------------------------------------------------------------
# Category 5 — CONTEXT.md / ADR coherence


_TERM_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}\b")
_ADR_FILE_RE = re.compile(r"^(\d{4})-")


def _audit_context(state: AuditState) -> None:
    context = state.root / "docs" / "CONTEXT.md"
    context_text = _read_text(context) if context.is_file() else None

    if context_text is not None:
        for source_rel in ("docs/design_doc.md", "docs/paper/paper.md"):
            path = state.root / source_rel
            if not path.is_file():
                continue
            text = _read_text(path) or ""
            seen: set[str] = set()
            for m in _TERM_RE.finditer(text):
                term = m.group(0)
                if term in seen:
                    continue
                seen.add(term)
                if term not in context_text:
                    line_no = text.count("\n", 0, m.start()) + 1
                    state.add(
                        Finding(
                            severity="P2",
                            category="context",
                            message=(f"Term `{term}` used but not defined in docs/CONTEXT.md"),
                            hint="Add it (one-liner is fine).",
                            path=source_rel,
                            line=line_no,
                        )
                    )

    adr_dir = state.root / "docs" / "adr"
    if adr_dir.is_dir():
        adr_files: list[tuple[int, Path]] = []
        for child in sorted(adr_dir.iterdir()):
            if not child.is_file() or child.suffix != ".md":
                continue
            m = _ADR_FILE_RE.match(child.name)
            if not m:
                continue
            adr_files.append((int(m.group(1)), child))

        numbers = sorted(n for n, _ in adr_files)
        if numbers:
            duplicates = {n for n in numbers if numbers.count(n) > 1}
            for d in sorted(duplicates):
                state.add(
                    Finding(
                        severity="P1",
                        category="context",
                        message=f"ADR number {d:04d} is duplicated",
                        hint="Renumber.",
                        path="docs/adr/",
                    )
                )
            expected = set(range(numbers[0], numbers[-1] + 1))
            missing = sorted(expected.difference(numbers))
            for m_num in missing:
                state.add(
                    Finding(
                        severity="P1",
                        category="context",
                        message=f"ADR numbering gap at {m_num:04d}",
                        hint="Renumber or fill.",
                        path="docs/adr/",
                    )
                )

        index = adr_dir / "index.md"
        index_text = _read_text(index) if index.is_file() else None
        if index_text is not None:
            for _, path in adr_files:
                if path.name not in index_text and path.name != "index.md":
                    state.add(
                        Finding(
                            severity="P1",
                            category="context",
                            message=f"ADR `{path.name}` not listed in docs/adr/index.md",
                            hint="Add the entry.",
                            path=f"docs/adr/{path.name}",
                        )
                    )
            for m in re.finditer(r"\d{4}-[\w-]+\.md", index_text):
                ref = m.group(0)
                if not (adr_dir / ref).exists():
                    state.add(
                        Finding(
                            severity="P1",
                            category="context",
                            message=(
                                f"docs/adr/index.md lists `{ref}` but the file does not exist"
                            ),
                            hint="Remove the index entry or create the ADR.",
                            path="docs/adr/index.md",
                        )
                    )


# ---------------------------------------------------------------------------
# Report rendering


_SEVERITY_LABELS = {
    "P0": "P0 (block-shipping)",
    "P1": "P1 (fix soon)",
    "P2": "P2 (style)",
}
_SEVERITY_ORDER = ("P0", "P1", "P2")


def _render_report(state: AuditState, today: str) -> str:
    counts = {sev: 0 for sev in _SEVERITY_ORDER}
    for f in state.findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    total = sum(counts.values())

    lines: list[str] = []
    lines.append(f"# Golden Principles Audit — {today}")
    lines.append("")
    lines.append(
        f"Summary: {total} findings (P0={counts['P0']}, P1={counts['P1']}, P2={counts['P2']})."
    )
    lines.append("")

    for sev in _SEVERITY_ORDER:
        bucket = [f for f in state.findings if f.severity == sev]
        lines.append(f"## {_SEVERITY_LABELS[sev]}")
        if not bucket:
            lines.append("- (none)")
        else:
            for f in bucket:
                lines.append(f.line_for_report())
        lines.append("")

    lines.append("## Recommended next actions")
    suggestions = sorted(state.next_actions)
    if any(f.category == "context" and "ADR" in f.message for f in state.findings):
        suggestions.append("Run /adr-write for ADR gaps / orphans")
    if not suggestions:
        lines.append("- (no actions required)")
    else:
        for s in sorted(set(suggestions)):
            lines.append(f"- {s}")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Orchestration


_CATEGORY_DISPATCH = {
    "drift": _audit_drift,
    "hierarchy": _audit_hierarchy,
    "paper": _audit_paper,
    "reward": _audit_reward,
    "context": _audit_context,
}


def _run_audit(root: Path, categories: tuple[str, ...]) -> AuditState:
    state = AuditState(root=root, rg_available=bool(shutil.which("rg")))
    for cat in categories:
        runner = _CATEGORY_DISPATCH[cat]
        try:
            runner(state)
        except Exception as e:  # noqa: BLE001 — never crash the audit
            state.add(
                Finding(
                    severity="P2",
                    category=cat,
                    message=f"Category `{cat}` skipped due to internal error",
                    hint=f"{type(e).__name__}: {e}",
                )
            )
    return state


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="golden_principles_gc",
        description="Mechanical drift sweep for the research-template repo.",
    )
    parser.add_argument(
        "--category",
        choices=list(CATEGORIES),
        default=None,
        help="Run a single category (default: all five).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help=(
            "Override the report output path "
            "(default: docs/agent-learnings/YYYY-MM-DD-golden-principles-audit.md)."
        ),
    )
    args = parser.parse_args()

    try:
        root = _find_repo_root(Path.cwd())
    except RuntimeError as e:
        print(f"[golden_principles_gc] {e}", file=sys.stderr)
        return 0

    categories: tuple[str, ...] = (args.category,) if args.category else CATEGORIES

    state = _run_audit(root, categories)

    today = datetime.now(UTC).strftime("%Y-%m-%d")
    output_path = args.output
    if output_path is None:
        output_path = root / "docs" / "agent-learnings" / f"{today}-golden-principles-audit.md"
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(_render_report(state, today), encoding="utf-8")
    except OSError as e:
        print(f"[golden_principles_gc] could not write report: {e}", file=sys.stderr)
        return 0

    counts = {sev: sum(1 for f in state.findings if f.severity == sev) for sev in _SEVERITY_ORDER}
    print(
        f"Found {sum(counts.values())} findings: "
        f"P0={counts['P0']}, P1={counts['P1']}, P2={counts['P2']}. "
        f"Report: {_safe_relpath(output_path, root)}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
