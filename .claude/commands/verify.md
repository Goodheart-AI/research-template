Run the appropriate verification workflow for the current changes.

At minimum:
1. Identify the relevant checks.
2. Run them if possible.
3. Summarize what passed, what failed, and what remains unverified.
4. Be explicit if no meaningful verification was available.

Prefer:
- `./scripts/verify.sh`
- or the smallest subset of checks that matches the changed files
