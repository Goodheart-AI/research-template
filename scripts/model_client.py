#!/usr/bin/env python3
# llm-migration: raw-sdk-allowed — this wrapper IS the single legal home for raw
# provider SDK imports in the research-template. See `config/models.json:policy.wrapper_path`
# and the Wave 2 alias-enforcement hook (`.claude/hooks/enforce_model_aliases.py`)
# whitelist (`_WHITELIST_FILES = {"scripts/model_client.py", "tests/test_model_client.py"}`).
# Researchers should call `chat()` / `council_of_models()` / `resolve_task()` — never
# `import anthropic` / `import openai` / `import google.generativeai` directly elsewhere.
"""Canonical multi-provider model wrapper.

The single legal home for provider SDK imports in this template. Every literal
model ID lives in `config/models.json`; this wrapper resolves tasks → aliases →
providers → concrete model IDs at runtime.

Anti-cheat: tasks marked `anti_cheat: true` (review, test_writer, cross_verify)
refuse to run on the same model family that produced the artifact being checked.
The implementer family is tracked in `.model-cache/last_implementer.json`.

Failure mode: loud. Missing keys raise `MissingAPIKeyError`; unknown tasks raise
`UnknownTaskError`; council with zero usable providers raises `EmptyCouncilError`;
anti-cheat with no different-family fallback raises `AntiCheatViolation`.

CLI:
    uv run python scripts/model_client.py chat --task review --prompt-file -
    uv run python scripts/model_client.py council --prompt-file prompt.txt
    uv run python scripts/model_client.py pick-different --implementer anthropic
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_CONFIG_CACHE: dict[str, Any] | None = None
_REPO_ROOT_CACHE: Path | None = None


# ---------------------------------------------------------------------------
# Errors — all loud, no silent fallbacks


class MissingAPIKeyError(RuntimeError):
    """Raised when a provider's API key env var is unset (or empty after $VAR resolution)."""

    def __init__(self, provider: str, env_var: str) -> None:
        super().__init__(
            f"Missing API key for provider '{provider}': set ${env_var} in your environment "
            f"(e.g. add it to .env). To install the SDK if missing: "
            f"`uv add {_sdk_install_hint(provider)}`."
        )
        self.provider = provider
        self.env_var = env_var


class UnknownTaskError(KeyError):
    """Raised when a task name is not in config/models.json:tasks."""


class EmptyCouncilError(RuntimeError):
    """Raised when council_of_models is invoked but zero council providers have keys set."""


class AntiCheatViolation(RuntimeError):
    """Raised when anti_cheat routing cannot find a different-family fallback."""


def _sdk_install_hint(provider: str) -> str:
    return {
        "anthropic": "anthropic",
        "openai": "openai",
        "google": "google-generativeai",
        "xai": "openai",
        "openrouter": "openai",
        "local": "openai",
    }.get(provider, "openai")


# ---------------------------------------------------------------------------
# Config loading


def _find_repo_root() -> Path:
    """Walk up from CWD until we find config/models.json.

    Researchers may invoke this from experiments/250513_foo/run.py or anywhere
    in the repo. Cached for process lifetime.
    """
    global _REPO_ROOT_CACHE
    if _REPO_ROOT_CACHE is not None:
        return _REPO_ROOT_CACHE
    here = Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "config" / "models.json").is_file():
            _REPO_ROOT_CACHE = candidate
            return candidate
    raise RuntimeError(
        f"Could not find config/models.json walking up from {here}. "
        "Run model_client.py from inside a research-template repo."
    )


def load_config() -> dict[str, Any]:
    """Read and validate config/models.json. Cached for process lifetime.

    Raises RuntimeError on malformed config — config errors should be loud,
    not papered over.
    """
    global _CONFIG_CACHE
    if _CONFIG_CACHE is not None:
        return _CONFIG_CACHE

    root = _find_repo_root()
    config_path = root / "config" / "models.json"
    try:
        cfg = json.loads(config_path.read_text())
    except json.JSONDecodeError as e:
        raise RuntimeError(f"config/models.json is not valid JSON: {e}") from e

    _validate_config(cfg)
    _CONFIG_CACHE = cfg
    return cfg


