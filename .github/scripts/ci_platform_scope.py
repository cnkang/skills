#!/usr/bin/env python3
"""Classify whether a Skills change needs native platform qualification."""

from __future__ import annotations

import argparse
import fnmatch
import subprocess
import sys
from pathlib import Path

PROFILES = {
    "skills": {
        "native": (
            ".github/**",
            "scripts/**",
            "**/scripts/**",
            "**/package.json",
            "**/package-lock.json",
            "**/requirements*.txt",
            "tests/test_ci_acceptance.py",
            "tests/test_installer_native_acl.py",
            "tests/test_install_runtime_versions.py",
            "tests/test_skill_runtime_install.py",
            "tests/test_qdrant_runtime_e2e.py",
            "tests/test_hermes_skill_paths.py",
            "tests/test_local_agent_mcp.py",
            "tests/test_shared_memory_mcp.py",
            "tests/agent-hosts/pi/**",
            "**/tests/test_ci_acceptance.py",
            "**/tests/test_installer_native_acl.py",
            "**/tests/test_install_runtime_versions.py",
            "**/tests/test_skill_runtime_install.py",
            "**/tests/test_qdrant_runtime_e2e.py",
            "**/tests/test_hermes_skill_paths.py",
            "**/tests/test_local_agent_mcp.py",
            "**/tests/test_shared_memory_mcp.py",
            "**/tests/agent-hosts/pi/**",
        ),
        "safe": (
            "*.md",
            "docs/**",
            "tests/**",
        ),
    },
}


def _matches(path: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def _normalize(path: str) -> str:
    path = path.replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path


def classify(profile: str, files: list[str]) -> bool:
    if profile not in PROFILES:
        raise ValueError(f"unknown platform scope profile: {profile}")
    normalized = [_normalize(path) for path in files if path]
    if not normalized:
        return True
    config = PROFILES[profile]
    if any(_matches(path, config["native"]) for path in normalized):
        return True
    return not all(_matches(path, config["safe"]) for path in normalized)


def _git_files(repo: Path, base: str, head: str) -> list[str]:
    result = subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "diff",
            "--name-only",
            "--no-renames",
            f"{base}...{head}",
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=sorted(PROFILES))
    parser.add_argument("--repo", default=".")
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--files", nargs="*")
    args = parser.parse_args(argv)
    try:
        if args.files is not None:
            files = list(args.files)
        else:
            if not args.base or not args.head:
                raise ValueError("both --base and --head are required")
            files = _git_files(Path(args.repo), args.base, args.head)
        needed = classify(args.profile, files)
    except Exception as exc:  # noqa: BLE001 - fail closed on policy errors
        print(f"platform scope classification failed: {exc}", file=sys.stderr)
        needed = True
    print("true" if needed else "false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
