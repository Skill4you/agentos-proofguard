# Security and trust model

ProofGuard is a developer-side verification helper, not a sandbox, policy enforcement mechanism, secure audit log, or proof of semantic correctness.

- Configured commands execute with your normal OS privileges. Review every command and only run trusted repositories. There is no shell expansion by default, but an explicitly configured shell can execute arbitrary code.
- No network calls, telemetry, AI provider key, or hosted account are required by the core. Your check commands may use the network independently.
- State lives in `.proofguard/evidence.sqlite3`. Output digests, exit codes, hashes and explicitly entered notes are stored; raw check output is not retained by ProofGuard.
- Store no secrets or personal data in notes. They are untrusted context, not instructions. Exclude state from version control.
- The snapshot covers Git-tracked and non-ignored untracked paths, not ignored files, dependencies, environment variables, remote services, or external state. Symlink targets are recorded as link text, not their target contents. Unsupported entries, such as submodules, fail closed. Concurrent mutation may evade detection; do not make competing edits while checks run.
- A zero exit code only proves the configured command reported success. A malicious command may lie or tamper with the local database. Use independently reviewed tests, CI and branch protection for higher assurance.
- Do not use the tool as a substitute for human review, backups, authorization, security testing, or legal compliance.

Report suspected issues privately through GitHub's security reporting if available; otherwise create a public issue with sensitive details removed.
