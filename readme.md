# antislop

Turn the lessons from Lauren Tan's [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g)
into repeatable engineering constraints for C++ and C# codebases.

Prefer safe APIs, compiler checks, linters, architecture constraints, and executable
verification over ever-growing agent prompts. Review what the checks cannot decide.

## What is here

- [Lessons and sources](docs/lessons.md): timestamped takeaways and adaptation limits.
- [Rules](rules/antislop.md): stable rule IDs, enforcement mechanisms, and evidence.
- [Agent instructions](AGENTS.md): the implementation and verification workflow.
- [C++ instructions](.github/instructions/cpp.instructions.md) and
  [C# instructions](.github/instructions/csharp.instructions.md): language-specific guidance.
- [Review agent](.github/agents/antislop-review.agent.md), with optional
  [architecture](.github/agents/antislop-architecture.agent.md) and
  [verification](.github/agents/antislop-verification.agent.md) subagents.

**Status:** this is an instruction and rule pack, not an implemented linter.
Executable format, directory, dependency, and banned-API checking tools are the
next implementation layer. No CI gates or merge protection are installed here.

## Adopt in a C++ or C# repository

1. Copy `rules`, the relevant `.github` files, and these instructions into the
   target repository. Merge `AGENTS.md` with existing guidance rather than replacing it.
   `docs/lessons.md` is optional source context, not required on every agent run.
2. Record the repository's actual build, format, lint, test, and runtime commands
   in its agent instructions. Identify source roots, generated/vendor exclusions,
   allowed dependency edges, restricted APIs, and approved alternatives.
3. Use checked-in `.clang-format`/`.clang-tidy` for C++, or `.editorconfig` and
   Roslyn analyzers for C#. Preserve existing style; this pack prescribes no
   universal naming convention, line length, or source-directory layout.
4. Enforce the adopted rules in CI. Add a passing and a failing fixture for each
   custom hard constraint. A Markdown rule or successful build alone is not
   evidence that a directory or dependency policy is enforced.
5. Review a new diff using the review agent. Supply the base/head or local-diff
   scope, intended behavior, configured gates, and available runtime evidence.
   The same agent profiles can be used as bounded subagents by a parent agent.

## Candidate verification commands

These are examples to adapt, not commands verified against a project in this repo.
Run them from the target repository using its actual paths, presets, and tool versions.

```powershell
# C++: existing CMake/CTest project with a compilation database.
clang-format --dry-run --Werror .\src\changed.cpp
clang-tidy -p .\build .\src\changed.cpp
cmake --build .\build --config Debug
ctest --test-dir .\build -C Debug --output-on-failure

# C#: existing SDK-style solution with configured analyzers.
dotnet format .\Product.sln --verify-no-changes
dotnet build .\Product.sln -warnaserror
dotnet test .\Product.sln --no-build
```

Use the project's established equivalent for MSBuild, other build systems, test
runners, or formatters. These commands do not implement architecture checks.
Configure target/project dependency tests or semantic analyzers separately.

## Future checker contract

Checkers must take an explicit repository root and policy, respect generated/vendor
exclusions, produce deterministic diagnostics containing rule ID, location, cause,
and approved fix, and exit nonzero on violations or tool/configuration failures.
Do not silently skip an unavailable check or call a text search semantic analysis.
Directory checks must validate configured roots and placement; dependency checks
must resolve actual project/target and source dependencies, including forbidden
transitive reachability where the policy requires it.

Track escaping defects, user-visible latency, and rollback rates alongside throughput.
The talk's reported delivery numbers are context, not a quality target or permission
for autonomous merging.

