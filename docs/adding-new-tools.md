# Adding New Tools, Libraries, or Codebases

This process is designed to keep experimentation fast without turning the repo into chaos.

## When to add something
Add a new tool or library only if it removes a real recurring bottleneck or enables a clearly valuable experiment.

## Process

### 1. Clarify the job to be done
Ask:
- what exact bottleneck are we trying to remove?
- what would success look like?
- what is the smallest adoption step?

### 2. Prefer reading before integrating
If you are evaluating an external codebase:
- inspect the docs
- query repo documentation tools if available
- only clone locally if it seems promising

### 3. Clone references deliberately
If the codebase is worth studying closely, put it in a references folder or a clearly separated local area.

Example:
```bash
mkdir -p references
cd references
git clone <repo-url>
```

Do not mix external reference repos into the main project tree casually.

### 4. Write a short internal note
For each serious candidate, record:
- what it is
- why it might matter
- core API / interface notes
- obvious risks
- whether to adopt, defer, or reject

### 5. Teach the agents
If the library becomes part of the workflow:
- add the durable guidance to `docs/`
- add or update a skill if it changes the working method
- mention it in `CLAUDE.md` only if it becomes a durable repo truth

### 6. Add verification
If the new library affects correctness-sensitive paths, define:
- smoke test
- sanity check
- regression test if needed

## Anti-patterns
- adding a tool because it is trendy
- adopting a library before knowing the minimum viable use case
- pasting giant undocumented code into the repo
- depending on transient chat memory rather than docs

## Decision template
- Tool / library:
- Problem it solves:
- Why current stack is insufficient:
- Minimal adoption step:
- Verification:
- Recommendation:
