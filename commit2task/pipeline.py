"""Commit2Task (zod edition): replay complex upstream feature commits as tasks.

For a real feature commit C:
  base_commit = C^1
  solution    = source-only diff base -> C
  tests       = upstream vitest tests from C
  instruction = commit subject + docs diff + upstream test names
  F2P/P2P     = vitest node IDs derived by running tests before/after the patch

No model invents code, requirements or tests, so results are reproducible.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache"
OUTPUTS = ROOT / "outputs"
TEMPLATES = ROOT / "templates"
CONFIG = Path(__file__).with_name("features.json")
LOCAL_PYTHON = ROOT / ".venv" / "bin" / "python"
PNPM = ROOT / ".tools" / "node_modules" / ".bin" / "pnpm"

FEATURE_RE = re.compile(r"\b(feat|add|support|implement|introduce|allow|expose)\b", re.I)
REJECT_RE = re.compile(r"\b(fix|bug|hotfix|revert|docs?|chore|locale|bump|typo|release)\b", re.I)
CASE_RE = re.compile(r"^\+\s*(?:it|test)\(\s*[\"'`]([^\"'`]+)", re.M)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def sh(cmd, cwd=None, env=None, check=True):
    proc = subprocess.run(
        [str(c) for c in cmd],
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
    )
    if check and proc.returncode:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(str(c) for c in cmd)}\n"
            f"{proc.stdout[-4000:]}\n{proc.stderr[-2000:]}"
        )
    return proc


def git(repo, *args, check=True):
    return sh(["git", "-C", str(repo), *[str(a) for a in args]], check=check)


def render(template_name: str, ctx: dict[str, str]) -> str:
    text = (TEMPLATES / template_name).read_text()
    for key, value in ctx.items():
        text = re.sub(rf"\b{re.escape(key)}\b", lambda _: str(value), text)
    return text


def added_lines(diff_text: str) -> list[str]:
    return [line[1:].strip() for line in diff_text.splitlines()
            if line.startswith("+") and not line.startswith("+++") and line[1:].strip()]


def clean_prose(line: str) -> str:
    line = line.strip()
    line = re.sub(r"^[-*+]\s+", "", line)
    line = re.sub(r"`([^`]+)`", r"\1", line)
    line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
    line = re.sub(r"<[^>]+>", "", line)
    line = re.sub(r"\s+", " ", line).strip().rstrip(".,;:")
    return line


def clone_repo(url: str, dest: Path) -> Path:
    if not (dest / ".git").exists():
        sh(["git", "clone", "--quiet", url, str(dest)])
    return dest


def discover(repo: Path, after_tag: str, limit: int) -> list[dict]:
    log = git(repo, "log", "--first-parent", "--format=%H%x09%s", f"{after_tag}..HEAD").stdout
    found, areas = [], set()
    for line in log.splitlines():
        sha, _, subject = line.partition("\t")
        if not FEATURE_RE.search(subject) or REJECT_RE.search(subject):
            continue
        files = git(repo, "diff", "--name-only", f"{sha}^1", sha).stdout.split()
        if not any(f.startswith("packages/zod/src/") and "/tests/" not in f and f.endswith(".ts") for f in files):
            continue
        if not any("/tests/" in f and f.endswith(".test.ts") for f in files):
            continue
        area = next((f.split("/")[3] for f in files if f.startswith("packages/zod/src/")), "core")
        if area in areas:
            continue
        areas.add(area)
        found.append({
            "slug": re.sub(r"[^a-z0-9]+", "-", subject.lower()).strip("-")[:48],
            "commit": sha,
            "title": subject,
            "area": area,
        })
        if len(found) >= limit:
            break
    return found


# --------------------------------------------------------------------------- #
# task synthesis
# --------------------------------------------------------------------------- #
def build_instruction(feature: dict, base: str, body: list[str], docs: list[str], criteria: list[str]) -> str:
    docs_clean = []
    for raw in docs:
        clean = clean_prose(raw)
        if len(clean) > 40 and clean.endswith((".", ":")) and not clean.startswith(("#", "|", "```", "{")):
            docs_clean.append(clean)
        if len(docs_clean) >= 20:
            break
    title = clean_prose(re.sub(r"^feat(?:\([^)]*\))?:\s*", "", feature["title"]))
    out = [
        f"# Implement: {title}",
        "",
        "## Context",
        "",
        "You are working in a clean checkout of `colinhacks/zod`, a TypeScript "
        "schema-validation library, at commit "
        f"`{base}`. The repository builds and its full test suite passes at this commit.",
        "Add the feature described below without breaking existing behavior.",
        "",
        "## Requirement",
        "",
        f"- {title}.",
    ]
    out += [f"- {clean_prose(line)}." for line in body[:14] if len(clean_prose(line)) > 12]
    out += [f"- {line}." for line in docs_clean]
    if criteria:
        out += ["", "## Acceptance criteria", ""]
        out += [f"- {line.rstrip('.')}." for line in criteria[:20]]
    out += [
        "",
        "## Constraints",
        "",
        "- Implement the feature in the library source under `packages/zod/src/`.",
        "- Do not modify, delete, or bypass any test files.",
        "- Keep the complete existing test suite green; no regressions are accepted.",
        "- Do not add network calls, credentials, or external services.",
        "- Do not change the package version or unrelated packages.",
        "",
    ]
    return "\n".join(out)


def write_task(task_dir: Path, feature: dict, base: str, config: dict, patch: str,
               instruction: str, feature_tests: dict[str, str], f2p: list[str], p2p: list[str]) -> None:
    ctx = {
        "SLUG": feature["slug"],
        "TITLE": feature["title"],
        "REPO_URL": config["repo_url"],
        "BASE_COMMIT": base,
        "SOURCE_COMMIT": feature["commit"],
    }
    for sub in ("environment", "solution", "tests/feature_tests", "evidence"):
        (task_dir / sub).mkdir(parents=True, exist_ok=True)
    (task_dir / "instruction.md").write_text(instruction)
    (task_dir / "task.toml").write_text(render("task.toml.tpl", ctx))
    (task_dir / "environment" / "Dockerfile").write_text(render("Dockerfile.tpl", ctx))
    (task_dir / "solution" / "feature.patch").write_text(patch)
    solve = task_dir / "solution" / "solve.sh"
    solve.write_text(render("solve.sh.tpl", ctx))
    solve.chmod(0o755)
    entry = task_dir / "tests" / "test.sh"
    entry.write_text(render("test.sh.tpl", ctx))
    entry.chmod(0o755)
    for name in ("grade.py", "vitest.task.config.ts"):
        shutil.copy2(TEMPLATES / name, task_dir / "tests" / name)
    (task_dir / "tests" / "fail_to_pass.json").write_text(json.dumps(f2p, indent=2) + "\n")
    (task_dir / "tests" / "pass_to_pass.json").write_text(json.dumps(p2p, indent=2) + "\n")
    for rel, content in feature_tests.items():
        dest = task_dir / "tests" / "feature_tests" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)


def reset_work(work: Path) -> None:
    git(work, "checkout", "--", ".")
    git(work, "clean", "-fdq", "--", "packages/zod/src")


def install_tests(work: Path, feature_tests: dict[str, str]) -> None:
    for rel, content in feature_tests.items():
        dest = work / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)


def vitest_results(work: Path, targets: list[str]) -> tuple[dict[str, str], bool]:
    xml = work / ".c2t-junit.xml"
    xml.unlink(missing_ok=True)
    proc = sh(
        [PNPM, "exec", "vitest", "run", "--config", "vitest.task.config.ts",
         "--reporter=junit", f"--outputFile={xml}", *targets],
        cwd=work,
        check=False,
    )
    if not xml.exists():
        return {}, True
    root = ET.parse(xml).getroot()
    suites = root.findall("testsuite") if root.tag == "testsuites" else [root]
    results: dict[str, str] = {}
    suite_error = False
    for suite in suites:
        cases = suite.findall("testcase")
        failures = int(suite.attrib.get("failures", 0)) + int(suite.attrib.get("errors", 0))
        if failures and not cases:
            suite_error = True
        for case in cases:
            key = f"{case.get('classname')}::{case.get('name')}"
            if case.find("failure") is not None or case.find("error") is not None:
                results[key] = "FAILED"
            elif case.find("skipped") is not None:
                results[key] = "SKIPPED"
            else:
                results[key] = "PASSED"
    combined = proc.stdout + "\n" + proc.stderr
    if "Failed to load" in combined or "Unhandled error" in combined:
        suite_error = True
    xml.unlink(missing_ok=True)
    return results, suite_error


def apply_patch(work: Path, patch: str) -> None:
    tmp = Path(tempfile.mktemp(suffix=".patch"))
    tmp.write_text(patch)
    try:
        git(work, "apply", str(tmp))
    finally:
        tmp.unlink(missing_ok=True)


def local_grade(task_dir: Path, work: Path, mode: str) -> float:
    env = os.environ.copy()
    env.update({
        "TASK_TESTS_DIR": str(task_dir / "tests"),
        "REPO_DIR": str(work),
        "REWARD_DIR": str(task_dir / "evidence" / mode),
        "TASK_PNPM": str(PNPM),
    })
    sh([LOCAL_PYTHON, str(task_dir / "tests" / "grade.py")], env=env)
    return float((task_dir / "evidence" / mode / "reward.txt").read_text().strip())


# --------------------------------------------------------------------------- #
# orchestration
# --------------------------------------------------------------------------- #
def build_feature(repo: Path, feature: dict, config: dict, out_dir: Path) -> dict:
    sha = feature["commit"]
    base = git(repo, "rev-parse", f"{sha}^1").stdout.strip()
    files = git(repo, "diff", "--name-only", base, sha).stdout.split()
    src_files = [f for f in files if f.startswith("packages/zod/src/") and "/tests/" not in f and f.endswith((".ts", ".tsx"))]
    test_files = [f for f in files if "/tests/" in f and f.endswith(".test.ts")]
    doc_files = [f for f in files if f.startswith("packages/docs/") and f.endswith((".md", ".mdx"))]
    if not src_files or not test_files:
        return {"slug": feature["slug"], "status": "skipped", "reason": "no source/test changes"}

    patch = git(repo, "diff", base, sha, "--", *src_files).stdout
    paragraphs, current = [], []
    for line in git(repo, "log", "-1", "--format=%B", sha).stdout.splitlines():
        text = line.strip()
        if not text:
            if current:
                paragraphs.append(" ".join(current))
                current = []
            continue
        if re.match(r"^(Fixes|Closes|Resolves|Co-authored-by)\b", text):
            continue
        current.append(text)
    if current:
        paragraphs.append(" ".join(current))
    body = paragraphs[1:]  # first paragraph is the commit subject, already the title
    docs = added_lines(git(repo, "diff", base, sha, "--", *doc_files).stdout) if doc_files else []
    test_diff = git(repo, "diff", base, sha, "--", *test_files).stdout
    criteria = [clean_prose(name) for name in CASE_RE.findall(test_diff)]
    feature_tests = {}
    for rel in test_files:
        shown = git(repo, "show", f"{sha}:{rel}", check=False)
        if shown.returncode == 0:
            feature_tests[rel] = shown.stdout

    task_dir = out_dir / feature["slug"]
    work = Path(tempfile.mkdtemp(prefix="z2t-"))
    result = {"slug": feature["slug"], "base_commit": base, "source_commit": sha, "status": "ok"}
    try:
        git(repo, "worktree", "add", "--detach", str(work), base)
        sh([PNPM, "install", "--silent"], cwd=work)
        shutil.copy2(TEMPLATES / "vitest.task.config.ts", work / "vitest.task.config.ts")

        # Upstream tests must pass with the reference patch.
        install_tests(work, feature_tests)
        apply_patch(work, patch)
        patched, _ = vitest_results(work, test_files)
        candidates = [key for key, outcome in patched.items() if outcome == "PASSED"]
        added_names = set(CASE_RE.findall(test_diff))
        narrowed = [key for key in candidates if key.split("::")[-1] in added_names]
        if narrowed:
            candidates = narrowed
        if not candidates:
            result.update(status="rejected", reason="no passing tests with patch")
            return result

        # The same tests must fail at the base commit.
        reset_work(work)
        install_tests(work, feature_tests)
        at_base, suite_error = vitest_results(work, test_files)
        f2p = list(candidates) if suite_error else [
            key for key in candidates if at_base.get(key) in ("FAILED", "ERROR")
        ]
        if not f2p:
            result.update(status="rejected", reason="no failing feature tests at base")
            return result

        # Regressions: the full untouched base suite must be completely green.
        reset_work(work)
        full, suite_error = vitest_results(work, [])
        if suite_error or any(outcome == "FAILED" for outcome in full.values()):
            result.update(status="rejected", reason="base suite is not fully green")
            return result
        f2p_set = set(f2p)
        p2p = [key for key, outcome in full.items() if outcome == "PASSED" and key not in f2p_set]
        if not p2p:
            result.update(status="rejected", reason="no regression tests collected")
            return result

        instruction = build_instruction(feature, base, body, docs, criteria)
        write_task(task_dir, feature, base, config, patch, instruction, feature_tests, f2p, p2p)

        # Replay the Harbor validation matrix locally.
        reset_work(work)
        nop = local_grade(task_dir, work, "nop")
        reset_work(work)
        apply_patch(work, patch)
        oracle = local_grade(task_dir, work, "oracle")
        result.update(nop_reward=nop, oracle_reward=oracle, n_f2p=len(f2p), n_p2p=len(p2p))
        if nop != 0.0 or oracle != 1.0:
            result.update(status="rejected", reason=f"validation matrix {nop}/{oracle}")
            return result

        # Mutation: apply the real solution, then revert one source file to the
        # base version, producing an incomplete implementation the tests must catch.
        blocks = [b for b in re.split(r"(?=^diff --git )", patch, flags=re.M)
                  if b.startswith("diff --git")]
        paths = []
        for block in blocks:
            match = re.search(r"^diff --git a/(\S+) b/", block, re.M)
            if match:
                paths.append(match.group(1))
        for index, path in enumerate(paths):
            try:
                reset_work(work)
                apply_patch(work, patch)
                git(work, "checkout", base, "--", path)
                mutated = local_grade(task_dir, work, f"mutant-{index}")
            except RuntimeError:
                continue
            result.update(mutant_reward=mutated, mutant_file=path, mutation_detected=mutated < 1.0)
            if mutated < 1.0:
                break
        return result
    finally:
        git(repo, "worktree", "remove", "--force", str(work), check=False)
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Commit2Task zod task factory")
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--out", type=Path, default=OUTPUTS / "tasks")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--discover", action="store_true")
    parser.add_argument("--only", default=None)
    args = parser.parse_args()

    config = json.loads(args.config.read_text())
    repo = clone_repo(config["repo_url"], CACHE / "zod")
    features = discover(repo, config["after_tag"], args.limit) if args.discover else config["features"]
    if args.only:
        features = [f for f in features if f["slug"] == args.only]
    args.out.mkdir(parents=True, exist_ok=True)

    results = []
    for feature in features[: args.limit]:
        print(f"[commit2task] building {feature['slug']} ...", flush=True)
        try:
            result = build_feature(repo, feature, config, args.out)
        except Exception as exc:
            result = {"slug": feature["slug"], "status": "error", "reason": str(exc)}
        print(f"[commit2task] {feature['slug']}: {result}", flush=True)
        results.append(result)

    summary = OUTPUTS / "validation.json"
    summary.parent.mkdir(parents=True, exist_ok=True)
    summary.write_text(json.dumps(results, indent=2) + "\n")
    print(f"[commit2task] summary -> {summary}")
    return 0 if any(r.get("status") == "ok" for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
