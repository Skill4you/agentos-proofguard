<div align="center">

<img src="docs/hero.svg" width="100%" alt="AgentOS ProofGuard: Never say done without proof." />

# AgentOS ProofGuard

**The local-first reliability layer for AI coding agents.**

[![Release](https://img.shields.io/badge/preview-v0.1.1-00BFA5)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](pyproject.toml)
[![License](https://img.shields.io/badge/License-MIT-brightgreen)](LICENSE)
[![Support](https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%82%AC10%20%7C%20%E2%82%AC15%20%7C%20%E2%82%AC29-FFB000)](SUPPORT.md)

[Quickstart](#try-it-in-60-seconds) · [Demo](#see-the-difference) · [Trust model](SECURITY.md) · [Roadmap](docs/ROADMAP.md) · [Italiano](docs/IT.md)

</div>

> **Your agent said “done.” Can it prove it?**

A passed test is not evidence for code that was edited afterwards. Running the exact same failed command again is not progress. And project decisions disappear when conversations end.

ProofGuard turns those three problems into small, deterministic, local checks — no AI API keys, no cloud database, and no mandatory dependencies beyond Python and Git.

## See the difference

Run `python examples/demo.py` from the repository root.

```text
AGENTOS PROOFGUARD | LOCAL DEMO
No evidence                      BLOCKED
Check passed                     VERIFIED
Code changed since last pass     BLOCKED
Regression verified              FAIL
Identical failed attempt         BLOCKED_REPEAT
Fixed + rerun                    VERIFIED
6/6 deterministic expectations met.
```

This demo creates a temporary Git repository, deliberately introduces a regression and verifies each gate outcome. It is a functional demonstration, not an AI performance benchmark.

## What you get

| Module | What it actually does |
|---|---|
| **Quality Gate** | Refuses completion until all configured required checks passed on the current snapshot. |
| **Failure Memory** | Detects identical failed reruns and allows an explicit, intentional retry. |
| **Context Guardian** | Stores explicit decisions, constraints and handoffs locally in SQLite. |
| **Bounded Context** | Exports notes within a requested character budget rather than loading an entire history. |
| **Agent Skill** | Provides a compact agent workflow for reading context, executing trusted checks and reporting only evidenced outcomes. |

```mermaid
flowchart LR
    A["Agent changes code"] --> B["Hash working tree"]
    B --> C["Run named checks"]
    C --> D["Store local evidence"]
    D --> E{"Current evidence?"}
    E -->|Yes, all pass| F["VERIFIED"]
    E -->|Missing / fail / stale| G["BLOCKED"]
    G --> A
```

## Try it in 60 seconds

Requirements: Python 3.10+, Git. The repository is a preview release.

```bash
git clone https://github.com/Skill4you/agentos-proofguard.git
cd agentos-proofguard
python examples/demo.py
python -m proofguard run tests
python -m proofguard run demo
python -m proofguard gate
```

The CLI returns JSON for tools and agents, with exit code 0 for successful actions, 2 for a blocked/failed/stale gate or check, and 1 for an error.

### In your own project

From a trusted checkout, install locally (uses standard Python packaging tools):

```bash
python -m pip install .
cd /path/to/your/git/project
proofguard init
```

Review `proofguard.json` and replace the example checks with meaningful, trusted commands:

```json
{
  "version": 1,
  "required": ["tests"],
  "checks": {
    "tests": {
      "argv": ["python", "-m", "unittest", "discover", "-s", "tests"],
      "timeout_seconds": 120
    }
  }
}
```

```bash
proofguard run tests
proofguard gate
proofguard note decision "Use existing public API; no breaking changes."
proofguard context --max-chars 4000
```

If a check fails twice on unchanged inputs, the second run is blocked. Correct the inputs, or intentionally retry using `proofguard run tests --retry`. If files change after the pass, rerun checks before completion.

### Use with coding agents

The included [SKILL.md](skills/proofguard/SKILL.md) is a self-contained workflow appropriate for agents that support skills. Copy the folder to your agent's supported skills directory, or reference the file directly in project instructions. Install the CLI separately. Compatibility with every agent/version has not yet been independently tested.

An agent that ignores the workflow is not constrained by it. To enforce a gate, use CI; see the included workflow and configure branch protection yourself.

## Trust, not hype

ProofGuard verifies the result of **your configured command against a local Git snapshot**. It does not prove that tests are sufficient, that a deployment succeeded, or that a model has become more accurate. It cannot stop a malicious agent from editing the local database. It does not measure token savings.

See [Security and limitations](SECURITY.md) and [Roadmap](docs/ROADMAP.md) before adoption. The CLI has no required AI calls; the model consumption of your agent depends on its own workflow.

## Help us build it

If this solves a real problem for you, star the repository, try the demo and submit a concise failure case. The project needs transparent comparisons and meaningful feedback, not inflated claims.

[Contribute](CONTRIBUTING.md) · [Report an issue](https://github.com/Skill4you/agentos-proofguard/issues) · [☕ Support the project](SUPPORT.md)

### ☕ Buy me a coffee

[**€10 Supporter**](SUPPORT.md) · [**€15 Backer**](SUPPORT.md) · [**€29 Champion**](SUPPORT.md)

Voluntary, one-time contributions. Everything is available for free.

**Stop guessing. Start proving.**

MIT © 2026 Francesco Pollasto
