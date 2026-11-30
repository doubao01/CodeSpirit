#!/usr/bin/env python3
"""Align the VSIX template package version and VSIX manifest with a release version."""

import re
import sys
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
TEMPLATE_CSPROJ = (
    ROOT
    / "ProjectTemplates"
    / "CodeSpirit.LibraryManagement"
    / "CodeSpirit.LibraryManagement.csproj"
)
MANIFEST = ROOT / "source.extension.vsixmanifest"

CSPROJ_PATTERN = re.compile(
    r'(<CodeSpiritVersion Condition="\'\$\(CodeSpiritVersion\)\' == \'\'">)'
    r"([^<]+)"
    r"(</CodeSpiritVersion>)"
)
MANIFEST_PATTERN = re.compile(
    r'(<Identity\b[^>]*?\bVersion=")([^"]*)(")'
)
VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?")

VSIX_NAMESPACE = "{http://schemas.microsoft.com/developer/vsx-schema/2011}"


def fail(message):
    print(f"version alignment failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    if len(sys.argv) != 2:
        fail("usage: align-release-version.py <version>")

    version = sys.argv[1].strip()
    version = version[1:] if version.startswith("v") else version
    if not VERSION_PATTERN.fullmatch(version):
        fail(f"invalid version: {version}")

    content = TEMPLATE_CSPROJ.read_text(encoding="utf-8")
    updated, count = CSPROJ_PATTERN.subn(
        lambda match: match.group(1) + version + match.group(3), content
    )
    if count != 1:
        fail(f"expected one CodeSpiritVersion default in {TEMPLATE_CSPROJ}, found {count}")
    if updated != content:
        TEMPLATE_CSPROJ.write_text(updated, encoding="utf-8")

    manifest = MANIFEST.read_text(encoding="utf-8")
    updated, count = MANIFEST_PATTERN.subn(
        lambda match: match.group(1) + version + match.group(3), manifest, count=1
    )
    if count != 1:
        fail(f"expected one Identity Version in {MANIFEST}, found {count}")
    if updated != manifest:
        MANIFEST.write_text(updated, encoding="utf-8")

    identity = ElementTree.fromstring(MANIFEST.read_text(encoding="utf-8")).find(
        f"{VSIX_NAMESPACE}Metadata/{VSIX_NAMESPACE}Identity"
    )
    if identity is None or identity.get("Version") != version:
        fail(f"manifest identity version did not update to {version}")

    print(f"Template CodeSpiritVersion: {version}")
    print(f"VSIX manifest version: {identity.get('Version')}")


if __name__ == "__main__":
    main()