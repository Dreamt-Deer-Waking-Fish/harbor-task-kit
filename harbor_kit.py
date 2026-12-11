#!/usr/bin/env python3
"""
harbor-task-kit: Lightweight CLI to scaffold and lint Harbor-format Agent RL tasks.
Zero external dependencies (Python 3.8+ standard library only).
"""
import argparse
import os
import sys

REQUIRED_PATHS = [
    "instruction.md",
    "task.toml",
    "environment/Dockerfile",
    "solution/solve.sh",
    "tests/test.sh",
]


def cmd_lint(root_dir: str) -> int:
    if not os.path.isdir(root_dir):
        print(f"[ERROR] Directory not found: {root_dir}")
        return 1
    if os.path.isfile(os.path.join(root_dir, "task.toml")):
        task_dirs = [root_dir]
    else:
        task_dirs = sorted(
            os.path.join(root_dir, d)
            for d in os.listdir(root_dir)
            if os.path.isdir(os.path.join(root_dir, d))
            and os.path.isfile(os.path.join(root_dir, d, "task.toml"))
        )
    if not task_dirs:
        print(f"[ERROR] No Harbor tasks (containing task.toml) found in {root_dir}")
        return 1
    total_errors = 0
    for td in task_dirs:
        name = os.path.basename(os.path.abspath(td))
        errs = []
        for rel in REQUIRED_PATHS:
            if not os.path.isfile(os.path.join(td, rel)):
                errs.append(f"Missing required file: {rel}")
        for dp, _, fns in os.walk(td):
            for fn in fns:
                if fn.endswith(".sh"):
                    p = os.path.join(dp, fn)
                    with open(p, "rb") as f:
                        if b"\r\n" in f.read():
                            errs.append(f"CRLF detected in shell script (must be LF): {os.path.relpath(p, td)}")
        tests_dir = os.path.join(td, "tests")
        if os.path.isdir(tests_dir):
            has_reward = any(
                "reward.txt" in open(os.path.join(tests_dir, fn), encoding="utf-8", errors="ignore").read()
                for fn in os.listdir(tests_dir)
                if os.path.isfile(os.path.join(tests_dir, fn))
            )
            if not has_reward:
                errs.append("Verifier in tests/ does not reference reward.txt")
        if errs:
            total_errors += len(errs)
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"[PASS] {name} (structure, LF scripts, verifier reward.txt OK)")
    return 0 if total_errors == 0 else 1


def cmd_init(target_dir: str, name: str) -> int:
    task_dir = os.path.join(target_dir, name)
    for sub in ("environment", "solution", "tests"):
        os.makedirs(os.path.join(task_dir, sub), exist_ok=True)
    files = {
        "task.toml": 'version = "1.0"\n\n[metadata]\nauthor_name = "NovaDev Studio"\ndifficulty = "medium"\ncategory = "terminal-tools"\nlanguage = "en"\n\n[verifier]\ntimeout_sec = 120.0\n\n[agent]\ntimeout_sec = 300.0\n',
        "instruction.md": f"# {name}\n\nDescribe the objective, workspace inputs, and expected outputs here.\n",
        "environment/Dockerfile": 'FROM python:3.11-slim\nWORKDIR /workspace\nCMD ["sleep", "infinity"]\n',
        "solution/solve.sh": "#!/usr/bin/env bash\nset -euo pipefail\necho 'Implement oracle solution here'\n",
        "tests/test.sh": "#!/usr/bin/env bash\nset -uo pipefail\nmkdir -p /logs/verifier\necho '1.0' > /logs/verifier/reward.txt\n",
    }
    for rel, content in files.items():
        with open(os.path.join(task_dir, rel), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print(f"[OK] Scaffolded Harbor task at {task_dir}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Harbor Agent RL Task Scaffold & Linter CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_lint = sub.add_parser("lint", help="Validate Harbor task directory structure and LF endings")
    p_lint.add_argument("path")
    p_init = sub.add_parser("init", help="Scaffold a new Harbor-format RL task")
    p_init.add_argument("name")
    p_init.add_argument("--dir", default=".")
    args = parser.parse_args()
    sys.exit(cmd_lint(args.path) if args.cmd == "lint" else cmd_init(args.dir, args.name))


if __name__ == "__main__":
    main()
