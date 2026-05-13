# Tool Decision Framework

Use this doc when deciding which surface or model should handle a task.

## Core rule
Choose the lightest surface that can handle the job well while preserving visibility and verification.

## Surface selection

### Claude Code
Use when:
- the task spans multiple files
- you need repo-local rules, hooks, or skills
- you want MCP access inside the same loop
- you need a consistent team workflow

### Cursor
Use when:
- you want to read the code while thinking
- you are debugging manually
- you want a low-friction visual surface
- the agent is becoming too opaque

### Codex
Use when:
- you want a second implementation path
- you want cloud execution or worktrees
- you want a strong engineering critique or isolated implementation run

### ChatGPT
Use when:
- you need prior-art search
- you need long-form synthesis
- you need a research memo, architecture critique, or deep debugging analysis

### Claude Desktop / Cowork
Use when:
- the task is not primarily coding
- the user is non-technical
- local files matter but terminal fluency is not the bottleneck

## Task selection heuristics

### Use one model / surface when
- the task is small
- the context is already in the repo
- verification is straightforward

### Use multiple models / surfaces when
- the reasoning is long or ugly
- the result matters enough to warrant a second opinion
- you want implementation and review in parallel
- the task mixes code, docs, and outside research

## Anti-patterns
- choosing tools for vibes
- adding a second model before clarifying the task
- using the heaviest model for trivial work
- doing research in the wrong surface because “it is already open”

## Escalation ladder
1. Use the default surface.
2. Improve context.
3. Improve the spec.
4. Add verification.
5. Only then escalate to a second model or surface.

## Bottom line
The first answer to “which tool?” should usually be:
- whichever tool makes the task clear, visible, and checkable.
