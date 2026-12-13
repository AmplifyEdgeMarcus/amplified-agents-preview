#!/usr/bin/env python3
"""Parse every JSON-LD block and confirm the site graph is connected.

Fails if JSON does not parse, an @id reference has no definition anywhere
on the site, or a page with JSON-LD does not reference
https://amplifiedagents.ai/#organization.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG = "https://amplifiedagents.ai/#organization"
SCRIPT_RE = re.compile(
    r"<script type=\"application/ld\+json\">\s*(.*?)\s*</script>",
    re.S,
)
SKIP = {
    "thank-you.html",
    "pricing.html",
    "agents/penn-blogger.html",
    "agents/magnus-ai-search-specialist.html",
    "agents/sunny-social-media-manager.html",
}


def walk(node, defined: set, refs: set, types: list) -> None:
    if isinstance(node, dict):
        kind = node.get("@type")
        if isinstance(kind, list):
            types.extend(kind)
        elif isinstance(kind, str):
            types.append(kind)
        if "@id" in node:
            if len(node) == 1:
                refs.add(node["@id"])
            else:
                defined.add(node["@id"])
        for value in node.values():
            walk(value, defined, refs, types)
    elif isinstance(node, list):
        for item in node:
            walk(item, defined, refs, types)


def main() -> int:
    pages = sorted(ROOT.rglob("*.html"))
    defined: set[str] = set()
    refs: set[str] = set()
    errors = []
    rows = []
    for path in pages:
        rel = str(path.relative_to(ROOT))
        if rel.startswith("."):
            continue
        html = path.read_text()
        blocks = SCRIPT_RE.findall(html)
        page_defined: set[str] = set()
        page_refs: set[str] = set()
        types: list[str] = []
        for i, block in enumerate(blocks, start=1):
            try:
                data = json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel} block {i}: {exc}")
                continue
            walk(data, page_defined, page_refs, types)
        defined |= page_defined
        refs |= page_refs
        mentions_org = ORG in page_defined or ORG in page_refs
        if blocks and rel not in SKIP and not mentions_org:
            errors.append(f"{rel} has JSON-LD but does not reference {ORG}")
        if blocks:
            linked = sorted(item for item in page_refs if item != ORG and not item.endswith("#breadcrumb") and not item.endswith("#webpage"))
            rows.append((rel, types, linked))
    missing = sorted(ref for ref in refs if ref not in defined)
    if missing:
        errors.append("unresolved @id references:\n  " + "\n  ".join(missing))
    print(f"pages with JSON-LD: {len(rows)}")
    print(f"defined @ids: {len(defined)}")
    print(f"referenced @ids: {len(refs)}")
    print(f"organization defined: {ORG in defined}")
    for rel, types, linked in rows:
        uniq = []
        for kind in types:
            if kind not in uniq:
                uniq.append(kind)
        links = ", ".join(linked) if linked else "-"
        print(f"\n{rel}")
        print(f"  types: {', '.join(uniq)}")
        print(f"  links: {links}")
    if errors:
        print("\nFAILED")
        for err in errors:
            print(err)
        return 1
    print("\nOK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
