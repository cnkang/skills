#!/usr/bin/env python3
"""Validate discoverability and self-contained Agent Skills packages (requires PyYAML)."""

from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path
from urllib.parse import unquote

import yaml

LEGACY_SKILLS = (
    "conventional-commit-batcher",
    "dev-jev",
    "repository-quality-gate-fixer",
    "sonarcloud-link-inspector",
)
QDRANT_SKILLS = ("qdrant-memory",)
# Deliberate catalog changes only; never discover fixtures or nested packages as skills.
SKILLS = LEGACY_SKILLS + QDRANT_SKILLS
FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
ENTRYPOINT = "SKILL.md"
LINK = re.compile(r"\[[^\]]*\]\(([^\s)]+)(?:\s[^)]*)?\)")
RESOURCE = re.compile(
    r"(?<![\w/])(?:scripts|references|examples|assets|agents)/[\w./-]+"
)
IGNORED = {".git", ".venv", "node_modules", "__pycache__", ".pytest_cache"}
CATALOG_READMES = ("README.md", "README_zh-CN.md")
CATALOG_ROW = re.compile(
    r"\|\s*\[(?P<name>[a-z0-9-]+)\]\((?P=name)/SKILL\.md\)\s*\|\s*(?P<version>\d+\.\d+\.\d+)\s*\|"
)
INSTALLER_VERSION = re.compile(r'^VERSION = "([^"]+)"', re.M)
RUNTIME_PIN = "hermes-plugin-qdrant-memory[mcp]=={version}"


def files_under(root: Path):
    return (
        p
        for p in root.rglob("*")
        if p.is_file()
        and not any(part in IGNORED for part in p.relative_to(root).parts)
    )


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing YAML frontmatter")
    value = yaml.safe_load(text.split("\n---\n", 1)[0][4:])
    if not isinstance(value, dict):
        raise ValueError("frontmatter must be a mapping")
    return value


def check_target(root: Path, source: Path, target: str, errors: list[str]) -> None:
    if ":" in target or target.startswith("#"):
        return
    path = unquote(target.split("#", 1)[0])
    if not path:
        return
    destination = (source.parent / path).resolve()
    if not destination.is_relative_to(root.resolve()):
        errors.append(f"{source}: package-external reference {target}")
    elif not destination.exists():
        errors.append(f"{source}: missing reference {target}")


def check_identity(root: Path, data: dict) -> list[str]:
    """Check the required frontmatter fields and their value constraints."""
    errors: list[str] = []
    name = data.get("name")
    if (
        not isinstance(name, str)
        or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
        or len(name) > 64
        or name != root.name
    ):
        errors.append(f"{root}: name must match folder and naming constraints")
    if set(data) - FIELDS:
        errors.append(f"{root}: unsupported fields {sorted(set(data) - FIELDS)}")
    for field, limit in (("description", 1024), ("compatibility", 500)):
        value = data.get(field)
        if (field == "description" or value is not None) and (
            not isinstance(value, str) or not 0 < len(value) <= limit
        ):
            errors.append(f"{root}: invalid {field}")
    errors.extend(check_metadata(root, data))
    if data.get("license") != "MIT" or not (root / "LICENSE").is_file():
        errors.append(f"{root}: independently distributed MIT license is missing")
    return errors


def check_metadata(root: Path, data: dict) -> list[str]:
    metadata = data.get("metadata", {})
    if not isinstance(metadata, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()
    ):
        return [f"{root}: metadata must map strings to strings"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][\w.-]+)?", metadata.get("version", "")):
        return [f"{root}: metadata.version must be a quoted semantic version"]
    return []


def check_python_file(path: Path) -> list[str]:
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (SyntaxError, UnicodeError) as exc:
        return [f"{path}: Python syntax error ({exc})"]
    return []


