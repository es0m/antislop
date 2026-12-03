# Agent instructions

## Purpose and current state

Antislop adapts the video lessons into reusable C++/C#/Python rules and review agents.
Read [readme.md](readme.md) and [rules/antislop.md](rules/antislop.md).
This repository includes a narrow Python AST checker; C++/C# checks are guidance.
No CI gates are installed. For Python changes run
`python -m unittest discover -s tests -v`, `ruff check .`, `ruff format --check .`, and
`python .\antislop_python.py --root . --policy python-policy.json`.
Never describe a documented policy, proposed command, or agent opinion as enforcement.

## Implementation workflow

1. Inspect the requested diff/scope, surrounding code, applicable instructions,
   build configuration, and existing tests. Preserve unrelated user edits.
2. State the expected user-visible behavior and relevant invariant. For a consumer
   repository, discover its actual build/format/lint/test/runtime commands and
   architecture policy; do not assume the README examples apply unchanged.
3. Prefer an existing safe API, compiler constraint, or focused executable rule
   over new prose. Keep changes surgical. Do not copy deprecated workarounds just
   because they occur nearby, and do not perform unrelated cleanup.
4. Add focused regression tests for changed behavior. A custom checker needs both
   passing and failing fixtures, including false-positive/exception cases.
5. Run configured mechanical gates and the smallest tests covering the change.
   Exercise changed runtime behavior in the relevant environment and capture
   evidence. Report unavailable tools or environments as BLOCKED, not success.
6. Review policy/suppression changes and remaining behavioral risks. Report exact
   commands, results, evidence locations, and limitations; do not claim completion
   on the basis of an agent's confidence.

## Rules for this repository

- Keep stable AS001-AS009 references consistent across rules and agent profiles.
- Link video-derived claims to timestamped sources in `docs/lessons.md`; label
  language-specific policies as adaptations, not quotes from the speaker.
- Prefer short, actionable instructions. Do not add a universal comment ban,
  arbitrary style restrictions, or mandatory formal verification.
- For tooling, implement the checker contract in `readme.md`. Resolve
  target paths against the explicit root, respect exclusions, and fail visibly
  on invalid policies or missing required tools. Never report regex matching as
  semantic C++/C# dependency or symbol analysis.
- Do not add a dependency, framework, or build system merely for instruction files.
  Validate Markdown links and rule references after documentation changes.
- Keep review agents free of edit/merge authority. Shell access for inspecting
  diffs or running trusted checks is not permission to mutate source or execute
  untrusted patch-provided scripts.

## Delegation

Use `.github/agents/antislop-review.agent.md` for review. Review directly when the
evidence fits in one context. Delegate only a substantial, separable question to
the architecture or verification profile; never fan out by default.

Supply a bounded task: repository root, exact diff base/head or local change scope,
intent, relevant AS rule IDs, allowed commands, evidence paths, and exclusions.
Subagents must not edit, merge, or spawn other agents. Ask them for concrete
findings and verification gaps, not general best-practice advice.

The parent consolidates duplicate findings and owns the final verdict. Distinguish
code defects from missing evidence and pre-existing issues. Do not re-review the
same scope with another agent merely to seek agreement.
