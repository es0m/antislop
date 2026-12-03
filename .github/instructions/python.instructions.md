---
applyTo: "**/*.py,**/*.pyi,**/pyproject.toml,**/python-policy.json"
---

# Python adaptation

Apply root `AGENTS.md` and `rules/antislop.md`. These are adaptations of the
[lessons](../../docs/lessons.md), not Python prescriptions from the speaker.

- Prefer existing context managers, explicit ownership, and validated parsing
  APIs over dynamic execution or manual resource cleanup (AS001).
- Respect package boundaries and approved import direction. Use import-graph
  tooling if adopted; this repository's AST checker does not resolve dependencies,
  aliases, dynamic imports, or runtime symbols (AS002).
- Use the project's configured Ruff rules/formatter or established equivalents.
  Run its type checker when configured; do not suppress diagnostics to get green
  results. No universal annotation or naming policy is imposed (AS003, AS006).
- Do not hide failures with empty handlers or use sleeps/retries to disguise
  races. Preserve cancellation and exercise cleanup and failure paths. Legitimate
  polling, retry, and expected-error policies remain valid (AS004, AS008).
- Configure `antislop_python.py` only for explicitly adopted call spellings and
  empty-handler policy. Require approved alternatives and narrow owner-approved
  path exceptions. Add passing, failing, and exception fixtures (AS001, AS005).
- Run focused tests and exercise changed CLI/service/library behavior in the
  actual supported interpreter/environment. Mocks, parsing, and successful lint
  do not prove integrated runtime behavior (AS007, AS009).
