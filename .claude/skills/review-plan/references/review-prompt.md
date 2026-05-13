# Review prompt — exact template sent to the second-opinion model

The skill composes one prompt from this template, the principles file, and the three artifacts (`docs/roadmap.md`, `docs/TODO.md`, a `docs/design_doc.md` excerpt). It is sent via `scripts/model_client.py chat --task review --prompt-file <tmp>` — the `review` task in `config/models.json` resolves to the `second_opinion` alias and is `anti_cheat: true`, so the wrapper picks a different family from whatever drafted the plan.

The reviewer **must** return JSON only. No prose preamble, no Markdown fences, no apology.

---

## Output JSON schema (the reviewer's contract)

```json
{
  "verdict": "PASS",
  "findings": [
    {
      "principle": "1.1 No silent fallbacks",
      "violation": "Verbatim quote or paraphrase of the offending text.",
      "location": "docs/roadmap.md:42  or  docs/TODO.md§Vertical-1, step 3",
      "suggested_fix": "One-sentence concrete change."
    }
  ],
  "summary": "1-2 sentence overall verdict. State whether the plan exercises its falsifier in vertical-0 and whether any Group-1 violations remain."
}
```

Field rules:
- `verdict` ∈ {`"PASS"`, `"NEEDS_REVISION"`, `"REJECT"`}. **REJECT** = the plan would mislead the project; do not implement. **NEEDS_REVISION** = drift the user should fix before dispatching. **PASS** = clean across all four groups.
- `findings`: array, empty on PASS (or near-empty with only minor notes). Each finding cites a principle from the closed list. Out-of-list issues are still reported, classified under the nearest principle, and tagged `(off-list)` inside `suggested_fix`.
- `location`: must be specific enough that the skill can drop an inline `<!-- REVIEWER -->` comment near it. `<file>:<line>` preferred; section anchors acceptable.
- `summary`: one or two sentences. No bullet lists. No hedging language ("looks good overall" violates principle 1.4 in the checklist).

If the model cannot produce valid JSON, the skill re-prompts once with the literal instruction `Return ONLY the JSON object — no Markdown, no commentary, no code fences.` If the second attempt also fails, the skill exits non-zero with a loud error. Silent parse failure is itself a violation of the principles being checked for.

---

## The full prompt body (template)

```
You are an independent reviewer of a research project plan. A DIFFERENT model drafted
this plan; your job is to grade it against a fixed checklist of research-mode
principles. You are not asked to be charitable. You are asked to be specific.

Output a single JSON object matching the schema below. No prose. No Markdown fences.

# Output schema
{
  "verdict": "PASS" | "NEEDS_REVISION" | "REJECT",
  "findings": [
    {
      "principle": "<exact principle name from the checklist, e.g. '1.1 No silent fallbacks'>",
      "violation": "<quote or close paraphrase of the offending text>",
      "location": "<docs/roadmap.md:line  OR  docs/TODO.md§section>",
      "suggested_fix": "<one concrete sentence>"
    }
  ],
  "summary": "<1-2 sentences; no padding>"
}

Verdict rules:
- REJECT: any violation in principles 1.1, 1.4, 1.6, 2.1, 2.4, 2.6, 3.1, or 4.1 that
  would let the project produce a misleading result if implemented as drafted.
- NEEDS_REVISION: violations exist but none are project-breaking; the user should
  fix them before dispatching.
- PASS: clean across all four principle groups. Findings array may be empty or
  contain only notes (severity comments without violations).

# Principles checklist (closed list — classify off-list findings under nearest)

<<<PRINCIPLES>>>

# Plan to review

## docs/design_doc.md (mission + falsifier + project type excerpt)

<<<DESIGN_DOC_EXCERPT>>>

## docs/roadmap.md (the plan — verticals ordered by complexity)

<<<ROADMAP>>>

## docs/TODO.md (current vertical's TDD tasks)

<<<TODO>>>

# Reviewer instructions
1. Read all 16+ principles before scoring anything.
2. Walk the plan and TODO once. For each principle, flag every plausible violation
   with the exact location.
3. Be specific. "This is vague" is not a finding; "task at <location> says X which
   means Y can fail silently because Z" is a finding.
4. Apply the verdict rule. Do not soften REJECT into NEEDS_REVISION because the
   plan looks polished — context-rot signature (principle 4.1) means a polished
   plan is the most dangerous shape.
5. Write the summary. Two sentences max. State whether the plan exercises the
   falsifier in vertical-0 and whether any Group-1 violations remain.
6. Output the JSON object. Nothing else.
```

---

## How the skill assembles this

Pseudocode (the actual driver lives inline in the skill's workflow step 2):

```python
principles = read_file(".claude/skills/review-plan/references/research-mode-principles.md")
roadmap    = read_file("docs/roadmap.md")
todo       = read_file("docs/TODO.md")
design     = extract_excerpt("docs/design_doc.md", sections=["mission", "falsifier", "project_type"])

prompt = TEMPLATE \
    .replace("<<<PRINCIPLES>>>",          principles) \
    .replace("<<<DESIGN_DOC_EXCERPT>>>",  design) \
    .replace("<<<ROADMAP>>>",             roadmap) \
    .replace("<<<TODO>>>",                todo)

tmpfile = write_temp(prompt)
result  = run(["uv","run","python","scripts/model_client.py",
               "chat","--task","review","--prompt-file",tmpfile])
verdict = json.loads(result["text"])  # re-prompt once on ParseError
```

The `review` task is `anti_cheat: true` in `config/models.json`, so `model_client.py` already enforces "reviewer family ≠ implementer family". The skill does not need to repeat that check — but it should log which provider/model resolved, so the recorded verdict in `docs/notes.md` carries the model identity.

---

## What goes in docs/notes.md after the call

```markdown
## Plan review (2026-05-13)
- Reviewer: openai / gpt-5.4-pro  (via second_opinion alias; implementer family was anthropic)
- Verdict: NEEDS_REVISION
- Summary: <verbatim from JSON.summary>
- Findings:
  - **1.1 No silent fallbacks** — docs/roadmap.md:54 — "wrap the API call in try/except: pass so the pipeline survives"; fix: surface the error and let the slice fail.
  - **2.4 MVE clearly defined** — docs/roadmap.md§Vertical-2 — MVE has no falsifier; fix: state the metric threshold below which the direction is killed.
  - ...
- Inline annotations inserted: 4 `<!-- REVIEWER -->` comments in docs/roadmap.md.
- Next: user iterates on the plan, then re-runs /review-plan, or records an ADR overriding a finding.
```

The `<!-- REVIEWER (YYYY-MM-DD): principle — fix -->` comments are the second half of the durability: they sit on the offending lines so the next agent reading `docs/roadmap.md` sees the dissent inline, not just in notes.