def check_markdown_file(root: Path, path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    for target in LINK.findall(text):
        check_target(root, path, target, errors)
    # Resource mentions are relative to the package unless explicitly linked.
    if path.name == ENTRYPOINT:
        for target in RESOURCE.findall(text):
            check_target(root, path, target.rstrip("."), errors)
        if re.search(r"\bTODO\b|\bTBD\b|\[INSERT", text):
            errors.append(f"{path}: unfinished entrypoint placeholder")
    return errors


def check_files(root: Path) -> list[str]:
    """Check every packaged file for symlinks, syntax and broken references."""
    errors: list[str] = []
    for path in files_under(root):
        if not path.resolve().is_relative_to(root.resolve()):
            errors.append(f"{path}: package-external symlink")
        if path.name == ENTRYPOINT and path != root / ENTRYPOINT:
            errors.append(f"{path}: duplicate nested entrypoint")
        if path.suffix == ".py":
            errors.extend(check_python_file(path))
        if path.suffix == ".md":
            errors.extend(check_markdown_file(root, path))
    return errors


def check_ui(root: Path, name: str | None) -> list[str]:
    ui = root / "agents" / "openai.yaml"
    if not ui.exists():
        return []
    try:
        config = yaml.safe_load(ui.read_text(encoding="utf-8"))
        interface = config["interface"]
        short = interface["short_description"]
        if not 25 <= len(short) <= 64 or f"${name}" not in interface["default_prompt"]:
            return [f"{ui}: invalid UI description or invocation prompt"]
    except (KeyError, TypeError, yaml.YAMLError):
        return [f"{ui}: invalid UI metadata"]
    return []


def validate_skill(root: Path) -> list[str]:
    try:
        data = frontmatter(root / ENTRYPOINT)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        return [f"{root}: invalid entrypoint ({exc})"]
    errors = check_identity(root, data)
    errors.extend(check_files(root))
    errors.extend(check_ui(root, data.get("name")))
    return errors


def skill_version(root: Path, name: str) -> str | None:
    try:
        version = (
            frontmatter(root / name / ENTRYPOINT).get("metadata", {}).get("version")
        )
    except (ValueError, OSError, yaml.YAMLError, AttributeError):
        return None
    return version if isinstance(version, str) else None


def check_catalog_versions(root: Path) -> list[str]:
    errors: list[str] = []
    expected = {name: skill_version(root, name) for name in SKILLS}
    for readme_name in CATALOG_READMES:
        path = root / readme_name
        if not path.is_file():
            errors.append(
                f"{readme_name}: missing catalog; copy each SKILL.md metadata.version into the Version column"
            )
            continue
        found = {
            match.group("name"): match.group("version")
            for match in CATALOG_ROW.finditer(path.read_text(encoding="utf-8"))
        }
        for name, version in expected.items():
            if version is None:
                continue
            catalog_version = found.get(name)
            if catalog_version != version:
                shown = catalog_version if catalog_version is not None else "missing"
                errors.append(
                    f"{readme_name}: catalog lists {name} {shown} but {name}/SKILL.md metadata.version is {version}; "
                    f"set the catalog Version cell to {version}"
                )
    return errors


def installer_runtime_version(root: Path) -> str | None:
    path = root / "qdrant-memory" / "scripts" / "install_runtime.py"
    if not path.is_file():
        return None
    match = INSTALLER_VERSION.search(path.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def check_runtime_default(root: Path) -> list[str]:
    version = installer_runtime_version(root)
    if version is None:
        return [
            'qdrant-memory/scripts/install_runtime.py: missing VERSION = "x.y.z" default'
        ]
    errors: list[str] = []
    pin = RUNTIME_PIN.format(version=version)
    workflow = root / ".github" / "workflows" / "validate.yml"
    if not workflow.is_file():
        errors.append(
            f".github/workflows/validate.yml: missing; pin the required Runtime lane to install_runtime.py VERSION {version}"
        )
    else:
        text = workflow.read_text(encoding="utf-8")
        runtime_envs = re.findall(r"QDRANT_RUNTIME_VERSION: '([^']+)'", text)
        install_envs = re.findall(
            r"QDRANT_SKILL_INSTALL_DEFAULT_VERSION: '([^']+)'", text
        )
        if not runtime_envs or any(found != version for found in runtime_envs):
            errors.append(
                f".github/workflows/validate.yml: QDRANT_RUNTIME_VERSION is {runtime_envs or ['missing']} but install_runtime.py VERSION is {version}; set every required-lane QDRANT_RUNTIME_VERSION to {version}"
            )
        if not install_envs or any(found != version for found in install_envs):
            errors.append(
                f".github/workflows/validate.yml: QDRANT_SKILL_INSTALL_DEFAULT_VERSION is {install_envs or ['missing']} but install_runtime.py VERSION is {version}; set every QDRANT_SKILL_INSTALL_DEFAULT_VERSION to {version}"
            )
        if f"requirements-runtime-qdrant-memory-{version}.txt" not in text:
            errors.append(
                f".github/workflows/validate.yml: required Runtime lane does not use install_runtime.py VERSION {version}; point the required lane at requirements-runtime-qdrant-memory-{version}.txt"
            )
    for readme_name in CATALOG_READMES:
        path = root / readme_name
        if path.is_file() and pin not in path.read_text(encoding="utf-8"):
            errors.append(
                f"{readme_name}: install example does not pin {pin}; update the published Runtime pin to match install_runtime.py VERSION {version}"
            )
    wheel_lock = (
        root
        / ".github"
        / "runtime-wheel-locks"
        / f"requirements-runtime-qdrant-memory-{version}.txt"
    )
    if not wheel_lock.is_file():
        errors.append(
            f"{wheel_lock.relative_to(root)}: missing hash lock for install_runtime.py VERSION {version}; add the wheel lock before bumping VERSION"
        )
    current_source = root / ".github" / "requirements-current-runtime-ci.in"
    if (
        current_source.is_file()
        and f"hermes-plugin-qdrant-memory[mcp]=={version}"
        not in current_source.read_text(encoding="utf-8")
    ):
        errors.append(
            f".github/requirements-current-runtime-ci.in: current Runtime pin is not {version}; update the lock source to match install_runtime.py VERSION"
        )
    current_lock = root / ".github" / "requirements-current-runtime-ci.txt"
    if (
        current_lock.is_file()
        and f"hermes-plugin-qdrant-memory=={version}"
        not in current_lock.read_text(encoding="utf-8")
    ):
        errors.append(
            f".github/requirements-current-runtime-ci.txt: compiled Runtime pin is not {version}; regenerate the lock to match install_runtime.py VERSION"
        )
    return errors


def validate_repository(root: Path) -> list[str]:
    errors = []
    entries = [p for p in files_under(root) if p.name == ENTRYPOINT]
    expected = {root / name / ENTRYPOINT for name in SKILLS}
    if set(entries) != expected:
        errors.append(
            "repository must expose exactly the controlled unique top-level skill entrypoints: "
            + ", ".join(SKILLS)
        )
    for name in SKILLS:
        errors.extend(validate_skill(root / name))
    for folder in (root / "scripts", root / "tests"):
        if folder.exists():
            for path in folder.rglob("*.py"):
                errors.extend(check_python_file(path))
    errors.extend(check_catalog_versions(root))
    errors.extend(check_runtime_default(root))
    from validate_distribution_docs import check_distribution_docs

    errors.extend(check_distribution_docs(root))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path", nargs="?", type=Path, default=Path(__file__).resolve().parents[1]
    )
    args = parser.parse_args()
    errors = (
        validate_skill(args.path)
        if (args.path / ENTRYPOINT).exists()
        else validate_repository(args.path)
    )
    for error in errors:
        print(error)
    if not errors:
        print("Skill package validation passed")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
