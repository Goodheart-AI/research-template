# {{PROJECT_NAME}}
<!-- HINT: {{PROJECT_NAME}} filled by scripts/bootstrap.sh from --name flag. -->

<!-- The slow-changing anchor for the project. Mutates rarely.
     Write the core idea yourself, debate it with your agent, then have the agent
     break it into docs/roadmap.md. Review this file very carefully — every decision
     here propagates into the codebase, because this is where agents draw their
     assumptions from. When the paper exists, docs/paper/paper.md supersedes this. -->

Research question: {{RESEARCH_QUESTION}}
<!-- HINT: {{RESEARCH_QUESTION}} filled by /interview during /init-project. -->

Project type: {{PROJECT_TYPE}}
<!-- HINT: {{PROJECT_TYPE}} filled by /interview during /init-project. One of: pipeline | within-distribution | novel. -->

## Research Question
<!-- One or two sentences. The question we are asking or the problem we are solving.
     Be concrete enough that "did we answer it?" has a yes/no answer. -->

## Methods
<!-- How we will address the question. Datasets, models, evaluation, baselines.
     What would actually change our minds? -->

## Broader Context
<!-- Why this matters. Prior work it builds on or contradicts. What is novel here. -->

## Project Type
<!-- Pick ONE. See docs/project-types.md for what each implies for the model relationship.
     - pipeline automation: cheap, valuable, scripting you wouldn't have bothered with before
     - within-distribution variation: easy, a bit of code on existing infra (new dataset, fine-tuning API)
     - novel R&D: lots of upfront grilling/lit-review/iteration before any code; the model is
       "stupid out of distribution" — its value is asking the right questions and giving a baseline -->
This project is: <!-- pipeline | within-distribution | novel -->

## High-Level Architecture
<!-- Describe at a high level of abstraction. Include class/function signatures only if you
     have a desired API or data flow you want respected. Prefer to copy the shape of an existing
     reference codebase and let the agent fill in details — name that reference here:

     Reference repo to copy the shape from: <url or local path>
     Why this shape: <one line> -->

- Data flow: <!-- raw -> preprocess -> model -> eval -> figures -->
- Key modules: <!-- src/data.py, src/model.py, src/eval.py, ... -->
- What NOT to build yet: <!-- the de-risking notebook comes first; infra after -->

## Roadmap
The linear set of medium-term objectives lives in `docs/roadmap.md` (derived from this file).
Update that file when objectives change; keep this file as the stable intention.
