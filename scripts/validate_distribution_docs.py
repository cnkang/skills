"""Check current Qdrant Memory documentation against its recorded distribution state."""

from __future__ import annotations

import re
from pathlib import Path

SOURCE = "qdrant-memory/references/distribution.md"
ROWS = {
    "runtime": "Runtime and Hermes Native plugin",
    "catalog": "Hermes official Plugin Catalog",
    "fallback": "Hermes 1.0.1 bundled fallback catalog",
    "installer": "Skill bundled standalone installer",
    "mcp": "Python MCP distribution",
    "launcher": "Managed Launcher",
    "dsh": "DSH Bundle",
    "codex": "Codex plugin in the `cnkang` marketplace",
    "workbuddy": "WorkBuddy connector",
    "workbuddy_draft": "WorkBuddy connector draft",
}
README_SECTIONS = {
    "README.md": "### Published versions and development source",
    "README_zh-CN.md": "### 已发布版本与开发源码",
}
VERSION = re.compile(r"(?<![\w.])\d+\.\d+\.\d+(?:-rc\.\d+)?")
SHA = re.compile(r"\b[0-9a-f]{40}\b")
PIN = re.compile(
    r"(?P<package>hermes-plugin-qdrant-memory(?:\[[^\]\s]+\])?|qdrant-memory-mcp)=="
    r"(?P<version>\d+\.\d+\.\d+(?:-rc\.\d+)?)"
    r"|@cnkang/qdrant-memory-(?P<npm>dsh-bundle|launcher)@"
    r"(?P<npm_version>\d+\.\d+\.\d+(?:-rc\.\d+)?)"
)


def _read(root: Path, name: str) -> str:
    """Read a UTF-8 document relative to the repository root."""
    return (root / name).read_text(encoding="utf-8")


def _normal(text: str) -> str:
    """Collapse whitespace so checks also match wrapped prose."""
    return " ".join(text.split())


def _contains(text: str, value: str) -> bool:
    """Return whether text contains a complete version or identifier."""
    return (
        re.search(r"(?<![\w.])" + re.escape(value) + r"(?![\w]|\.\d|-rc\.)", text)
        is not None
    )


def _section(text: str, heading: str) -> str:
    """Return a Markdown section up to the next heading of the same or higher level."""
    match = re.search(r"^" + re.escape(heading) + r"[ \t]*$", text, re.M)
    if not match:
        return ""
    level = len(heading) - len(heading.lstrip("#"))
    rest = text[match.end() :]
    end = re.search(r"^#{1," + str(level) + r"} ", rest, re.M)
    return rest[: end.start()] if end else rest


def _table(text: str) -> list[list[str]]:
    """Extract Markdown table data rows, excluding headers and separators."""
    rows = []
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        if index + 1 < len(lines) and re.match(r"^\|\s*:?-", lines[index + 1]):
            continue
        rows.append(cells)
    return rows


def _dependency(text: str, name: str) -> str:
    """Extract a named dependency version from a distribution description."""
    match = re.search(re.escape(name) + r"\s+(" + VERSION.pattern + r")", text)
    return match.group(1) if match else ""


def _code_blocks(text: str) -> list[tuple[str, str]]:
    """Extract fenced examples while ignoring translated shell comments."""
    result = []
    for language, body in re.findall(r"```(\w*)\n(.*?)```", text, re.S):
        lines = [
            line.rstrip()
            for line in body.splitlines()
            if line.strip()
            and not (language in {"sh", "bash"} and line.lstrip().startswith("#"))
        ]
        result.append((language, "\n".join(lines)))
    return result


def _current_documents(root: Path) -> dict[str, str]:
    """Load current guidance, excluding historical acceptance and release records."""
    names = [
        "README.md",
        "README_zh-CN.md",
        "qdrant-memory/SKILL.md",
        "docs/qdrant-memory-compatibility.md",
        "integrations/workbuddy/README.md",
    ]
    names.extend(
        path.relative_to(root).as_posix()
        for path in sorted((root / "qdrant-memory/references").glob("*.md"))
    )
    docs = {}
    for name in dict.fromkeys(names):
        path = root / name
        if path.is_file():
            docs[name] = path.read_text(encoding="utf-8")
    runtime = "qdrant-memory/references/runtime.md"
    if runtime in docs:
        historical = _section(docs[runtime], "## Private compatibility baseline")
        if historical:
            docs[runtime] = docs[runtime].replace(historical, "", 1)
    return docs


