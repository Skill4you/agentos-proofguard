from __future__ import annotations
import argparse
import json
from pathlib import Path
import sqlite3
import sys
from .core import VERSION, GuardError, project_root, initialize, run_check, gate, add_note, context


def main(argv=None):
    parser = argparse.ArgumentParser(prog="proofguard", description="Never say done without proof.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Git working tree (default: current directory)")
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init", help="Create a starter configuration and local state")
    run = sub.add_parser("run", help="Run a trusted configured check")
    run.add_argument("name")
    run.add_argument("--retry", action="store_true", help="Intentionally rerun an unchanged failed check")
    sub.add_parser("gate", help="Verify every required check against current snapshot")
    note = sub.add_parser("note", help="Record a non-secret local decision or constraint")
    note.add_argument("kind", choices=["decision", "constraint", "failure", "handoff"])
    note.add_argument("body")
    ctx = sub.add_parser("context", help="Retrieve bounded project notes")
    ctx.add_argument("--max-chars", type=int, default=4000)
    args = parser.parse_args(argv)
    try:
        root = project_root(args.root)
        if args.action == "init":
            initialize(root)
            result = {"status": "INITIALIZED", "config": "proofguard.json"}
        elif args.action == "run":
            result = run_check(root, args.name, args.retry)
        elif args.action == "gate":
            result = gate(root)
        elif args.action == "note":
            result = {"status": "RECORDED", "note_id": add_note(root, args.kind, args.body)}
        else:
            result = context(root, args.max_chars)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 2 if result.get("status") in {"FAIL", "STALE", "BLOCKED", "BLOCKED_REPEAT"} else 0
    except (GuardError, OSError, sqlite3.Error) as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
