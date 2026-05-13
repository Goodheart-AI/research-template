# Safe edits to `.claude/settings.json`

When curate archives a hook, two things must happen atomically: the hook file moves to `docs/hooks-archive/`, AND its registration is removed from `.claude/settings.json`. Restore reverses both. This file documents the safe way to edit settings.json.

## The cardinal rule: never regex on JSON

`.claude/settings.json` is parsed by Claude Code. A malformed file silently disables ALL hooks. `sed`/`grep`/regex on JSON is a footgun — comma placement, escaped quotes, nested object boundaries all break it. **Always parse with Python's `json` module, mutate the in-memory dict, write back with `json.dump`.**

## Settings.json shape

The relevant subtree:

```json
{
  "hooks": {
    "PreToolUse":  [{ "matcher": "Bash", "hooks": [{"type": "command", "command": "python3 .claude/hooks/enforce_uv.py"}] }],
    "PostToolUse": [{ "matcher": "Write|Edit|MultiEdit", "hooks": [{"type": "command", "command": "..."}] }],
    "SessionStart": [{ "hooks": [{"type": "command", "command": "bash .claude/hooks/session_start_load_context.sh"}] }],
    "Stop":         [{ "hooks": [{"type": "command", "command": "python3 .claude/hooks/stop_research_checklist.py"}] }]
  }
}
```

So a hook entry lives at:

```
settings["hooks"][<EventName>][i]["hooks"][j]["command"]
```

where `<EventName>` is one of `PreToolUse | PostToolUse | SessionStart | Stop` and `command` is a string like `"python3 .claude/hooks/<file>.py"` or `"bash .claude/hooks/<file>.sh"`. The outer array `[i]` groups hooks by `matcher` (e.g. all `Bash` hooks together); the inner array `[j]` is the list of commands under that matcher. Both arrays may have multiple entries — don't assume `i=0` or `j=0`.

## Identifying a hook

To find a hook entry by file path (e.g. `auto_lint.py`):

1. Iterate every event in `settings["hooks"]`.
2. Iterate every matcher group in that event.
3. Iterate every command in `group["hooks"]`.
4. Match if `<filename>` is a substring of `command["command"]` (path-match, not exact equality — leading `python3 ` / `bash ` and the `.claude/hooks/` prefix vary).

This three-level walk is mandatory because the file path is the only stable identifier; Claude Code doesn't give hooks names.

## Safe-edit Python snippet

Use this exact pattern. Drop into a temp `.py` file in `scripts/curate/` (NOT committed long-term — it's a one-shot) and `uv run python` it from the skill's bash step.

```python
import json, pathlib

settings_path = pathlib.Path(".claude/settings.json")
settings = json.loads(settings_path.read_text())
target_file = "auto_lint.py"   # filename to archive (or restore)

# Remove every entry whose command references target_file.
for event_name, event_groups in settings.get("hooks", {}).items():
    for group in event_groups:
        group["hooks"] = [h for h in group.get("hooks", [])
                          if target_file not in h.get("command", "")]
    # Drop now-empty matcher groups so they don't clutter the file.
    settings["hooks"][event_name] = [g for g in event_groups if g.get("hooks")]

settings_path.write_text(json.dumps(settings, indent=2) + "\n")
```

Notes:
- `indent=2` matches the existing file style. Don't switch indentation; it pollutes diffs.
- Trailing newline (`+ "\n"`) — POSIX file convention, prevents nuisance no-newline-at-EOF warnings.
- We DON'T preserve key order across the whole file. Python 3.7+ dicts preserve insertion order, and `json.loads` → `json.dumps` round-trip preserves it as long as you only mutate `hooks`. If you need to mutate other top-level keys later, double-check the diff.
- Reading-modifying-writing in one process means no partial writes. If the process dies between read and write, the file is untouched.

## Restoring a hook

To restore a hook (`/curate-template restore <name>`), you need to know which event to add it back under. The `.claude/hooks/_manifest.yaml` is the source of truth. Read it, look up the hook's `event` field (added by W1.1 if not yet present — fall back to mapping by convention: `enforce_*` / `pre_*` → PreToolUse, `post_*` → PostToolUse, `session_start_*` → SessionStart, `stop_*` → Stop).

```python
import json, yaml, pathlib

settings_path = pathlib.Path(".claude/settings.json")
manifest = yaml.safe_load(pathlib.Path(".claude/hooks/_manifest.yaml").read_text())
settings = json.loads(settings_path.read_text())

name = "auto_lint"
entry = manifest["hooks"][name]
event = entry.get("event", "PostToolUse")     # manifest-driven, fall back to PostToolUse
matcher = entry.get("matcher", "Write|Edit|MultiEdit")
command = f"python3 .claude/hooks/{name}.py"  # bash for .sh hooks

settings.setdefault("hooks", {}).setdefault(event, [])

# Try to find an existing matcher group to append to; else create one.
target_group = next((g for g in settings["hooks"][event] if g.get("matcher") == matcher), None)
if target_group is None:
    target_group = {"matcher": matcher, "hooks": []} if matcher else {"hooks": []}
    settings["hooks"][event].append(target_group)
target_group["hooks"].append({"type": "command", "command": command})

settings_path.write_text(json.dumps(settings, indent=2) + "\n")
```

The matcher-group reuse keeps the file tidy: multiple hooks against the same matcher (e.g. all `Write|Edit|MultiEdit` PostToolUse hooks) stay grouped, matching the existing settings.json structure.

## When _manifest.yaml lacks `event`/`matcher`

The Phase 2 W1.1 manifest only declares `required`, `domain`, `description`. If `event` and `matcher` aren't there yet, infer:

| Hook filename pattern               | Event         | Matcher                  |
|-------------------------------------|---------------|--------------------------|
| `enforce_*.py`, `pre_bash_*.py`     | PreToolUse    | `Bash` (for bash hooks) or `Write\|Edit\|MultiEdit` (for edit hooks) |
| `secret_scan.py`, `enforce_model_*` | PreToolUse    | `Write\|Edit\|MultiEdit` |
| `auto_lint.py`, `post_edit_*.py`    | PostToolUse   | `Write\|Edit\|MultiEdit` |
| `session_start_*`                   | SessionStart  | (none — applies to event itself) |
| `stop_*`                            | Stop          | (none) |
| `supervisor_lite.py`                | PreToolUse    | `Bash`                   |

Better: when W1.1 catches up, the manifest gains explicit `event` and `matcher` fields and the fallback above becomes unused.

## Verification after edit

Always run `python -c "import json; json.load(open('.claude/settings.json'))"` after a write. If it raises, restore from `git diff` (the file is staged or unstaged — `git checkout .claude/settings.json` recovers). Never let curate exit with a broken settings.json — every future Claude Code session will silently lose its hooks.
