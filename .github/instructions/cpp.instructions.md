---
applyTo: "**/*.cpp,**/*.cc,**/*.cxx,**/*.h,**/*.hpp,**/*.hxx,**/*.ixx,**/*.cppm,**/CMakeLists.txt,**/*.cmake,**/*.vcxproj,**/*.vcxproj.filters"
---

# C++ adaptation

Apply the root `AGENTS.md` and `rules/antislop.md`; these are adaptations, not
C++ prescriptions from the video.

- Use the project's configured language standard, ownership patterns, error
  model, and formatter. Prefer existing RAII and typed interfaces over adding
  raw ownership or manual cleanup paths (AS001, AS003).
- Respect target boundaries and header visibility. A public header must not
  accidentally expose an implementation dependency. Check include/module and
  link dependencies, not only file location; avoid broadening include paths or
  link visibility to hide an architectural problem (AS002).
- Do not use sleeps, detached work, or retries to conceal lifetime/order defects.
  Verify ownership, callback lifetime, synchronization, shutdown, and cancellation
  relevant to changed code (AS004, AS008).
- Run configured clang-format, clang-tidy or project equivalents with the real
  compiler options/compilation database. Do not claim a partial translation-unit
  analysis covers every supported configuration (AS003).
- Build the affected targets and execute focused native tests. Use supported
  sanitizers or concurrency/property tests when relevant; record platform and
  configuration limitations instead of assuming one build covers every target
  (AS007, AS008).
- If recurring unsafe operations are restricted, configure symbol-aware checks
  with framework exceptions and approved APIs. Do not ban all pointers, threads,
  timers, or comments through text searches (AS005, AS006).
