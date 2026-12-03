# Antislop rules

These are adoptable policies; prose alone is not executable enforcement.
The [Python checker](../antislop_python.py) implements only the opt-in syntactic
AS001 and empty-handler AS004 checks documented in the [README](../readme.md).
Each adopting repository must bind other hard rules to real tools and configuration.
Deterministic violations
block only when that policy is adopted; review findings require a concrete impact.

## AS001 - Make the safe path the easy path

Prefer an existing safe API over exposing raw lifetime, threading, scheduling,
or state-management operations in product code. When a recurring mistake cannot
be expressed through a safer API, prevent it with a narrow semantic check.

**Enforcement:** compiler/type constraints, C++ clang-tidy checks, C# Roslyn
analyzers, Python AST call-spelling policies, or executable API-contract tests.
The Python checker does not resolve symbols or aliases. Define restricted symbols,
allowed framework locations, and approved alternatives explicitly; do not infer a ban
from one anecdote. **Evidence:** the incorrect use fails and the approved use passes.

## AS002 - Enforce architecture, not just folders

Place new code in the declared source/module roots. Honor configured dependency
direction and execution boundaries, including dependencies added through shared
helpers. Moving or renaming files must not conceal a forbidden edge.

**Enforcement:** directory-placement checks plus CMake/MSBuild target/project
constraints, Python import-graph tools, and dependency/architecture tests.
Include source-level dependencies
and forbidden transitive paths where relevant; folder names alone prove nothing.
**Evidence:** a deliberately forbidden dependency is rejected by the real check.

## AS003 - Make mechanical style deterministic

Use the adopting repository's checked-in formatter and analyzer configuration.
Do not invent personal style rules or make reviewers police whitespace.

**Enforcement:** clang-format/clang-tidy for C++; dotnet format and configured
Roslyn analyzers for C#, Ruff for Python, or established project equivalents.
Distinguish format, analysis, and build results. **Evidence:** exact tool commands and exit status.

## AS004 - Repair causes instead of timing symptoms

Do not add sleeps, retries, timer deferrals, or swallowed failures merely to make
a race or flaky test disappear. Identify the synchronization, lifecycle, or state
transition that must hold. Legitimate timeout, retry, and scheduling policies
remain valid when explicit, bounded where appropriate, and tested.

**Enforcement:** review the causal explanation; use targeted API restrictions only
where adopted. Python's opt-in empty-handler check rejects only handlers made
entirely of `pass` or constant expressions; approved expected-error cases can
have narrow path exceptions. It does not diagnose races or retry correctness.
Test orderings, cancellation, failure, and disposal relevant to the
change. **Evidence:** a reproduction or regression test and observed corrected behavior.

## AS005 - Turn repeated corrections into checks

For a recurring defect, prefer removing the bad choice, otherwise add a focused
check with an actionable diagnostic. Include rule ID, location, root cause, and
approved alternative. Do not accumulate prompt paragraphs as the only defense.

**Enforcement:** test each custom check with positive and negative fixtures.
Scope fixes to affected code; propose a separate migration for unrelated legacy
examples. **Evidence:** the bad fixture fails for the intended reason and the good
fixture passes, including documented exceptions.

## AS006 - Do not explain away violations

Avoid redundant narration and workaround-justifying comments. Preserve legal
notices, API contracts, and explanations of genuinely non-obvious invariants.
Do not delete useful documentation merely to satisfy a comment-count goal.

**Enforcement:** judgment-based review; no blanket regex comment ban.
Do not disable a check, weaken assertions, or broaden an exclusion to obtain green
results. A necessary exception needs explicit owner approval, narrow scope,
reason, and a regression test where applicable. **Evidence:** inspect the diff
for suppressions and policy changes as well as production code.

## AS007 - Verify the user's actual behavior

State the expected outcome before editing. Map the feature to an entry point,
reproduction steps, expected states, and a repeatable driver or test command.
Keep this feature map small and maintained alongside behavior changes.

**Enforcement:** build and focused regression tests plus runtime verification when
behavior changes. UI work needs an exercised interaction and appropriate visual
evidence; service/CLI/library work needs outputs, traces, or observable assertions.
Cover relevant failure and lifecycle paths. **Evidence:** commands, environment,
expected/observed results, and artifact paths. A screenshot does not prove a
concurrency property; a unit test does not prove an integrated UI works.

## AS008 - Check invariants at the right level

For stateful, concurrent, or algorithmically delicate changes, name the invariant
and use focused property tests, fuzzing, sanitizers, model checking, or proofs
when the risk warrants them. Prefer existing infrastructure.

**Enforcement:** tests of the relevant properties, not just example happy paths.
Formal methods are optional and scoped; record assumptions and model-to-code
limitations. **Evidence:** property/model and results, with remaining gaps.
Do not equate proof of a model with verification of the deployed application.

## AS009 - Earn autonomy through evidence

Fix the inner edit/check/runtime loop before increasing agent fan-out. A second
agent's agreement is not a deterministic check. Do not merge, publish, or change
protection settings without separate authorization.

**Enforcement:** required CI checks and existing human approval policies.
Report gates as PASS, FAIL, BLOCKED, or NOT APPLICABLE with justification;
unrun checks are never PASS. **Evidence:** a compact verification ledger and
unresolved risks. Assess escaped defects and user-visible regressions alongside
throughput; do not optimize for PR count or low reverts alone.
