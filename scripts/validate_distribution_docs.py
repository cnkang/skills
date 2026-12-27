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
}
DRAFT = "WorkBuddy connector draft"
READMES = ("README.md", "README_zh-CN.md")
VERSION = re.compile(r"(?<![\w.])\d+\.\d+\.\d+(?:-rc\.\d+)?")
SHA = re.compile(r"\b[0-9a-f]{40}\b")
PIN = re.compile(
    r"(?:hermes-plugin-qdrant-memory(?:\[[^\]\s]+\])?==|qdrant-memory-mcp==|"
    r"@cnkang/qdrant-memory-(?:dsh-bundle|launcher)@)"
    r"(?P<version>\d+\.\d+\.\d+(?:-rc\.\d+)?)"
)


def _contains(text: str, value: str) -> bool:
    """Return whether text contains a complete version or identifier."""
    return bool(
        value
        and re.search(r"(?<![\w.])" + re.escape(value) + r"(?![\w]|\.\d|-rc\.)", text)
    )


def _dependency(text: str, name: str) -> str:
    """Extract a named dependency version from a distribution description."""
    match = re.search(re.escape(name) + r"\s+(" + VERSION.pattern + r")", text)
    return match.group(1) if match else ""


def _section(text: str, heading: str) -> str:
    """Extract a second-level changelog section."""
    match = re.search(
        r"^" + re.escape(heading) + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S
    )
    return match.group(1) if match else ""


