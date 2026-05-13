#!/usr/bin/env python3
"""UserPromptSubmit hook: nudge anti-cheat routing for review/verify intent.

When the user types /review, /verify, /cross-verify (or describes the same in
prose: "review the…", "second opinion", "audit this", "cross-check"), this hook:

  1. Looks up the most recent non-anti-cheat dispatch from
     `.model-cache/last_implementer.json` (≤ 24h old) and recommends a
     reviewer from a *different* provider family via
     `config/models.json:anti_cheat_routing.fallback_order`.

  2. Scans the prompt for filesystem paths and warns if any match
     `config/critical_paths.json` — those touches want `/cross-verify`, not
     just `/review`.

The hook is advisory. It never blocks (exit 0 always; failures are silent).
Output goes to stdout, where Claude Code injects it back into the conversation
as additional context for the user's prompt.

Wire in `.claude/settings.json` under `UserPromptSubmit`:
    python3 .claude/hooks/auto_route_review.py
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_REVIEW_SLASH_PREFIXES = ("/review", "/verify", "/cross-verify")
_REVIEW_PROSE_PATTERNS = (
    "review the",
    "second opinion",
    "audit this",
    "cross-check",
)
_PATH_SUFFIXES_RE = re.compile(r"\b[\w./\-]+\.(?:py|md|json|yaml|yml|tex|ipynb)\b")
_STALE_AFTER_SECONDS = 24 * 60 * 60


def _find_repo_root(start: Path) -> Path | None:
    """Walk up from `start` looking for the canonical pair of repo markers."""
    here = start.resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "config" / "models.json").is_file():
            return candidate
    return None


def _load_json(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def _is_review_intent(prompt: str) -> bool:
    stripped = prompt.lstrip()
    if any(stripped.startswith(p) for p in _REVIEW_SLASH_PREFIXES):
        return True
    lowered = prompt.lower()
    return any(needle in lowered for needle in _REVIEW_PROSE_PATTERNS)


def _last_implementer_provider(root: Path) -> str | None:
    """Return the implementer provider name iff the cache entry is < 24h old."""
    path = root / ".model-cache" / "last_implementer.json"
    payload = _load_json(path)
    if not payload:
        return None
    ts_raw = payload.get("ts")
    if not isinstance(ts_raw, str):
        return None
    try:
        ts = datetime.fromisoformat(ts_raw)
    except ValueError:
        return None
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=UTC)
    age = (datetime.now(UTC) - ts).total_seconds()
    if age > _STALE_AFTER_SECONDS:
        return None
    provider = payload.get("provider")
    return provider if isinstance(provider, str) else None


def _recommend_reviewer(cfg: dict[str, Any], implementer: str) -> tuple[str, str] | None:
    """Walk anti_cheat_routing.fallback_order; pick first provider that:

    (a) is not the implementer, AND
    (b) has its API key env var set.

    Returns (provider, model_id_for_second_opinion_tier) or None if nothing fits.
    """
    routing = cfg.get("anti_cheat_routing") or {}
    fallback_order = routing.get("fallback_order") or []
    providers = cfg.get("providers") or {}
    aliases = cfg.get("aliases") or {}

    second_opinion_alias = aliases.get("second_opinion") or {}
    tier = second_opinion_alias.get("tier", "opus")

    for provider in fallback_order:
        if provider == implementer:
            continue
        provider_cfg = providers.get(provider)
        if not isinstance(provider_cfg, dict):
            continue
        env_var = provider_cfg.get("env")
        env_alt = provider_cfg.get("env_alt")
        has_key = bool(env_var and os.environ.get(env_var, "").strip()) or bool(
            env_alt and os.environ.get(env_alt, "").strip()
        )
        if not has_key:
            continue
        models = provider_cfg.get("models") or {}
        model_id = models.get(tier) or models.get("opus") or next(iter(models.values()), None)
        if not model_id:
            continue
        return provider, model_id
    return None


def _critical_paths_hit(prompt: str, cfg_path: Path) -> list[str]:
    """Return the list of paths mentioned in `prompt` that match a critical pattern."""
    payload = _load_json(cfg_path)
    if not payload:
        return []
    patterns = payload.get("patterns") or []
    if not isinstance(patterns, list):
        return []

    mentions = _PATH_SUFFIXES_RE.findall(prompt)
    if not mentions:
        return []

    hits: list[str] = []
    seen: set[str] = set()
    for mention in mentions:
        normalized = mention.lstrip("./").replace("\\", "/")
        if normalized in seen:
            continue
        for pattern in patterns:
            if not isinstance(pattern, str):
                continue
            if fnmatch.fnmatch(normalized, pattern):
                hits.append(normalized)
                seen.add(normalized)
                break
    return hits


def _emit(lines: list[str]) -> None:
    if not lines:
        return
    sys.stdout.write("\n".join(lines) + "\n")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # advisory only — never block

    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        return 0
    if not _is_review_intent(prompt):
        return 0

    cwd = payload.get("cwd")
    start = Path(cwd) if isinstance(cwd, str) and cwd else Path.cwd()
    root = _find_repo_root(start)
    if root is None:
        return 0

    cfg = _load_json(root / "config" / "models.json") or {}

    out: list[str] = []

    implementer = _last_implementer_provider(root)
    if implementer:
        rec = _recommend_reviewer(cfg, implementer)
        if rec:
            reviewer_provider, reviewer_model = rec
            out.append(
                f"[anti-cheat routing] Last implementer was provider `{implementer}`. "
                "You are running as the reviewer for this artifact; the routing in "
                "config/models.json requires a DIFFERENT family. Recommended reviewer: "
                f"provider `{reviewer_provider}`, model `{reviewer_model}`. "
                "Use scripts/model_client.py with task=review, "
                f"implementer_family={implementer}."
            )
        else:
            out.append(
                f"[anti-cheat routing] Last implementer was provider `{implementer}`, but "
                "no different-family provider has its API key set. Add a key to .env or "
                "run with no anti-cheat coverage at your own risk."
            )
    else:
        out.append(
            "[anti-cheat routing] No recent implementer history. The wrapper "
            "(scripts/model_client.py) will route to second_opinion's preferred provider "
            "when invoked. To enforce, pass implementer_family= explicitly."
        )

    hits = _critical_paths_hit(prompt, root / "config" / "critical_paths.json")
    for hit in hits:
        out.append(
            f"[critical-path] Touch detected on '{hit}' matching critical_paths.json. "
            "Recommend running /cross-verify before merging. "
            "Council = anthropic + openai + google."
        )

    _emit(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
