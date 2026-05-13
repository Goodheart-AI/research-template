# The 10-question sequence

Ask **one at a time**. Wait for the answer. If it's vague, ask a sharpening follow-up before moving to the next. Do not draft the design doc until all 10 are answered.

Source map: Q1–Q8 are the original research grilling sequence. Q9 (management surface) feeds `/to-roadmap`'s output target. Q10–Q11 are pulled from the Seed Intent Spec section taxonomy (`seed-intent-spec/constitution`, `seed-intent-spec/tools`) — research-mode adaptations of the Seed sections that hold up best outside Goodheart's product surfaces. Skip Q10 / Q11 (offer them as optional sharpening) for `pipeline` projects where they're rarely load-bearing; for `within-dist` and `novel`, ask them.

### 1. The research question, in one sentence
"What is the question, stated so it could be wrong?" Push until it's a single sentence with a subject, a claim, and a measurable thing. "Does X help Y on Z" beats "explore X".

### 2. Positive result vs negative result
"Concretely: what does a *positive* result look like — what number, what plot, what behavior? And what does a *negative* result look like?" Both must be observable in advance. If "negative" is hard to articulate, the question isn't falsifiable yet — go back to (1).

### 3. The minimal viable experiment
"What's the smallest experiment that would distinguish your positive case from your negative case?" Smallest = fewest moving parts, cheapest to run, easiest to throw away. If the answer involves building infrastructure first, that's a bad MVE — keep shrinking it.

### 4. Prior art — what to read first
"Name 2–3 papers or repos to read before writing any code. Which one is closest to what you want to do?" Empty answer is a red flag: someone has probably done ~80% of this. The closest repo becomes the warm-start candidate (see `/derisk`).

### 5. The hypothesis + "what would change your mind?"
"State the hypothesis as a sentence. Then: what result would make you abandon it?" The falsifier is non-negotiable. If the user can't name one, the hypothesis is unfalsifiable — sharpen it until a clean result could kill it.

### 6. The failure mode you fear most
"Which of these would most likely make a real-looking result wrong: contaminated training data / a weak metric / the wrong baseline / leakage / a measurement mismatch? Why that one?" Name the specific danger so verification can target it. (Surprising results are usually one of these — see the 80% Bug Rule.)

### 7. The codebase shape
"Are we warm-starting from an existing repo — Control Arena, a mech-interp library, the paper's own code — or starting fresh? Which repo?" Strongly prefer warm-start: an empty repo is a huge generation space and the model is worse there. If fresh, ask why no existing code fits.

### 8. The project type
"Which is this: **pipeline-automation** (wiring/scaling a known pipeline — cheap, valuable, mostly engineering), **within-distribution variation** (a tweak on existing infra the model has seen — easy, a bit of code), or **novel R&D** (genuinely new — the model is stupid out of distribution; value is that it asks the right questions, does the lit review, and gives a baseline)? See `docs/project-types.md`." This sets how much grilling happens before any code: lots for novel R&D, little for within-distribution.

### 9. The management surface
"How will you track tasks for this project? (a) `docs/TODO.md` markdown + git commits — the default, simplest, savegame-friendly, (b) **Linear issues** — best for team work, (c) **GitHub Issues** — public/open-source visibility, (d) other / skip." This is feedforward for `/to-roadmap` in `/init-project` step 7: the vertical-slice plan is written into the surface you pick, not into whatever the model guesses. Capture the answer as a comment in `docs/design_doc.md` (e.g. `<!-- mgmt-surface: TODO.md -->`) so the format choice survives compaction.

### 10. Project constitution — the non-negotiables *(Seed-inspired, optional for pipeline projects)*
"What are the immutable principles for this project? Examples: 'no hardcoded model IDs — always resolve via `config/models.json`', 'no synthetic data masquerading as real', 'every claim in the paper has a `cross-verify` artifact', 'reviewer ≠ implementer for safety-critical code'. These are constraints you'd be willing to fail the project to honor." (Source: `seed-intent-spec/constitution` — "Immutable principles governing all specification changes.") Capture as a `## Constitution` section in `docs/design_doc.md`. If the user has none beyond what's already in `AGENTS.md`, write "none beyond AGENTS.md §8" and move on.

### 11. Tools and infrastructure *(Seed-inspired, optional for pipeline projects)*
"What compute, model access, and infra does this project need? Specifically: which model families/providers (OpenAI / Anthropic / Google / local), what GPUs/budget, any non-obvious dependencies (data licenses, eval suites like `inspect_ai`, hardware quirks), and any secrets the agent will need stubbed?" (Source: `seed-intent-spec/tools` — surface the practical surface area before code so the de-risk experiment can be sized honestly.) Capture as a `## Tools & Infra` section in `docs/design_doc.md`. This question often surfaces 80%-bug-rule hazards (e.g. "you're depending on a private dataset that won't replicate" or "the lab cluster only has H100s, not A100s — your baseline numbers won't transfer").

---

## After the 10 (or 9, if Q10/Q11 were skipped) — what to produce

`docs/design_doc.md`:
- Research question (Q1)
- Positive result / negative result (Q2)
- Minimal viable experiment (Q3)
- Prior art to read, closest repo (Q4)
- Hypothesis + falsifier (Q5)
- Feared failure mode + why (Q6)
- Codebase shape: warm-start repo or fresh + why (Q7)
- Project type + what that implies for the workflow (Q8)
- Management surface comment (Q9) — `<!-- mgmt-surface: TODO.md|linear|github|other -->` at the top
- Constitution (Q10) — `## Constitution` section, optional
- Tools & Infra (Q11) — `## Tools & Infra` section, optional

`docs/roadmap.md`:
- Phases ordered by *uncertainty reduction*, not hours. De-risk first.
- Each phase: the question it answers, the experiment, the decision that follows each outcome.
- Mark one-way doors (hard-to-reverse choices) explicitly.

Show both. Iterate. Then commit as the first two commits.