def _validate_config(cfg: dict[str, Any]) -> None:
    """Validate config shape; raise loudly on missing required keys."""
    for required in (
        "providers",
        "aliases",
        "tasks",
        "anti_cheat_routing",
        "council",
        "cache",
        "policy",
    ):
        if required not in cfg:
            raise RuntimeError(f"config/models.json missing required top-level key: '{required}'")

    providers = cfg["providers"]
    aliases = cfg["aliases"]

    for alias_name, alias_cfg in aliases.items():
        pp = alias_cfg.get("preferred_provider")
        if pp not in providers:
            raise RuntimeError(
                f"alias '{alias_name}' preferred_provider '{pp}' not in providers; "
                f"valid providers: {sorted(providers.keys())}"
            )

    for task_name, task_cfg in cfg["tasks"].items():
        if "alias" in task_cfg:
            if task_cfg["alias"] not in aliases:
                raise RuntimeError(
                    f"task '{task_name}' references unknown alias '{task_cfg['alias']}'"
                )
        elif "council" in task_cfg:
            for alias_name in task_cfg["council"]:
                if alias_name not in aliases:
                    raise RuntimeError(
                        f"task '{task_name}' council references unknown alias '{alias_name}'"
                    )
        else:
            raise RuntimeError(f"task '{task_name}' must have either 'alias' or 'council' field")

    for required_policy in ("do_not_hardcode_provider_model_ids", "fail_loudly_on_missing_key"):
        if required_policy not in cfg["policy"]:
            raise RuntimeError(f"config/models.json policy missing '{required_policy}'")


# ---------------------------------------------------------------------------
# Resolution


def _provider_has_key(cfg: dict[str, Any], provider: str) -> bool:
    """Return True if the provider's API key env var is set (and non-empty)."""
    provider_cfg = cfg["providers"][provider]
    env_var = provider_cfg["env"]
    val = os.environ.get(env_var, "").strip()
    if val:
        return True
    alt = provider_cfg.get("env_alt")
    if alt and os.environ.get(alt, "").strip():
        return True
    return False


def _model_id_for(cfg: dict[str, Any], provider: str, tier: str) -> str:
    """Look up the concrete model ID for (provider, tier)."""
    provider_cfg = cfg["providers"][provider]
    models = provider_cfg.get("models", {})
    if tier not in models:
        raise RuntimeError(
            f"provider '{provider}' has no model for tier '{tier}'; "
            f"available tiers: {sorted(models.keys())}"
        )
    return models[tier]


def pick_different_family(preferred_provider: str, implementer_family: str | None) -> str:
    """Walk anti_cheat_routing.fallback_order; pick first provider that:

    (a) is not implementer_family, AND
    (b) has its env var set.

    If implementer_family is None, no restriction beyond keys being set.

    Raises MissingAPIKeyError if no provider qualifies.
    """
    cfg = load_config()
    fallback_order: list[str] = cfg["anti_cheat_routing"]["fallback_order"]

    # Build candidate order: preferred first if it satisfies constraints, then fallback chain.
    candidates: list[str] = []
    if implementer_family is None:
        candidates.append(preferred_provider)
    elif preferred_provider != implementer_family:
        candidates.append(preferred_provider)
    for p in fallback_order:
        if p == implementer_family:
            continue
        if p not in candidates:
            candidates.append(p)

    for provider in candidates:
        if provider not in cfg["providers"]:
            continue
        if _provider_has_key(cfg, provider):
            return provider

    # Nothing qualifies — fail loudly with detail.
    tried = [c for c in candidates if c in cfg["providers"]]
    raise MissingAPIKeyError(
        provider=f"any-of:{tried}",
        env_var=",".join(cfg["providers"][p]["env"] for p in tried),
    )


def resolve_task(task: str, implementer_family: str | None = None) -> tuple[str, str]:
    """Resolve a task name to (provider, model_id).

    - Look up tasks[task].alias → aliases[alias].preferred_provider + .tier.
    - If tasks[task].anti_cheat is True, swap to a different family via
      pick_different_family() when preferred == implementer_family.
    - Verify env var is set; raise MissingAPIKeyError if not.

    Raises UnknownTaskError, MissingAPIKeyError, AntiCheatViolation.
    """
    cfg = load_config()
    if task not in cfg["tasks"]:
        raise UnknownTaskError(
            f"task '{task}' not in config/models.json:tasks. "
            f"Known tasks: {sorted(cfg['tasks'].keys())}"
        )

    task_cfg = cfg["tasks"][task]
    if "alias" not in task_cfg:
        raise RuntimeError(
            f"task '{task}' uses a council, not an alias; call council_of_models() instead."
        )

    alias_name = task_cfg["alias"]
    alias_cfg = cfg["aliases"][alias_name]
    preferred = alias_cfg["preferred_provider"]
    tier = alias_cfg["tier"]
    anti_cheat = bool(task_cfg.get("anti_cheat", False))

    if anti_cheat:
        # pick_different_family raises MissingAPIKeyError when no different-family provider
        # has a key set — let it propagate. That error is actionable: "add another key".
        # AntiCheatViolation is reserved for misconfiguration where no fallback chain exists
        # (e.g. fallback_order is empty), which no env-fix can resolve.
        if not cfg["anti_cheat_routing"].get("fallback_order"):
            raise AntiCheatViolation(
                f"Anti-cheat task '{task}': config/models.json:anti_cheat_routing.fallback_order "
                "is empty; nothing to swap to. Edit config to add at least one alternate provider."
            )
        provider = pick_different_family(preferred, implementer_family)
    else:
        provider = preferred
        if not _provider_has_key(cfg, provider):
            env_var = cfg["providers"][provider]["env"]
            raise MissingAPIKeyError(provider=provider, env_var=env_var)

    model_id = _model_id_for(cfg, provider, tier)
    return provider, model_id


# ---------------------------------------------------------------------------
# Cache


def _cache_dir() -> Path:
    cfg = load_config()
    root = _find_repo_root()
    path = root / cfg["cache"]["dir"]
    path.mkdir(exist_ok=True)
    gi = path / ".gitignore"
    if not gi.exists():
        gi.write_text("*\n")
    return path