def check_distribution_docs(root: Path) -> list[str]:
    """Validate installation guidance and bilingual release documentation offline."""
    required = [SOURCE, "CHANGELOG.md", "qdrant-memory/SKILL.md", *README_SECTIONS]
    missing = [
        f"{name}: missing distribution documentation"
        for name in required
        if not (root / name).is_file()
    ]
    if missing:
        return missing

    source = _read(root, SOURCE)
    table = {row[0]: row[1:] for row in _table(source) if len(row) == 4}
    errors: list[str] = []
    for label in ROWS.values():
        if label not in table:
            errors.append(f"{SOURCE}: missing distribution row {label}")
    if errors:
        return errors

    rows = {key: table[label] for key, label in ROWS.items()}
    versions = {key: row[0] for key, row in rows.items()}
    docs = _current_documents(root)

    def require(name: str, *values: str) -> None:
        """Report a missing document or required values in that document."""
        if name not in docs:
            errors.append(f"{name}: missing distribution documentation")
            return
        text = _normal(docs[name])
        for value in values:
            if not value or not _contains(text, value):
                errors.append(
                    f"{name}: expected {value or 'missing source value'} from {SOURCE}"
                )

    runtime = versions["runtime"]
    installer = root / "qdrant-memory/scripts/install_runtime.py"
    match = (
        re.search(r'^VERSION = "([^"]+)"', installer.read_text(encoding="utf-8"), re.M)
        if installer.is_file()
        else None
    )
    installed_default = match.group(1) if match else None
    if installed_default != runtime or versions["installer"] != runtime:
        errors.append(
            f"{SOURCE}: Runtime {runtime}, documented installer {versions['installer']} "
            f"and install_runtime.py VERSION {installed_default} must agree"
        )

    mcp_runtime = _dependency(rows["mcp"][2], "Runtime")
    launcher_runtime = _dependency(rows["launcher"][2], "Runtime")
    dsh_runtime = _dependency(rows["dsh"][2], "Runtime")
    dsh_launcher = _dependency(rows["dsh"][2], "Launcher")
    if not mcp_runtime or not launcher_runtime:
        errors.append(f"{SOURCE}: missing Runtime dependency for MCP or Launcher")
    if dsh_launcher != versions["launcher"] or dsh_runtime != launcher_runtime:
        errors.append(
            f"{SOURCE}: DSH Bundle, Launcher and Runtime dependencies disagree"
        )

    draft = rows["workbuddy_draft"]
    if (
        _dependency(draft[2], "Launcher") != versions["launcher"]
        or _dependency(draft[2], "Runtime") != launcher_runtime
    ):
        errors.append(f"{SOURCE}: WorkBuddy draft and Launcher dependencies disagree")

    catalog_sha = SHA.findall(rows["catalog"][2])
    fallback_sha = SHA.findall(rows["fallback"][2])
    if len(catalog_sha) != 1 or len(fallback_sha) != 1:
        errors.append(
            f"{SOURCE}: Hermes Catalog entries must each record one immutable commit"
        )
        return errors

    runtime_doc = docs.get("qdrant-memory/references/runtime.md", "")
    release = re.search(
        r"The published `v"
        + re.escape(runtime)
        + r"` tag resolves to immutable source commit\s+\[`([0-9a-f]{40})`\]",
        runtime_doc,
    )
    if not release:
        errors.append(
            "qdrant-memory/references/runtime.md: missing published Runtime release commit"
        )
    elif versions["catalog"] == runtime and catalog_sha[0] != release.group(1):
        errors.append(
            f"{SOURCE}: Hermes Catalog commit differs from the published Runtime release"
        )

    expected_pins = {
        "runtime": runtime,
        "mcp": versions["mcp"],
        "dsh-bundle": versions["dsh"],
        "launcher": versions["launcher"],
    }
    for name, text in docs.items():
        for line_number, line in enumerate(text.splitlines(), 1):
            for pin in PIN.finditer(line):
                if pin.group("package"):
                    key = (
                        "mcp"
                        if pin.group("package") == "qdrant-memory-mcp"
                        else "runtime"
                    )
                    found = pin.group("version")
                else:
                    key = pin.group("npm")
                    found = pin.group("npm_version")
                if found == expected_pins[key]:
                    continue
                # The broken Bundle may be named in a warning, never in an install command.
                warning = (
                    key == "dsh-bundle"
                    and found == "0.2.0-rc.6"
                    and not re.search(
                        r"\b(?:dsh plugin|npm install|npm i|pnpm add)\b", line
                    )
                )
                if not warning:
                    errors.append(
                        f"{name}:{line_number}: install pin {pin.group(0)} differs from "
                        f"{expected_pins[key]} in {SOURCE}"
                    )
            for ref in re.findall(
                r"hermes plugins install\s+\S+\s+--ref\s+(\S+)", line
            ):
                allowed = {catalog_sha[0]}
                if release:
                    allowed.add(release.group(1))
                if ref not in allowed:
                    errors.append(
                        f"{name}:{line_number}: unexpected Hermes source commit {ref}"
                    )

    minimum = _dependency(rows["runtime"][2], "Hermes")
    require(
        "qdrant-memory/SKILL.md",
        runtime,
        minimum,
        versions["catalog"],
        catalog_sha[0],
        fallback_sha[0],
    )
    require("qdrant-memory/references/runtime.md", runtime, mcp_runtime)
    require("qdrant-memory/references/mcp.md", runtime, versions["mcp"], mcp_runtime)
    require(
        "qdrant-memory/references/dsh.md", versions["dsh"], dsh_launcher, dsh_runtime
    )
    require(
        "qdrant-memory/references/codex.md",
        versions["codex"],
        _dependency(rows["codex"][2], "Skill"),
        _dependency(rows["codex"][2], "Runtime"),
    )
    for name in (
        "qdrant-memory/references/workbuddy.md",
        "integrations/workbuddy/README.md",
    ):
        for key in ("workbuddy", "workbuddy_draft"):
            require(
                name,
                versions[key],
                _dependency(rows[key][2], "Launcher"),
                _dependency(rows[key][2], "Runtime"),
                _dependency(rows[key][2], "Skill"),
            )

    for name in ("qdrant-memory/SKILL.md", *README_SECTIONS):
        text = docs.get(name, "")
        if "hermes plugins install qdrant-memory" not in text:
            errors.append(
                f"{name}: missing official Hermes Plugin Catalog installation command"
            )

    for name in (
        "qdrant-memory/references/mcp.md",
        "qdrant-memory/references/runtime.md",
        "docs/qdrant-memory-compatibility.md",
    ):
        text = _normal(docs.get(name, ""))
        pattern = (
            r"MCP(?: distribution)?\s+"
            + re.escape(versions["mcp"])
            + r"(?:\s+distribution)?\s+(?:(?:still|independently)\s+)?pins Runtime\s+("
            + VERSION.pattern
            + r")"
        )
        found = re.findall(pattern, text)
        if not found or any(value != mcp_runtime for value in found):
            errors.append(
                f"{name}: MCP {versions['mcp']} must document its Runtime {mcp_runtime} dependency"
            )

    readme_rows: dict[str, list[list[str]]] = {}
    for name, heading in README_SECTIONS.items():
        section = _section(docs[name], heading)
        parsed = _table(section)
        readme_rows[name] = parsed
        if len(parsed) != 9:
            errors.append(f"{name}: expected nine rows under {heading}")
            continue
        expected = [
            None,
            runtime,
            versions["catalog"],
            versions["mcp"],
            versions["launcher"],
            versions["dsh"],
            versions["codex"],
            versions["workbuddy"],
            versions["workbuddy_draft"],
        ]
        for index, value in enumerate(expected):
            if value is not None and (
                len(parsed[index]) < 2 or parsed[index][1] != value
            ):
                errors.append(
                    f"{name}: distribution row {index + 1} must list version {value}"
                )
        for index, key in (
            (3, "mcp"),
            (4, "launcher"),
            (5, "dsh"),
            (6, "codex"),
            (7, "workbuddy"),
            (8, "workbuddy_draft"),
        ):
            expected_runtime = _dependency(rows[key][2], "Runtime")
            if (
                len(parsed[index]) < 3
                or _dependency(parsed[index][2], "Runtime") != expected_runtime
            ):
                errors.append(
                    f"{name}: distribution row {index + 1} must list Runtime {expected_runtime}"
                )

    english, chinese = docs["README.md"], docs["README_zh-CN.md"]
    en_versions, zh_versions = (
        set(VERSION.findall(english)),
        set(VERSION.findall(chinese)),
    )
    if en_versions != zh_versions:
        errors.append(
            "README.md and README_zh-CN.md: version sets differ; "
            f"English only {sorted(en_versions - zh_versions)}, Chinese only {sorted(zh_versions - en_versions)}"
        )
    en_rows = [[VERSION.findall(" | ".join(row)) for row in readme_rows["README.md"]]]
    zh_rows = [
        [VERSION.findall(" | ".join(row)) for row in readme_rows["README_zh-CN.md"]]
    ]
    if en_rows != zh_rows:
        errors.append(
            "README.md and README_zh-CN.md: distribution table versions differ"
        )
    if _code_blocks(english) != _code_blocks(chinese):
        errors.append(
            "README.md and README_zh-CN.md: installation or usage examples differ"
        )

    errors.extend(_check_publication(root, source, rows, docs, readme_rows))
    return errors


