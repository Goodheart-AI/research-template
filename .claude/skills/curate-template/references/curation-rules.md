# Curation Rules — the filter logic, exhaustively

Curation maps two user inputs (project-type, selected-domains) to two outputs (skills-to-archive, hooks-to-archive). This file is the source of truth; the SKILL.md body delegates the logic here.

## Inputs

- `user_project_type` — exactly one of `pipeline | within-dist | novel`.
- `user_domains` — non-empty subset of `{core, research-method, lit, interp, evals, governance, agency, infra}`. Multiple allowed; `core` is always implicitly included.

## Skill archive rule

A skill is **candidate-for-archive** iff:

```
skill.criticality != "core"
AND
(skill.domain not in user_domains
 OR  user_project_type not in skill.project_types)
```

In plain English: a skill is archived if (a) it isn't a core-criticality skill that every project needs AND (b) either its domain doesn't match what the user picked OR its project_types don't include the user's project_type.

### What survives unconditionally (criticality: core)

Every skill with `criticality: core` survives **regardless** of domain or project_type. These are the bedrock skills every research project needs:

- `interview` (core / [pipeline, within-dist, novel] / **core**)

That's the only `criticality: core` skill in the current 12-skill set. The other 11 may be filtered.

### Special-case overrides

Two non-obvious rules override the base filter:

1. **Novel R&D forces `lit` retention.** If `user_project_type == "novel"`, do NOT archive any skill with `domain: lit` even if `lit` isn't in `user_domains`. Reason: novel research is bottlenecked on prior-art comprehension. Without `literature-review`, a novel project lacks an MVE for the most important first move (finding the closest published baseline). The user's domain choice can omit `lit` and we still keep it.

2. **Cross-verify is `[within-dist, novel]`.** `cross-verify` has `project_types: [within-dist, novel]` (not `pipeline`). If `user_project_type == "pipeline"`, the base rule will mark it candidate-for-archive. **Confirm with the user** before archiving — there are pipeline projects (e.g. a high-stakes deployment pipeline) where cross-model verification still adds value. Don't quietly drop it.

### Manual override

After computing the candidate-for-archive set, the workflow's step 4 (Preview) lets the user toggle any item: "keep this one" or "also archive this other one." Manual overrides win. The base filter is a recommendation, not a verdict.

## Hook archive rule

A hook is **candidate-for-archive** iff:

```
hook.required == False
AND
hook.domain not in user_domains
```

Required hooks (`required: true`) are mandatory regardless of domain — they protect against destructive bash, leaked secrets, hardcoded model IDs, and raw `python` invocations. Don't filter them.

The current required hooks: `enforce_uv`, `pre_bash_block_destructive`, `enforce_model_aliases`, `secret_scan`. The optional ones: `auto_lint`, `supervisor_lite`, `session_start_load_context`, `stop_research_checklist`, `post_edit_notebook_hygiene`.

Hooks have a `multi-agent` and `infra` domain that aren't in the standard user-domain list — those map to user intent ("Am I running multi-agent workflows?" / "Do I want lint automation?") rather than research subdomain. Treat them as opt-in: archive unless the user explicitly says "yes, I run multi-agent" or "yes, lint on save."

## 2x2 Sanity-check matrix

What gets archived in each cell, assuming the user picks **exactly one domain** plus implicit `core`. Skills only (hooks follow the same pattern with smaller numerator).

|                              | **Pipeline project**                                                                                          | **Novel R&D project**                                                                                       |
|------------------------------|---------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| **Domain: interp** (research-method) | Archive: `literature-review` (lit), `cross-verify` (project_type mismatch — confirm first)            | Archive: nothing. (Novel forces `lit` retention; all research-method skills match; interp tag reserved.) |
| **Domain: governance** (no research-method skills tagged)  | Archive: `cross-verify` (pt mismatch + domain mismatch — confirm), `literature-review` (domain mismatch), all `research-method` skills with domain mismatch. Keep: `interview`, `plan`, `spec-builder`, `handoff`, `skill-creator`. | Archive: most `research-method` skills (domain mismatch). Keep: `lit` skills (novel override), all `core`. |

Reading the matrix: a pipeline + interp project keeps the research-method backbone (`derisk`, `experiment`, `verify`, `review`, `anchor-paper-to-code`) plus core; archives lit and confirms cross-verify. A novel + governance project archives most research-method skills (they're not governance) but keeps `literature-review` thanks to the override.

### Worked examples

- **"Novel mech-interp on small LMs"** → `project_type=novel`, `domains={research-method, interp}`. Archive set: empty (novel forces lit retention; all research-method skills survive; interp is reserved so nothing's tagged it yet). Good — this user wants the full research toolkit.
- **"Within-dist replication of an evals paper"** → `project_type=within-dist`, `domains={research-method, evals}`. Archive set: empty by base rule. `cross-verify` matches `within-dist` so it survives.
- **"Pipeline: ship a fine-tuned model behind an API"** → `project_type=pipeline`, `domains={research-method, infra}`. Candidate-for-archive: `cross-verify` (pt mismatch — confirm), `literature-review` (domain mismatch). User likely confirms both archives; gets a leaner pipeline-flavored skill library.
- **"Pure governance memo, no code"** → `project_type=novel`, `domains={governance}`. Candidate-for-archive: every `research-method` skill (domain mismatch). Override: keep `literature-review` (novel forces lit). Result: a minimal toolbox of `interview`, `plan`, `spec-builder`, `handoff`, `skill-creator`, `literature-review`.

## Algorithm (pseudocode)

```python
def candidates_for_archive(skills, hooks, project_type, user_domains):
    archive_skills = []
    for s in skills:
        if s.criticality == "core":
            continue
        domain_mismatch = s.domain not in user_domains
        pt_mismatch = project_type not in s.project_types
        if not (domain_mismatch or pt_mismatch):
            continue
        # Special-case overrides
        if project_type == "novel" and s.domain == "lit":
            continue  # novel forces lit retention
        archive_skills.append(s)

    archive_hooks = [h for h in hooks
                     if not h.required and h.domain not in user_domains]
    return archive_skills, archive_hooks
```

Then the workflow's Preview step lets the user manually override. The Preview is non-skippable — never auto-archive without confirmation, even when the rule is unambiguous. Curation is a moment of explicit reflection about what skills the project actually needs.
