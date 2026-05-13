#!/usr/bin/env python3
import json
import re
import sys
from collections.abc import Iterable
from typing import Any

SECRET_PATTERNS = [
    r"\bsk-[A-Za-z0-9]{20,}\b",
    r"\bghp_[A-Za-z0-9]{20,}\b",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"\bAIza[0-9A-Za-z\-_]{20,}\b",
    r"-----BEGIN (?:RSA|EC|OPENSSH|DSA) PRIVATE KEY-----",
]

SAFE_PLACEHOLDER_HINTS = [
    "YOUR_",
    "REPLACE_ME",
    "example",
    "placeholder",
    "<secret>",
    "<token>",
]


def flatten_strings(obj: Any) -> Iterable[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from flatten_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from flatten_strings(value)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    tool_input = payload.get("tool_input", {})
    haystacks = list(flatten_strings(tool_input))

    for text in haystacks:
        lowered = text.lower()
        if any(h.lower() in lowered for h in SAFE_PLACEHOLDER_HINTS):
            continue
        for pattern in SECRET_PATTERNS:
            if re.search(pattern, text):
                response = {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            "Potential secret detected in edit content. "
                            "Use environment variables, secret managers, or "
                            "documented placeholders instead."
                        ),
                        "additionalContext": (
                            "If this is intentional example text, replace it with a "
                            "clearly fake placeholder such as YOUR_API_KEY."
                        ),
                    }
                }
                print(json.dumps(response))
                return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
