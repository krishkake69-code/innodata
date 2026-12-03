"""Harbor verifier for zod feature tasks.

Runs vitest with a single-project config and writes a numerical reward to
/logs/verifier/reward.txt. Paths are env-overridable for Docker-free local runs.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TESTS_DIR = Path(os.getenv("TASK_TESTS_DIR", "/tests"))
REPO_DIR = Path(os.getenv("REPO_DIR", "/app"))
REWARD_DIR = Path(os.getenv("REWARD_DIR", "/logs/verifier"))
PNPM = os.getenv("TASK_PNPM", "pnpm")


def install_support() -> None:
    shutil.copy2(TESTS_DIR / "vitest.task.config.ts", REPO_DIR / "vitest.task.config.ts")
    source = TESTS_DIR / "feature_tests"
    if source.exists():
        for path in source.rglob("*.ts"):
            dest = REPO_DIR / path.relative_to(source)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)


def run_vitest(targets: list[str], xml_path: Path) -> dict[str, str]:
    cmd = [
        PNPM,
        "exec",
        "vitest",
        "run",
        "--config",
        "vitest.task.config.ts",
        "--reporter=junit",
        f"--outputFile={xml_path}",
        *targets,
    ]
    proc = subprocess.run(cmd, cwd=REPO_DIR, capture_output=True, text=True)
    xml_path.with_suffix(".log").write_text(
        "$ " + " ".join(cmd) + "\n\n" + proc.stdout + "\n--- STDERR ---\n" + proc.stderr
    )
    if not xml_path.exists():
        return {}
    root = ET.parse(xml_path).getroot()
    suites = root.findall("testsuite") if root.tag == "testsuites" else [root]
    results: dict[str, str] = {}
    for suite in suites:
        for case in suite.findall("testcase"):
            key = f"{case.get('classname')}::{case.get('name')}"
            if case.find("failure") is not None or case.find("error") is not None:
                results[key] = "FAILED"
            elif case.find("skipped") is not None:
                results[key] = "SKIPPED"
            else:
                results[key] = "PASSED"
    return results


def main() -> int:
    REWARD_DIR.mkdir(parents=True, exist_ok=True)
    install_support()
    f2p = json.loads((TESTS_DIR / "fail_to_pass.json").read_text())
    p2p = json.loads((TESTS_DIR / "pass_to_pass.json").read_text())

    f2p_files = sorted({key.split("::")[0] for key in f2p})
    feature_results = run_vitest(f2p_files, REWARD_DIR / "f2p.xml")
    regression_results = run_vitest([], REWARD_DIR / "p2p.xml")

    regression_bad = [key for key in p2p if regression_results.get(key) != "PASSED"]
    feature_passed = [key for key in f2p if feature_results.get(key) == "PASSED"]
    if regression_bad or not f2p:
        reward = 0.0
    else:
        reward = len(feature_passed) / len(f2p)

    (REWARD_DIR / "reward.txt").write_text(f"{reward}\n")
    (REWARD_DIR / "summary.json").write_text(
        json.dumps(
            {
                "reward": reward,
                "n_fail_to_pass": len(f2p),
                "n_fail_to_pass_passed": len(feature_passed),
                "n_pass_to_pass": len(p2p),
                "regression_failures": regression_bad[:20],
            },
            indent=2,
        )
        + "\n"
    )
    print(f"reward={reward} f2p={len(feature_passed)}/{len(f2p)} p2p_fail={len(regression_bad)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
