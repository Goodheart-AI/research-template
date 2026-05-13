---
name: review
description: Adversarial second pass on recent work. Finds bugs, missing verification, wrong assumptions, and overcomplication.
user-invocable: true
argument-hint: "[file, feature, or recent changes]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: medium
---

# Purpose
Use this skill after implementation to catch what the builder missed. Agents rate their own work highly. A separate review pass with explicit skepticism finds real issues.

# When to use
- After implementing a feature or experiment
- Before committing or pushing
- When something "works" but feels fragile
- As a cross-check before sharing results

# Workflow
1. Read the changed files and understand what was built.
2. Check for:
   - Incorrect assumptions about data, APIs, or dependencies
   - Missing verification (claims without evidence)
   - Overcomplication (simpler approach exists)
   - Likely bugs or edge cases
   - Stale docs that no longer match the code
   - Hidden regressions in unchanged code
3. Classify findings as HIGH (blocks correctness) or MEDIUM (worth fixing).
4. Note what looks good and what still needs verification.

# Rules
- Be skeptical. "Looks fine" is not a finding.
- If a result is surprising, check for the 80% Bug Rule causes: implementation bug, data issue, leakage, measurement mismatch, confounder, bad interpretation.
- Suggest specific fixes, not vague concerns.
- If you cannot verify a claim, say so explicitly.

# Read first
- `CLAUDE.md` (section 9: common traps)
- The files being reviewed

# Output template
## Review
### High priority
- [issue]: [specific fix]

### Medium priority
- [issue]: [specific fix]

### Looks good
- [what is solid]

### Still needs verification
- [what cannot be confirmed from code alone]
