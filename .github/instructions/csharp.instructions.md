---
applyTo: "**/*.cs,**/*.csproj,**/*.props,**/*.targets"
---

# C# adaptation

Apply the root `AGENTS.md` and `rules/antislop.md`; these are adaptations, not
C# prescriptions from the video.

- Use the repository's SDK, nullable context, `.editorconfig`, and Roslyn analyzer
  configuration. Preserve existing public contracts; do not suppress diagnostics
  or add null-forgiving operators merely to make a check green (AS001, AS003, AS006).
- Respect project/assembly boundaries and declared dependency direction. Check
  project references, symbol dependencies, and required transitive restrictions;
  namespaces and folders alone do not enforce architecture (AS002).
- Use established async, cancellation, and disposal APIs. Do not introduce
  sync-over-async, fire-and-forget work, arbitrary delays, or swallowed exceptions
  to mask ordering or lifecycle bugs. Framework event handlers and legitimate
  scheduling policies need contextual review, not blanket syntax bans (AS004).
- Run configured format/analyzer checks, build affected projects, and execute
  focused tests. Check relevant target frameworks/configurations. Do not assume
  `dotnet format` implements the project's dependency policy (AS003, AS007).
- Exercise changed request/UI/background-service behavior, including relevant
  cancellation, disposal, and error paths. Use actual outputs or interaction
  evidence, not just passing mocks (AS007, AS008).
- Encode recurring mistakes in configured Roslyn or architecture checks with
  good diagnostics and positive/negative fixtures. Record approved exceptions
  narrowly; do not disable analyzers repository-wide (AS005, AS006).
