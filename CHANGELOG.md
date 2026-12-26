# Changelog

## 0.1.1 — portability fix

- Normalize repository roots before checking path containment (Windows temporary-directory aliases).
- Close every SQLite connection explicitly to prevent locked temporary databases on Windows.
- Add a connection-closure regression test and keep raw unit-test diagnostics visible in CI.

## 0.1.0 — initial preview

- Local CLI and SHA-256 snapshots for tracked and untracked non-ignored Git content.
- Named executable checks, digest-based evidence, repeat-failure detection, explicit retry.
- SQLite decision memory and bounded context export.
- A quality gate that rejects missing, stale or failed evidence.
- Portable skill instructions, deterministic demo, unit tests and CI configuration.
