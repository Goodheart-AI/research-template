# TODO

<!-- Current work items, derived from docs/roadmap.md.
     Rules:
     - Each item must fit in <=20% of an agent's context window. If it doesn't, split it.
     - Each item = exactly one commit. Detailed commit message.
     - Include code landmarks so the implementing agent doesn't burn context grepping:
       file path, function/class name, approximate line number.
     - Use a unique agent to plan and another to implement (less planning context leaks in).
     - At the end of each item, the agent writes docs/handoff.md for the next agent.
     This file updates fast. Keep it current; archive done items to docs/roadmap.md "Done". -->

## Now
- [ ] <!-- Item: <one line>
         Landmarks: src/<file>.py :: <function> (~line NN), tests/test_<x>.py
         Done when: <verification command + expected output>
         Commit: "<type>: <subject>" -->

## Next
- [ ] <!-- Item ... -->

## Failed approaches — don't retry
<!-- Record WHY each failed so no agent retries a dead end.
     - <Approach>: failed because <reason>. Evidence: <log path / commit>.
     - <Approach>: failed because <reason>. -->
