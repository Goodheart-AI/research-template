# Prompting Guide

This repo treats prompting as context design, not magic phrasing.

## The base template
Use this structure whenever a task matters:

```text
Context:
[background]

Goal:
[what needs to happen]

Output format:
[bullets / memo / plan / diff / checklist]

Constraints:
[time, libraries, style, risks, things to avoid]

Verification:
[how we will know this is correct or useful]
```

## Better prompting patterns

### 1. Ask for clarification first
Good for vague tasks:
- “Before implementing, ask focused questions until the task is specific enough to plan.”

### 2. Separate planning from implementation
Good for substantial work:
- “Do not edit files yet. First give me a numbered plan and a verification strategy.”

### 3. Ask for assumptions
Good when uncertainty matters:
- “List any assumptions you are making and mark anything uncertain.”

### 4. Ask for adversarial critique
Good for reviewing:
- “Act as a skeptical reviewer. What is likely to be wrong, missing, or overstated?”

### 5. Ask for the smallest useful step
Good for avoiding overbuilding:
- “What is the minimal viable experiment or smallest change that would reduce uncertainty the most?”

### 6. Brief a collaborator's agent (context handoff for humans)
Good when you ship something overnight and a teammate will pick it up cold:
- "Package this change as a short prompt my collaborator's agent can consume. Include: a one-paragraph what-changed, the diff summary by file, the key decisions and *why*, the files I'd start reading first, and the open follow-ups. Output as a Slack-pasteable block." Send the output in chat; their agent ingests it and they walk into the day already aligned. Less synchronous meeting time, less catch-up debt.

### 7. Diagnose a metric regression via git history
Good when results shifted and you don't know why:
- "Metrics for this experiment shifted in the past N days. My theories are X, Y, Z. Walk the git history (commit messages + diffs) and tell me when these changes were made so we can diagnose what produced the result." The agent reads commits and diffs in 20–30 minutes; this is why each TODO must be a clean separable commit with a real message (AGENTS.md §5).

### 8. Correct via chat, not by editing the file yourself
Good when the agent's output has a defect you can articulate:
- "In `path/to/file.py`, the function `foo` should also handle the case where `bar` is empty by returning the identity transform. Make this edit and confirm it didn't break the existing test." Routing the fix through chat keeps the agent's context in sync with the file. Direct edits leave the agent reasoning over a stale mental model.

## Bad prompting habits
- giving the task with no success criterion
- asking for code and deep reasoning simultaneously when the task is still fuzzy
- asking for confidence instead of evidence
- changing the request repeatedly without updating the spec

## Good review prompts
- “What would make this result untrustworthy?”
- “What tests or sanity checks are missing?”
- “Where is the biggest hidden assumption?”
- “If this were wrong, where would the bug most likely be?”

## Good synthesis prompts
- “Compare these sources, note disagreements, and say what remains unresolved.”
- “Summarize this for a reader who needs the decision, not the entire background.”

## Good implementation prompts
- “Use the existing repo patterns. Keep the diff small. State what you changed and how it was verified.”
