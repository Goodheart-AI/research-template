#!/usr/bin/env python3
"""Simplified research coordinator.

A lightweight version of the O(1) orchestration pattern for small teams (1-5 agents).
Serializes heavy verification work so multiple agent sessions don't compete for CPU.

Usage:
    uv run python scripts/coordinator.py enqueue verify
    uv run python scripts/coordinator.py enqueue cross_verify --prompt-file path/to/prompt.txt
    uv run python scripts/coordinator.py run-now
    uv run python scripts/coordinator.py status

Job types:
    verify        — runs scripts/verify.sh under the COORDINATOR_BYPASS guard
    cross_verify  — fans out to the council via scripts/model_client.py and stores
                    the JSON output under .coordinator/council_<ts>.json
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

QUEUE_DIR = Path(".coordinator")
QUEUE_FILE = QUEUE_DIR / "queue.json"
LOCK_FILE = QUEUE_DIR / "coordinator.lock"
RESULTS_FILE = QUEUE_DIR / "last_result.json"


def _ensure_dir() -> None:
    QUEUE_DIR.mkdir(exist_ok=True)
    if not (QUEUE_DIR / ".gitignore").exists():
        (QUEUE_DIR / ".gitignore").write_text("*\n")


def _read_queue() -> list[dict]:
    if QUEUE_FILE.exists():
        return json.loads(QUEUE_FILE.read_text())
    return []


def _write_queue(queue: list[dict]) -> None:
    QUEUE_FILE.write_text(json.dumps(queue, indent=2))


def _try_lock() -> bool:
    """Simple file-based lock. Returns True if lock acquired."""
    try:
        LOCK_FILE.touch(exist_ok=False)
        return True
    except FileExistsError:
        # Check if lock is stale (older than 10 minutes)
        if LOCK_FILE.exists():
            age = time.time() - LOCK_FILE.stat().st_mtime
            if age > 600:
                LOCK_FILE.unlink()
                LOCK_FILE.touch(exist_ok=False)
                return True
        return False


def _release_lock() -> None:
    if LOCK_FILE.exists():
        LOCK_FILE.unlink()


_KNOWN_JOB_TYPES = ("verify", "cross_verify")


def _run_council(job: dict) -> None:
    """Fan out to the council via scripts/model_client.py and persist the JSON output."""
    prompt_path = job.get("prompt_path")
    if not prompt_path:
        job["status"] = "error"
        job["stderr"] = "cross_verify job missing prompt_path"
        return
    result = subprocess.run(
        [
            "uv",
            "run",
            "python",
            "scripts/model_client.py",
            "council",
            "--prompt-file",
            prompt_path,
        ],
        capture_output=True,
        text=True,
    )
    job["status"] = "pass" if result.returncode == 0 else "fail"
    job["exit_code"] = result.returncode
    output_path = QUEUE_DIR / f"council_{int(time.time())}.json"
    try:
        output_path.write_text(result.stdout or "[]")
        job["council_result_path"] = str(output_path)
    except OSError as e:
        job["stderr"] = f"could not write {output_path}: {e}"
    if result.stderr:
        job["stderr"] = (job.get("stderr", "") + "\n" + result.stderr[-2000:]).strip()


def enqueue(job_type: str, prompt_path: str | None = None) -> None:
    """Add a job to the queue.

    Coalesces duplicate job types only when they carry no per-invocation
    payload (cross_verify is *not* coalesced — every prompt is its own job).
    """
    _ensure_dir()
    queue = _read_queue()

    if job_type == "cross_verify" and not prompt_path:
        print("cross_verify requires --prompt-file <path>.")
        return

    # Coalesce only for payload-less job types.
    if job_type == "verify":
        pending_types = {j["type"] for j in queue if j.get("status") == "pending"}
        if job_type in pending_types:
            print(f"Job '{job_type}' already queued, coalescing.")
            return

    entry: dict = {
        "type": job_type,
        "status": "pending",
        "queued_at": time.time(),
    }
    if prompt_path:
        entry["prompt_path"] = prompt_path
    queue.append(entry)
    _write_queue(queue)
    print(f"Queued: {job_type}" + (f" ({prompt_path})" if prompt_path else ""))


def run_now() -> None:
    """Execute pending jobs immediately, serialized."""
    _ensure_dir()

    if not _try_lock():
        print("Another coordinator run is in progress. Waiting...")
        for _ in range(60):
            time.sleep(1)
            if _try_lock():
                break
        else:
            print("Timed out waiting for lock.")
            return

    try:
        queue = _read_queue()
        pending = [j for j in queue if j.get("status") == "pending"]

        if not pending:
            print("No pending jobs.")
            return

        for job in pending:
            job_type = job["type"]
            print(f"Running: {job_type}")
            job["status"] = "running"
            job["started_at"] = time.time()
            _write_queue(queue)

            if job_type == "verify":
                result = subprocess.run(
                    ["bash", "scripts/verify.sh"],
                    capture_output=True,
                    text=True,
                    env={**os.environ, "COORDINATOR_BYPASS": "1"},
                )
                job["status"] = "pass" if result.returncode == 0 else "fail"
                job["exit_code"] = result.returncode
                job["stdout"] = result.stdout[-2000:] if result.stdout else ""
                job["stderr"] = result.stderr[-2000:] if result.stderr else ""
            elif job_type == "cross_verify":
                _run_council(job)
            else:
                print(f"Unknown job type: {job_type}")
                job["status"] = "error"

            job["completed_at"] = time.time()
            _write_queue(queue)

            # Save last result for quick status checks
            RESULTS_FILE.write_text(
                json.dumps(
                    {
                        "type": job_type,
                        "status": job["status"],
                        "completed_at": job["completed_at"],
                    },
                    indent=2,
                )
            )

        print(f"Completed {len(pending)} job(s).")
    finally:
        _release_lock()


def status() -> None:
    """Show queue status and last result."""
    _ensure_dir()
    queue = _read_queue()
    pending = [j for j in queue if j.get("status") == "pending"]
    completed = [j for j in queue if j.get("status") in ("pass", "fail", "error")]

    print(f"Pending: {len(pending)}")
    print(f"Completed: {len(completed)}")

    if RESULTS_FILE.exists():
        last = json.loads(RESULTS_FILE.read_text())
        print(f"Last result: {last.get('type')} = {last.get('status')}")
    else:
        print("Last result: none")

    if LOCK_FILE.exists():
        age = time.time() - LOCK_FILE.stat().st_mtime
        print(f"Lock held: {age:.0f}s")
    else:
        print("Lock: free")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: coordinator.py [enqueue <type> [--prompt-file PATH] | run-now | status]")
        return 1

    cmd = sys.argv[1]
    if cmd == "enqueue":
        job_type = sys.argv[2] if len(sys.argv) > 2 else "verify"
        prompt_path: str | None = None
        if "--prompt-file" in sys.argv:
            idx = sys.argv.index("--prompt-file")
            if idx + 1 < len(sys.argv):
                prompt_path = sys.argv[idx + 1]
        enqueue(job_type, prompt_path=prompt_path)
    elif cmd == "run-now":
        run_now()
    elif cmd == "status":
        status()
    else:
        print(f"Unknown command: {cmd}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
