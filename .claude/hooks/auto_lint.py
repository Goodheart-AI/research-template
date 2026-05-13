#!/usr/bin/env python3
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    tool_input = payload.get("tool_input", {})
    tool_response = payload.get("tool_response", {})

    file_path = (
        tool_input.get("file_path")
        or tool_response.get("filePath")
        or tool_response.get("file_path")
    )

    if not file_path:
        return 0

    path = Path(file_path)
    if not path.exists() or path.suffix != ".py":
        return 0

    before = sha256(path)
    try:
        subprocess.run(
            ["uv", "run", "ruff", "format", str(path)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return 0

    after = sha256(path)
    if before == after:
        return 0

    response = {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": (
                f"`ruff format` modified {path}. "
                "Re-read the file before relying on its exact contents."
            ),
        }
    }
    print(json.dumps(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
