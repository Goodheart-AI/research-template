---
name: skill-creator
description: Walk a researcher through creating their own domain-specific skill (or small skill system) for the kind of research they do. Scaffolds a .claude/skills/<name>/SKILL.md with valid frontmatter (plus a references/ dir if depth is needed).
when_to_use: When you keep re-explaining the same workflow to the model, when you want to encode a lab-specific procedure, or for the workshop "build your own skill" exercise. Use when the user says "make a skill", "create a skill", "I keep telling the model the same thing".
user-invocable: true
argument-hint: "[the workflow or thing you keep re-explaining]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: low
---

# Purpose
A skill is the DRY of the agentic era: a markdown file whose `description` frontmatter is a routing rule, and whose body is a procedure that loads on demand. This skill helps you make one for *your* research. Claude Code ships a bundled `/skill-creator`; this is the research-flavored on-ramp — same mechanics, tuned to "encode the workflow I do twice a week."

# The 2× rule
Make a skill the **second time** you write the same prompt scaffold by hand. Once is a one-off; twice is a pattern; the third through tenth time should be one command, not a re-typed wall of context. (It's the ratchet, applied to skills.) Don't make a skill for generic advice ("be careful", "write tests"), one-shot tasks, or anything that's really just a doc — skills encode *workflows*: a trigger, a sequence of steps, an output shape.

# Workflow — walk the user through it
1. **Find the workflow.** Ask: "What do you keep re-explaining to the model?" Pull out the trigger (when you reach for it), the steps (what you tell it to do), and the output (what you want back). If it's not a repeated workflow, say so and stop — point them at `docs/agent-skills-guide.md` for whether it should be a doc instead.
2. **Name it.** Lowercase, hyphenated, verb-or-noun-phrase (`run-ablation`, `check-leakage`, `port-baseline`). The name is the directory and the `/command`.
3. **Decide invocability.** Default: model-invokable (the model picks it up from the `description` when relevant — good for background knowledge and workflows). Set `disable-model-invocation: true` for **manual workflows with side effects** the model shouldn't trigger on its own (anything that writes data, spends money, kicks off a long run, or touches a one-way door). When in doubt and there are side effects: manual.
4. **Decide `context: fork`.** Add it if the skill reads a lot of files or generates intermediate noise you don't want in the parent session (codebase search, generating a report from a diff). It runs the skill in an isolated subagent and returns only the result.
5. **Decide dynamic injection.** If the skill needs fresh repo state, add a `` !`<command>` `` line in the body — e.g. `` !`git log --oneline -10` `` or `` !`./scripts/verify.sh 2>&1 | tail -5` `` — and its output is injected at invocation time, so the model doesn't have to run it manually.
6. **Pick manifest tags.** Ask the user for `domain`, `project_types`, and `criticality` (use defaults `research-method`, `[pipeline, within-dist, novel]`, `medium` if unsure). These three frontmatter fields let `/curate-template` filter the skill library per-project. Allowed values: `domain` ∈ `core | research-method | lit | interp | evals | governance | agency | infra`; `project_types` is a list drawn from `pipeline | within-dist | novel`; `criticality` ∈ `core | high | medium | low`.
7. **Scaffold it.** Write `.claude/skills/<name>/SKILL.md` from the template below. Keep the body **thin** — it loads into context every time the skill triggers.
8. **Push depth out.** Anything longer than the procedure — long reference material, prompt templates, examples, big checklists — goes in `references/<name>.md` (or a `*-template.md`) next to `SKILL.md`, and the body links to it. It loads only when needed. (See `.claude/skills/experiment/hypothesis-template.md` and `.claude/skills/anchor-paper-to-code/references/diff-prompt.md` for the pattern in this repo.)
9. **Show the user the scaffold.** Iterate. Tell them: restart the session, then use it — and the next time they catch themselves re-explaining something, run this skill again.

# Progressive disclosure — the rule
Only the `description` enters the system prompt. The body loads when the skill triggers. The `references/` files load only when the body points to them and the model follows the link. So: `description` carries the trigger, `SKILL.md` body carries the minimal procedure, `references/` carries the depth. A `SKILL.md` you can't read in a minute is too fat — split it.

# Rules
- Frontmatter must be valid: `name`, `description`, and (recommended) `when_to_use`. Keep `description` to one or two sentences that say *what it does and when to reach for it* — that's the routing rule.
- Thin body. If it's growing a manual, the manual goes in `references/`.
- Don't build a monolith; build a tool — small, composable (chain skills: one plans, one reviews), hackable (someone clones the repo and edits the `SKILL.md` for their lab).
- A skill is a workflow, not a doc and not generic advice.

# Read first
- `docs/agent-skills-guide.md` (the full reference — 2× rule, progressive disclosure, mechanics, philosophy)
- `.claude/skills/interview/SKILL.md` and `.claude/skills/anchor-paper-to-code/SKILL.md` (well-shaped examples in this repo: `when_to_use`, `references/`, `# Anti-patterns`, `context: fork`)
- Claude Code skills docs: <https://docs.claude.com/en/docs/claude-code/skills> (frontmatter fields, discovery, invocation)

# SKILL.md scaffold
```markdown
---
name: <lowercase-hyphenated>
description: <what it does + when to reach for it — this is the routing rule>
when_to_use: <the trigger conditions, plainly>
user-invocable: true
# disable-model-invocation: true   # uncomment for manual workflows with side effects
# context: fork                    # uncomment if it reads a lot / generates noise
argument-hint: "[what to pass it]"
domain: research-method            # pick one: core | research-method | lit | interp | evals | governance | agency | infra
project_types: [pipeline, within-dist, novel]   # subset of: pipeline | within-dist | novel
criticality: medium                # pick one: core | high | medium | low
---

# Purpose
<one paragraph: what this is, why it exists, what it optimizes for>

# Workflow
1. <step — smallest useful granularity>
2. ...
<!-- optional dynamic injection, e.g.: -->
<!-- Current state: !`git status --short` -->

# Rules
- <the constraints that matter>

# Read first
- <docs / files / reference repos the skill needs>
- references/<name>.md   <!-- if you pushed depth there -->

# Output template
<the shape of what the skill returns>

# Anti-patterns
- <the ways this skill gets misused>
```
(Drop the sections you don't need — the smallest useful skill is frontmatter + a short Workflow.)

# Anti-patterns
- Making a skill for something you've done once — wait for the 2nd time.
- Making a skill that's really a doc — encode workflows, not background facts (those go in `AGENTS.md` or `docs/`).
- A fat `SKILL.md` with everything inline — push the depth to `references/`.
- Forgetting `disable-model-invocation: true` on a skill with side effects — the model will trigger it when you didn't mean to.