def _cache_key(
    provider: str,
    model: str,
    system: str | None,
    prompt: str,
    temperature: float,
    seed: int | None,
) -> str:
    """SHA256 over canonical JSON of the cache key fields (config-controlled).

    Seed is always part of the key — even when None — so a deliberately
    nondeterministic call doesn't collide with a seeded call.
    """
    cfg = load_config()
    available: dict[str, Any] = {
        "provider": provider,
        "model": model,
        "system": system,
        "prompt": prompt,
        "temperature": temperature,
        "seed": seed,
    }
    fields = {k: available[k] for k in cfg["cache"]["key_fields"] if k in available}
    canonical = json.dumps(fields, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _cache_get(key: str) -> dict[str, Any] | None:
    """Read cached response if present, else None."""
    path = _cache_dir() / f"{key}.json"
    if not path.exists():
        return None
    payload = json.loads(path.read_text())
    return payload.get("response")


def _cache_put(
    key: str,
    request: dict[str, Any],
    response: dict[str, Any],
    provider: str,
    model: str,
) -> None:
    """Write a cache entry."""
    path = _cache_dir() / f"{key}.json"
    path.write_text(
        json.dumps(
            {
                "request": request,
                "response": response,
                "provider": provider,
                "model": model,
                "ts": _iso_now(),
            },
            indent=2,
        )
    )


def _iso_now() -> str:
    return datetime.now(UTC).isoformat()


def _update_last_implementer(provider: str) -> None:
    """Record the most recent non-anti-cheat dispatch for downstream anti-cheat routing."""
    path = _cache_dir() / "last_implementer.json"
    path.write_text(json.dumps({"provider": provider, "ts": _iso_now()}, indent=2))


# ---------------------------------------------------------------------------
# Dispatch — lazy imports so missing SDKs are only fatal on actual use


def _dispatch_anthropic(
    model_id: str,
    system: str | None,
    prompt: str,
    temperature: float,
    seed: int | None,  # noqa: ARG001 — Anthropic SDK has no seed arg
    max_tokens: int,
) -> dict[str, Any]:
    """Dispatch via the Anthropic SDK. Lazy import keeps the dep optional."""
    import anthropic

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    kwargs: dict[str, Any] = {
        "model": model_id,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }
    if system is not None:
        kwargs["system"] = system
    response = client.messages.create(**kwargs)
    text = response.content[0].text
    usage = {
        "input_tokens": getattr(response.usage, "input_tokens", None),
        "output_tokens": getattr(response.usage, "output_tokens", None),
    }
    return {"text": text, "usage": usage}


def _dispatch_openai_compatible(
    provider_cfg: dict[str, Any],
    model_id: str,
    system: str | None,
    prompt: str,
    temperature: float,
    seed: int | None,
    max_tokens: int,
) -> dict[str, Any]:
    """Dispatch via OpenAI Chat Completions wire format (openai, openrouter, xai, local)."""
    import openai

    env_var = provider_cfg["env"]
    api_key = os.environ.get(env_var) or os.environ.get(provider_cfg.get("env_alt", ""))

    base_url: str | None = None
    if "base_url" in provider_cfg:
        base_url = provider_cfg["base_url"]
    elif "base_url_default" in provider_cfg:
        # local Ollama: env can override the default
        env_override = os.environ.get(provider_cfg.get("base_url_env", ""))
        base_url = env_override or provider_cfg["base_url_default"]

    client_kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = openai.OpenAI(**client_kwargs)

    messages: list[dict[str, str]] = []
    if system is not None:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    create_kwargs: dict[str, Any] = {
        "model": model_id,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if seed is not None:
        create_kwargs["seed"] = seed

    response = client.chat.completions.create(**create_kwargs)
    text = response.choices[0].message.content
    usage_obj = getattr(response, "usage", None)
    usage = {
        "input_tokens": getattr(usage_obj, "prompt_tokens", None) if usage_obj else None,
        "output_tokens": getattr(usage_obj, "completion_tokens", None) if usage_obj else None,
    }
    return {"text": text, "usage": usage}


def _dispatch_google(
    model_id: str,
    system: str | None,
    prompt: str,
    temperature: float,
    seed: int | None,  # noqa: ARG001 — google-generativeai has no public seed kwarg
    max_tokens: int,
) -> dict[str, Any]:
    """Dispatch via google-generativeai. Lazy import keeps the dep optional."""
    import google.generativeai as genai

    api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_id)

    # Gemini has no first-class system role on this API surface: prepend system as a leading turn.
    if system is not None:
        composed = f"[system]\n{system}\n[/system]\n\n{prompt}"
    else:
        composed = prompt

    response = model.generate_content(
        composed,
        generation_config={
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        },
    )
    text = response.text
    usage_meta = getattr(response, "usage_metadata", None)
    usage = {
        "input_tokens": getattr(usage_meta, "prompt_token_count", None) if usage_meta else None,
        "output_tokens": getattr(usage_meta, "candidates_token_count", None)
        if usage_meta
        else None,
    }
    return {"text": text, "usage": usage}


def _dispatch(
    provider: str,
    model_id: str,
    system: str | None,
    prompt: str,
    temperature: float,
    seed: int | None,
    max_tokens: int,
) -> dict[str, Any]:
    """Route to the right SDK-specific dispatcher based on provider sdk."""
    cfg = load_config()
    provider_cfg = cfg["providers"][provider]
    sdk = provider_cfg["sdk"]

    if sdk == "anthropic":
        return _dispatch_anthropic(model_id, system, prompt, temperature, seed, max_tokens)
    if sdk in ("openai", "openai_compatible"):
        return _dispatch_openai_compatible(
            provider_cfg, model_id, system, prompt, temperature, seed, max_tokens
        )
    if sdk == "google-generativeai":
        return _dispatch_google(model_id, system, prompt, temperature, seed, max_tokens)
    raise RuntimeError(f"Unknown sdk '{sdk}' for provider '{provider}'")


# ---------------------------------------------------------------------------
# Public entry points


def chat(
    *,
    task: str,
    prompt: str,
    system: str | None = None,
    temperature: float = 0.0,
    seed: int | None = None,
    max_tokens: int = 4096,
    implementer_family: str | None = None,
    no_cache: bool = False,
) -> dict[str, Any]:
    """Dispatch one chat completion via the task-resolved provider.

    Returns: {text, provider, model, cached, usage, task}.
    On non-anti_cheat success, updates `.model-cache/last_implementer.json` so a
    subsequent review/test_writer task knows what family to avoid.
    """
    cfg = load_config()
    provider, model_id = resolve_task(task, implementer_family=implementer_family)
    is_anti_cheat = bool(cfg["tasks"][task].get("anti_cheat", False))

    key = _cache_key(provider, model_id, system, prompt, temperature, seed)

    if not no_cache:
        cached = _cache_get(key)
        if cached is not None:
            return {
                "text": cached.get("text"),
                "provider": provider,
                "model": model_id,
                "cached": True,
                "usage": cached.get("usage", {}),
                "task": task,
            }

    dispatched = _dispatch(provider, model_id, system, prompt, temperature, seed, max_tokens)
    response = {
        "text": dispatched["text"],
        "provider": provider,
        "model": model_id,
        "cached": False,
        "usage": dispatched.get("usage", {}),
        "task": task,
    }

    if not no_cache:
        _cache_put(
            key=key,
            request={
                "provider": provider,
                "model": model_id,
                "system": system,
                "prompt": prompt,
                "temperature": temperature,
                "seed": seed,
                "max_tokens": max_tokens,
                "task": task,
            },
            response={"text": dispatched["text"], "usage": dispatched.get("usage", {})},
            provider=provider,
            model=model_id,
        )

    if not is_anti_cheat:
        _update_last_implementer(provider)

    return response


def council_of_models(
    *,
    prompt: str,
    system: str | None = None,
    task: str = "cross_verify",
    temperature: float = 0.0,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Fan out to every family in council.families at the opus tier.

    Sequential, not async (keep deps minimal). Each result is a chat-shaped
    dict plus 'verdict_position' (1/2/3). When a provider's key is missing,
    include a placeholder entry rather than dropping it — the human adjudicator
    needs to see what was unavailable, not infer it from list length.

    Raises EmptyCouncilError only if zero providers have keys.
    """
    cfg = load_config()
    families: list[str] = cfg["council"]["families"]
    results: list[dict[str, Any]] = []

    available_providers: list[str] = []
    for position, family in enumerate(families, start=1):
        if family not in cfg["providers"]:
            results.append(
                {
                    "provider": family,
                    "model": None,
                    "text": None,
                    "error": "unknown_provider",
                    "verdict_position": position,
                    "cached": False,
                    "usage": {},
                    "task": task,
                }
            )
            continue
        if not _provider_has_key(cfg, family):
            env_var = cfg["providers"][family]["env"]
            results.append(
                {
                    "provider": family,
                    "model": _model_id_for(cfg, family, "opus"),
                    "text": None,
                    "error": "missing_key",
                    "env_var": env_var,
                    "verdict_position": position,
                    "cached": False,
                    "usage": {},
                    "task": task,
                }
            )
            continue
        available_providers.append(family)

        model_id = _model_id_for(cfg, family, "opus")
        key = _cache_key(family, model_id, system, prompt, temperature, seed)
        cached = _cache_get(key)
        if cached is not None:
            results.append(
                {
                    "text": cached.get("text"),
                    "provider": family,
                    "model": model_id,
                    "cached": True,
                    "usage": cached.get("usage", {}),
                    "task": task,
                    "verdict_position": position,
                }
            )
            continue

        dispatched = _dispatch(family, model_id, system, prompt, temperature, seed, 4096)
        _cache_put(
            key=key,
            request={
                "provider": family,
                "model": model_id,
                "system": system,
                "prompt": prompt,
                "temperature": temperature,
                "seed": seed,
                "max_tokens": 4096,
                "task": task,
            },
            response={"text": dispatched["text"], "usage": dispatched.get("usage", {})},
            provider=family,
            model=model_id,
        )
        results.append(
            {
                "text": dispatched["text"],
                "provider": family,
                "model": model_id,
                "cached": False,
                "usage": dispatched.get("usage", {}),
                "task": task,
                "verdict_position": position,
            }
        )

    if not available_providers:
        raise EmptyCouncilError(
            f"council_of_models: no provider in {families} has a key set. "
            "Add at least one of ANTHROPIC_API_KEY / OPENAI_API_KEY / GOOGLE_API_KEY to .env."
        )

    return results


# ---------------------------------------------------------------------------
# CLI


def _read_prompt(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text()


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="model_client",
        description="Canonical multi-provider model wrapper (CLI).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_chat = sub.add_parser("chat", help="dispatch a single chat completion")
    p_chat.add_argument("--task", required=True)
    p_chat.add_argument(
        "--prompt-file", required=True, help="path to prompt file, or '-' for stdin"
    )
    p_chat.add_argument("--system", default=None)
    p_chat.add_argument("--implementer-family", default=None)
    p_chat.add_argument("--no-cache", action="store_true")
    p_chat.add_argument("--temperature", type=float, default=0.0)
    p_chat.add_argument("--seed", type=int, default=None)
    p_chat.add_argument("--max-tokens", type=int, default=4096)

    p_council = sub.add_parser("council", help="fan out to the council of models")
    p_council.add_argument("--prompt-file", required=True)
    p_council.add_argument("--system", default=None)
    p_council.add_argument("--task", default="cross_verify")
    p_council.add_argument("--temperature", type=float, default=0.0)
    p_council.add_argument("--seed", type=int, default=None)

    p_pick = sub.add_parser(
        "pick-different",
        help="print provider name that differs from --implementer (for shell hooks)",
    )
    p_pick.add_argument("--implementer", required=True)
    p_pick.add_argument("--preferred", default=None)

    args = parser.parse_args()

    try:
        if args.cmd == "chat":
            result = chat(
                task=args.task,
                prompt=_read_prompt(args.prompt_file),
                system=args.system,
                temperature=args.temperature,
                seed=args.seed,
                max_tokens=args.max_tokens,
                implementer_family=args.implementer_family,
                no_cache=args.no_cache,
            )
            print(json.dumps(result, indent=2))
            return 0

        if args.cmd == "council":
            results = council_of_models(
                prompt=_read_prompt(args.prompt_file),
                system=args.system,
                task=args.task,
                temperature=args.temperature,
                seed=args.seed,
            )
            print(json.dumps(results, indent=2))
            return 0

        if args.cmd == "pick-different":
            cfg = load_config()
            preferred = args.preferred
            if preferred is None:
                # Default: walk fallback_order from the top.
                preferred = cfg["anti_cheat_routing"]["fallback_order"][0]
            chosen = pick_different_family(preferred, args.implementer)
            print(chosen)
            return 0

    except (MissingAPIKeyError, UnknownTaskError, EmptyCouncilError, AntiCheatViolation) as e:
        print(f"ERROR: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
