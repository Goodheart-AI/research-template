"""Mocked tests for scripts/model_client.py.

No real SDK calls. Each test creates a fake config in a tmp_path repo root,
monkeypatches env vars, and stubs the `_dispatch_*` functions so dispatch is
deterministic and offline.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

# Make scripts/model_client.py importable without modifying pyproject.toml.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts import model_client  # noqa: E402
from scripts.model_client import (  # noqa: E402
    MissingAPIKeyError,
    UnknownTaskError,
    chat,
    council_of_models,
    resolve_task,
)


def _fake_config() -> dict[str, Any]:
    return {
        "providers": {
            "anthropic": {
                "env": "ANTHROPIC_API_KEY",
                "sdk": "anthropic",
                "models": {
                    "opus": "claude-opus-test",
                    "sonnet": "claude-sonnet-test",
                    "haiku": "claude-haiku-test",
                },
                "default_for_aliases": ["fast_operator"],
            },
            "openai": {
                "env": "OPENAI_API_KEY",
                "sdk": "openai",
                "models": {
                    "opus": "gpt-test-opus",
                    "sonnet": "gpt-test-sonnet",
                },
                "default_for_aliases": ["second_opinion"],
            },
            "google": {
                "env": "GOOGLE_API_KEY",
                "sdk": "google-generativeai",
                "models": {
                    "opus": "gemini-test-opus",
                    "sonnet": "gemini-test-sonnet",
                },
                "default_for_aliases": ["third_opinion"],
            },
        },
        "aliases": {
            "fast_operator": {"tier": "sonnet", "preferred_provider": "anthropic"},
            "second_opinion": {
                "tier": "opus",
                "preferred_provider": "openai",
                "must_differ_from": "implementer_family",
            },
            "third_opinion": {"tier": "opus", "preferred_provider": "google"},
            "supervisor": {"tier": "opus", "preferred_provider": "anthropic"},
        },
        "tasks": {
            "plan": {"alias": "supervisor"},
            "implement": {"alias": "fast_operator"},
            "review": {"alias": "second_opinion", "anti_cheat": True},
            "cross_verify": {"council": ["fast_operator", "second_opinion", "third_opinion"]},
        },
        "anti_cheat_routing": {
            "applies_to_tasks": ["review", "test_writer", "cross_verify"],
            "fallback_order": ["openai", "google", "anthropic"],
        },
        "council": {"size": 3, "families": ["anthropic", "openai", "google"]},
        "cache": {
            "dir": ".model-cache",
            "key_fields": ["provider", "model", "system", "prompt", "temperature", "seed"],
        },
        "policy": {
            "do_not_hardcode_provider_model_ids": True,
            "fail_loudly_on_missing_key": True,
            "wrapper_path": "scripts/model_client.py",
        },
    }


@pytest.fixture
def fake_template(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Build a temp repo with config/models.json and all three keys set, then chdir into it."""
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "models.json").write_text(json.dumps(_fake_config()))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    # Reset module-level caches so each test sees a fresh load.
    monkeypatch.setattr(model_client, "_CONFIG_CACHE", None)
    monkeypatch.setattr(model_client, "_REPO_ROOT_CACHE", None)
    return tmp_path


def test_resolve_task_basic(fake_template: Path) -> None:
    provider, model_id = resolve_task("plan")
    assert provider == "anthropic"
    assert model_id == "claude-opus-test"


def test_resolve_task_anti_cheat_swaps_family(fake_template: Path) -> None:
    # implementer was anthropic; reviewer must not be anthropic.
    # preferred is openai, which already differs, so we expect openai.
    provider, model_id = resolve_task("review", implementer_family="anthropic")
    assert provider == "openai"
    assert model_id == "gpt-test-opus"