def _check_publication(
    root: Path,
    source: str,
    rows: dict[str, list[str]],
    docs: dict[str, str],
    readme_rows: dict[str, list[list[str]]],
) -> list[str]:
    """Check Skill release metadata and distinguish published artifacts from drafts."""
    errors: list[str] = []
    skill = _read(root, "qdrant-memory/SKILL.md")
    current_match = re.search(r'^\s+version:\s*["\']([^"\']+)["\']', skill, re.M)
    published_match = re.search(
        r"latest published Skills snapshot is\s+\[(skills-\d{8}\.\d+)\]\([^)]+\),\s+"
        r"commit\s+`[0-9a-f]{40}`,\s+containing Qdrant Memory\s+Skill\s+(\d+\.\d+\.\d+)",
        source,
    )
    if not current_match or not published_match:
        return [f"{SOURCE}: missing current or published Skill version metadata"]
    current = current_match.group(1)
    snapshot, published = published_match.groups()

    changelog = _read(root, "CHANGELOG.md")
    unreleased = _section(changelog, "## Unreleased")
    heading = f"### qdrant-memory {current}"
    if not re.search(r"^" + re.escape(heading) + r"\s*$", changelog, re.M):
        errors.append(f"CHANGELOG.md: missing entry for qdrant-memory {current}")
    published_section = re.search(
        r"^## " + re.escape(snapshot) + r"\b.*$", changelog, re.M
    )
    if not published_section:
        errors.append(f"CHANGELOG.md: missing published snapshot {snapshot}")
    elif f"### qdrant-memory {published}" not in _section(
        changelog, published_section.group(0)
    ):
        errors.append(
            f"CHANGELOG.md: {snapshot} must contain qdrant-memory {published}"
        )
    if f"### qdrant-memory {published}" in unreleased:
        errors.append(
            f"CHANGELOG.md: published qdrant-memory {published} is listed as unreleased"
        )
    if current != published and heading not in unreleased:
        errors.append(
            f"CHANGELOG.md: unpublished qdrant-memory {current} must be listed as unreleased"
        )

    for name in README_SECTIONS:
        parsed = readme_rows[name]
        if not parsed:
            continue
        first = " | ".join(parsed[0])
        if (
            len(parsed[0]) < 2
            or parsed[0][1] != current
            or snapshot not in first
            or not _contains(first, published)
        ):
            errors.append(
                f"{name}: Skill release metadata must distinguish current {current} and published {published} ({snapshot})"
            )
        if current != published:
            pending = (
                "not yet in a published" if name == "README.md" else "尚未包含在已发布"
            )
            if pending not in first:
                errors.append(
                    f"{name}: Skill {current} must be identified as unpublished"
                )
        if len(parsed) == 9:
            draft_text = " | ".join(parsed[8])
            draft_word = "Draft" if name == "README.md" else "草稿"
            if draft_word not in draft_text:
                errors.append(
                    f"{name}: WorkBuddy {rows['workbuddy_draft'][0]} must remain identified as a draft"
                )

    if not rows["workbuddy_draft"][1].lower().startswith("draft"):
        errors.append(f"{SOURCE}: WorkBuddy draft must remain identified as a draft")
    for key in ("runtime", "mcp", "launcher", "dsh", "workbuddy"):
        if not rows[key][1].lower().startswith(("published", "npm ")):
            errors.append(f"{SOURCE}: {ROWS[key]} must be identified as published")

    labels = {
        "runtime": r"(?:Runtime|Hermes plugin)",
        "mcp": r"(?:Python )?MCP(?: distribution)?",
        "launcher": r"(?:Managed )?Launcher",
        "dsh": r"(?:DSH )?Bundle",
        "workbuddy": r"(?:WorkBuddy )?[Cc]onnector",
    }
    for name, text in docs.items():
        normalized = _normal(text)
        for key, label in labels.items():
            version = rows[key][0]
            aliases = [version]
            if "-rc." in version:
                aliases.append("rc." + version.split("-rc.")[1])
            for alias in aliases:
                subject = label + r"\s+`?" + re.escape(alias) + r"`?"
                stale = re.compile(
                    subject + r"(?:\s+(?:is|remains)\s+(?:still\s+)?(?:an?\s+)?"
                    r"(?:unpublished(?:\s+candidate)?|candidate|pending publication|not yet published)"
                    r"|\s+(?:candidate|pending publication)"
                    r"|\s*(?:尚未发布|未发布|待发布|候选版))",
                    re.I,
                )
                if stale.search(normalized):
                    errors.append(
                        f"{name}: published {ROWS[key]} {version} is described as unpublished or candidate"
                    )
                    break
    return errors
