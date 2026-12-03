# Lessons and provenance

Source: Lauren Tan, *All Code Is Slop (Except Mine)*,
[video](https://www.youtube.com/watch?v=O_zcc6Xl12g).
Cross-checked against the publisher's
[talk page](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine)
and its linked transcript. Summaries below are paraphrases, not a transcript.
Automatic captions contain recognition errors; prefer the talk page for names.

## What the talk teaches

- [2:03](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=123s):
  spend effort first on code/API design and deterministic checks, then runtime
  and formal verification. Keep prose for the remaining judgment calls.
- [3:01](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=181s):
  the codebase is agent input. Workarounds and deprecated examples spread when
  agents mistake them for preferred patterns.
- [5:00](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=300s):
  put nuanced operations behind safer framework APIs. Dune confines React
  effects to selected framework code instead of re-reviewing every product use.
- [6:10](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=370s):
  directory names provide architectural context, but dependency analysis and lint
  rules enforce the boundary. Dune separates Electron main and renderer code.
- [6:56](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=416s):
  comments can legitimize timing workarounds and fossilize local decisions.
  Correct the root cause and put actionable guidance in diagnostics.
- [9:40](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=580s):
  give agents a running application, reusable drivers, and a feature map connecting
  user language to executable paths. Inspect screenshots, recordings, or other
  behavioral evidence rather than trusting a summary of the patch.
- [10:50](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=650s):
  model checking, algorithm proofs, and property-based UI testing complement
  ordinary tests. TLA+, Lean, and Bombadil are examples, not mandatory tools.
- [11:51](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=711s):
  verification deserves substantial effort. State transitions and observable
  behavior help expose misunderstandings of intent as well as code defects.
- [13:32](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=812s):
  reported high PR volume and roughly 0.5% reversions accompanied investment in
  engineering constraints. Reversion rate is not the same as defect rate.
- [15:11](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=911s):
  stabilize the edit/check/verify loop before scaling agent orchestration.
  Automating a faulty loop amplifies the cost of repairs.

## Deliberate C++/C#/Python adaptations

The [rules](../rules/antislop.md) are this repository's adaptation, not verbatim
speaker prescriptions. The talk demonstrates an Electron/React system; it does
not prescribe CMake, Roslyn, Ruff, a Python AST checker, a C++ ownership model,
or a C# project structure.

Use target/project boundaries in place of Electron directories, safe ownership
and scheduling APIs in place of product-level escape hatches, and the project's
native analyzers and test runners in place of JavaScript tooling.

Do not transplant React-specific bans or ban all timers and comments. Keep legal
notices, public API contracts, and concise explanations of non-obvious invariants.
Reject comments that substitute for a fix or an executable constraint.

There is no fixed token-spending quota, mandatory formal proof for every change,
or automatic merge authorization in this pack. Verification is risk-driven and
must cover the actual execution environment relevant to the changed behavior.
