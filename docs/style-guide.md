# Style Guide

Customize this file for your actual lab once the first workshop is complete.

## General principles
- prefer simple over clever
- prefer explicit over implicit
- prefer readable diffs over ambitious rewrites
- prefer small modules over giant files
- comment to explain why, not what

## Python
- use type hints when they improve readability
- keep functions focused
- avoid notebook-only logic for important workflows if it should be reproducible in scripts
- prefer pure functions for transformation logic where feasible

## Experiments
- write down the hypothesis near the experiment entry point or notes
- keep experiment-specific artifacts in `experiments/`
- name experiments descriptively, not cryptically
- record the exact verification or evaluation run used for conclusions

## Docs
- keep top-level docs short
- put detail in focused subordinate docs
- write docs so future humans and agents can reuse them without the original author present

## Review rules
Ask:
- is the change understandable?
- is the verification proportional to the claim?
- would a future agent know how to continue from here?
- did we accidentally overbuild?

## Strong recommendation
Once the team has 2–3 weeks of real usage, revisit this file and encode actual local preferences instead of generic ones.