def check_distribution_docs(root: Path) -> list[str]:
    """Validate installation guidance and bilingual release documentation offline."""
    required = [SOURCE, "CHANGELOG.md", "qdrant-memory/SKILL.md", *READMES]
    missing = [
        f"{name}: missing distribution documentation"
        for name in required
        if not (root / name).is_file()
    ]
    if missing:
        return missing

    source = (root / SOURCE).read_text(encoding="utf-8")
    table = {}
    for line in source.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 4:
            table[cells[0]] = cells[1:]
    errors = [
        f"{SOURCE}: missing distribution row {label}"
        for label in ROWS.values()
        if label not in table
    ]
    if errors:
        return errors
    rows = {key: table[label] for key, label in ROWS.items()}
    versions = {key: row[0] for key, row in rows.items()}
    runtime = versions["runtime"]

    names = [
        *READMES,
        "qdrant-memory/SKILL.md",
        "docs/qdrant-memory-compatibility.md",
        "integrations/workbuddy/README.md",
    ]
    names.extend(
        path.relative_to(root).as_posix()
        for path in sorted((root / "qdrant-memory/references").glob("*.md"))
    )
    docs = {
        name: (root / name).read_text(encoding="utf-8")
        for name in names
        if (root / name).is_file()
    }
    runtime_name = "qdrant-memory/references/runtime.md"
    if runtime_name in docs:
        historical = _section(docs[runtime_name], "## Private compatibility baseline")
        if historical:
            docs[runtime_name] = docs[runtime_name].replace(historical, "", 1)

    def require(name: str, *values: str) -> None:
        """Report a missing document or required values in that document."""
        text = docs.get(name)
        if text is None:
            errors.append(f"{name}: missing distribution documentation")
            return
        for value in values:
            if not _contains(text, value):
                errors.append(
                    f"{name}: expected {value or 'missing source value'} from {SOURCE}"
                )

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

    draft = table.get(DRAFT)
    if draft and (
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
    if versions["catalog"] == runtime:
        runtime_shas = SHA.findall(docs.get(runtime_name, ""))
        if catalog_sha[0] not in runtime_shas:
            errors.append(
                f"{runtime_name}: missing published Runtime release commit {catalog_sha[0]}"
            )

    expected_pins = {
        "hermes-plugin-qdrant-memory": runtime,
        "qdrant-memory-mcp": versions["mcp"],
        "@cnkang/qdrant-memory-dsh-bundle": versions["dsh"],
        "@cnkang/qdrant-memory-launcher": versions["launcher"],
    }
    for name, text in docs.items():
        for line_number, line in enumerate(text.splitlines(), 1):
            for pin in PIN.finditer(line):
                token = pin.group(0)
                key = re.split(r"==|\[", token, maxsplit=1)[0]
                if token.startswith("@"):
                    key = token.rsplit("@", 1)[0]
                found = pin.group("version")
                if found == expected_pins[key]:
                    continue
                # The broken Bundle may be named in a warning, never in an install command.
                warning = (
                    key == "@cnkang/qdrant-memory-dsh-bundle"
                    and found == "0.2.0-rc.6"
                    and not re.search(
                        r"\b(?:dsh plugin|npm install|npm i|pnpm add)\b", line
                    )
                )
                if not warning:
                    errors.append(
                        f"{name}:{line_number}: install pin {token} differs from "
                        f"{expected_pins[key]} in {SOURCE}"
                    )
            for ref in re.findall(
                r"hermes plugins install\s+\S+\s+--ref\s+(\S+)", line
            ):
                if ref != catalog_sha[0]:
                    errors.append(
                        f"{name}:{line_number}: unexpected Hermes source commit {ref}"
                    )

    require(
        "qdrant-memory/SKILL.md",
        runtime,
        _dependency(rows["runtime"][2], "Hermes"),
        versions["catalog"],
        catalog_sha[0],
        fallback_sha[0],
    )
    require(runtime_name, runtime, mcp_runtime)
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
        for entry in [rows["workbuddy"]] + ([draft] if draft else []):
            require(
                name,
                entry[0],
                _dependency(entry[2], "Launcher"),
                _dependency(entry[2], "Runtime"),
                _dependency(entry[2], "Skill"),
            )

    for name in ("qdrant-memory/SKILL.md", *READMES):
        if "hermes plugins install qdrant-memory" not in docs[name]:
            errors.append(
                f"{name}: missing official Hermes Plugin Catalog installation command"
            )

    for name in (
        "qdrant-memory/references/mcp.md",
        runtime_name,
        "docs/qdrant-memory-compatibility.md",
    ):
        require(name, versions["mcp"], mcp_runtime)
        text = " ".join(docs.get(name, "").split())
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            if re.search(r"\bMCP\s+" + re.escape(versions["mcp"]) + r"\b", sentence):
                match = re.search(
                    r"\bpins\s+Runtime\s+(" + VERSION.pattern + r")", sentence
                )
                if match and match.group(1) != mcp_runtime:
                    errors.append(
                        f"{name}: MCP {versions['mcp']} must document its Runtime "
                        f"{mcp_runtime} dependency"
                    )

    for name in READMES:
        require(
            name,
            *(
                versions[key]
                for key in (
                    "runtime",
                    "catalog",
                    "mcp",
                    "launcher",
                    "dsh",
                    "codex",
                    "workbuddy",
                )
            ),
            mcp_runtime,
        )

    english, chinese = (docs[name] for name in READMES)
    en_versions, zh_versions = (
        set(VERSION.findall(english)),
        set(VERSION.findall(chinese)),
    )
    if en_versions != zh_versions:
        errors.append(
            "README.md and README_zh-CN.md: version sets differ; "
            f"English only {sorted(en_versions - zh_versions)}, "
            f"Chinese only {sorted(zh_versions - en_versions)}"
        )
    if {p.group(0) for p in PIN.finditer(english)} != {
        p.group(0) for p in PIN.finditer(chinese)
    }:
        errors.append("README.md and README_zh-CN.md: installation pins differ")

    skill = docs["qdrant-memory/SKILL.md"]
    current_match = re.search(r'^\s+version:\s*["\']([^"\']+)["\']', skill, re.M)
    snapshots = sorted(set(re.findall(r"skills-\d{8}\.\d+", source)))
    if not current_match or not snapshots:
        errors.append(f"{SOURCE}: missing current or published Skill version metadata")
        return errors
    current = current_match.group(1)
    snapshot = snapshots[-1]
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = _section(changelog, "## Unreleased")
    published_section = _section(changelog, f"## {snapshot}")
    published_match = re.search(
        r"^### qdrant-memory (\d+\.\d+\.\d+)\s*$", published_section, re.M
    )
    heading = f"### qdrant-memory {current}"
    if heading not in changelog.splitlines():
        errors.append(f"CHANGELOG.md: missing entry for qdrant-memory {current}")
    if not published_match:
        errors.append(
            f"CHANGELOG.md: missing published snapshot {snapshot} or its Skill entry"
        )
    else:
        published = published_match.group(1)
        if f"### qdrant-memory {published}" in unreleased.splitlines():
            errors.append(
                f"CHANGELOG.md: published qdrant-memory {published} is listed as unreleased"
            )
        if current != published and heading not in unreleased.splitlines():
            errors.append(
                f"CHANGELOG.md: unpublished qdrant-memory {current} must be listed as unreleased"
            )
        for name in READMES:
            require(name, current, snapshot, published)
            if current != published:
                text = docs[name]
                pending = (
                    r"not yet|unpublished|unreleased|pending"
                    if name == "README.md"
                    else r"尚未|未发布|待发布"
                )
                if not re.search(pending, text, re.I):
                    errors.append(
                        f"{name}: Skill {current} must be identified as unpublished"
                    )

    if draft:
        if not draft[1].lower().startswith("draft"):
            errors.append(
                f"{SOURCE}: WorkBuddy draft must remain identified as a draft"
            )
        for name, word in zip(READMES, ("draft", "草稿")):
            lines = [
                line for line in docs[name].splitlines() if _contains(line, draft[0])
            ]
            if not any(word in line.lower() for line in lines):
                errors.append(
                    f"{name}: WorkBuddy {draft[0]} must remain identified as a draft"
                )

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
        normalized = " ".join(text.split())
        for key, label in labels.items():
            version = versions[key]
            aliases = [version]
            if "-rc." in version:
                aliases.append("rc." + version.split("-rc.")[1])
            subject = label + r"\s+`?(?:" + "|".join(map(re.escape, aliases)) + r")`?"
            stale = (
                subject + r"(?:\s+(?:is|remains)\s+(?:still\s+)?(?:an?\s+)?"
                r"(?:unpublished(?:\s+candidate)?|candidate|pending publication|not yet published)"
                r"|\s+(?:candidate|pending publication)"
                r"|\s*(?:尚未发布|未发布|待发布|草稿|候选版))"
            )
            if re.search(stale, normalized, re.I):
                errors.append(
                    f"{name}: published {ROWS[key]} {version} is described as unpublished or candidate"
                )
    return errors
