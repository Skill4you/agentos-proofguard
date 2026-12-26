"""A reproducible, self-contained stale-evidence demo; no LLM, no network."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proofguard.core import initialize, run_check, gate


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        initialize(root)
        file = root / "calc.py"
        file.write_text("def add(a, b): return a + b\n")
        (root / "proofguard.json").write_text(json.dumps({
            "version": 1, "required": ["smoke"], "checks": {
                "smoke": {"argv": [sys.executable, "-B", "-c", "from calc import add; assert add(2, 2) == 4"]}
            }
        }))
        steps = []
        steps.append(("No evidence", gate(root)["status"]))
        assert run_check(root, "smoke")["status"] == "PASS"
        steps.append(("Check passed", gate(root)["status"]))
        file.write_text("def add(a, b): return a - b\n")
        steps.append(("Code changed since last pass", gate(root)["status"]))
        steps.append(("Regression verified", run_check(root, "smoke")["status"]))
        steps.append(("Identical failed attempt", run_check(root, "smoke")["status"]))
        file.write_text("def add(a, b): return a + b\n")
        assert run_check(root, "smoke")["status"] == "PASS"
        steps.append(("Fixed + rerun", gate(root)["status"]))
        expected = ["BLOCKED", "VERIFIED", "BLOCKED", "FAIL", "BLOCKED_REPEAT", "VERIFIED"]
        assert [s for _, s in steps] == expected
        print("AGENTOS PROOFGUARD | LOCAL DEMO")
        for label, status in steps:
            print(f"{label:<32} {status}")
        print("6/6 deterministic expectations met.")


if __name__ == "__main__":
    main()