def test_anti_cheat_raises_when_no_alternate_has_key(
    fake_template: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Only ANTHROPIC key set; reviewer can't be anthropic; nothing else has a key.
    # Surfaces as MissingAPIKeyError (actionable: add another key).
    # AntiCheatViolation would mean "fallback chain is empty in config" — different bug.
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(MissingAPIKeyError):
        resolve_task("review", implementer_family="anthropic")


def test_council_fans_out_to_three(fake_template: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_anthropic(model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": f"anthropic:{model_id}", "usage": {"input_tokens": 1, "output_tokens": 1}}

    def _fake_openai_compat(provider_cfg, model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": f"openai:{model_id}", "usage": {"input_tokens": 1, "output_tokens": 1}}

    def _fake_google(model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": f"google:{model_id}", "usage": {"input_tokens": 1, "output_tokens": 1}}

    monkeypatch.setattr(model_client, "_dispatch_anthropic", _fake_anthropic)
    monkeypatch.setattr(model_client, "_dispatch_openai_compatible", _fake_openai_compat)
    monkeypatch.setattr(model_client, "_dispatch_google", _fake_google)

    results = council_of_models(prompt="x")
    assert len(results) == 3
    providers = [r["provider"] for r in results]
    assert providers == ["anthropic", "openai", "google"]
    positions = [r["verdict_position"] for r in results]
    assert positions == [1, 2, 3]
    # All three should have dispatched (no errors).
    for r in results:
        assert "error" not in r
        assert r["text"] is not None


def test_council_records_missing_key_per_provider(
    fake_template: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    def _fake_anthropic(model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": "anthropic-only", "usage": {}}

    # The OpenAI/Google dispatchers should never be called — fail loud if they are.
    def _should_not_be_called(*a, **kw):  # noqa: ANN001, ANN003
        raise AssertionError("dispatch called for provider without a key")

    monkeypatch.setattr(model_client, "_dispatch_anthropic", _fake_anthropic)
    monkeypatch.setattr(model_client, "_dispatch_openai_compatible", _should_not_be_called)
    monkeypatch.setattr(model_client, "_dispatch_google", _should_not_be_called)

    results = council_of_models(prompt="x")
    assert len(results) == 3
    by_provider = {r["provider"]: r for r in results}
    assert by_provider["anthropic"]["text"] == "anthropic-only"
    assert by_provider["openai"]["error"] == "missing_key"
    assert by_provider["openai"]["text"] is None
    assert by_provider["google"]["error"] == "missing_key"
    assert by_provider["google"]["text"] is None


def test_cache_hit_skips_dispatch(fake_template: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    call_count = {"n": 0}

    def _fake_anthropic(model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        call_count["n"] += 1
        return {"text": "answer", "usage": {"input_tokens": 1, "output_tokens": 1}}

    monkeypatch.setattr(model_client, "_dispatch_anthropic", _fake_anthropic)

    first = chat(task="plan", prompt="hello")
    second = chat(task="plan", prompt="hello")

    assert first["cached"] is False
    assert second["cached"] is True
    assert second["text"] == "answer"
    assert call_count["n"] == 1


def test_cache_key_includes_seed(fake_template: Path) -> None:
    key_a = model_client._cache_key("p", "m", None, "hi", 0.0, 1)
    key_b = model_client._cache_key("p", "m", None, "hi", 0.0, 2)
    key_none = model_client._cache_key("p", "m", None, "hi", 0.0, None)
    assert key_a != key_b
    assert key_a != key_none
    assert key_b != key_none


def test_pick_different_family_walks_fallback_order(fake_template: Path) -> None:
    # implementer = anthropic; fallback_order = [openai, google, anthropic].
    # First non-anthropic provider with a key is openai.
    chosen = model_client.pick_different_family("openai", implementer_family="anthropic")
    assert chosen == "openai"


def test_unknown_task_raises(fake_template: Path) -> None:
    with pytest.raises(UnknownTaskError):
        resolve_task("nope")


def test_implementer_tracker_not_poisoned_by_review(
    fake_template: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _fake_anthropic(model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": "impl-out", "usage": {}}

    def _fake_openai_compat(provider_cfg, model_id, system, prompt, temperature, seed, max_tokens):  # noqa: ANN001
        return {"text": "review-out", "usage": {}}

    monkeypatch.setattr(model_client, "_dispatch_anthropic", _fake_anthropic)
    monkeypatch.setattr(model_client, "_dispatch_openai_compatible", _fake_openai_compat)

    # Implementer phase: anthropic should be recorded.
    chat(task="implement", prompt="do the thing")
    last_path = fake_template / ".model-cache" / "last_implementer.json"
    assert last_path.exists()
    assert json.loads(last_path.read_text())["provider"] == "anthropic"

    # Review phase: anti_cheat=True; must not overwrite last_implementer with the reviewer.
    chat(task="review", prompt="check the thing", implementer_family="anthropic")
    assert json.loads(last_path.read_text())["provider"] == "anthropic"
