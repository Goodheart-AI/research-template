# Experiments Index

<!-- One paragraph per run, grouped by research phase. Newest first within a phase.
     This is the map; per-run detail lives in experiments/YYMMDD_name/ (copy experiments/_template.md).
     Name run folders YYMMDD_short-name, e.g. 260512_reproduce-baseline. -->

## De-risk
<!-- Cheap experiments that resolve the core uncertainty. North star: information gain. -->

- **260512_reproduce-baseline** — Ran the reference implementation (`references/baseline`) on our
  dataset to check we can match its reported accuracy before changing anything. Result: got 0.71 vs
  their reported 0.74; the 3-point gap traced to a tokenizer mismatch (see `notes.md`). Decision:
  fix tokenizer, re-run, then proceed to the first roadmap objective. Detail: `experiments/260512_reproduce-baseline/`.

## Specify
<!-- Runs that pin down the spec and verification plan. -->

## Implement
<!-- Runs against the real implementation, with verification. -->
