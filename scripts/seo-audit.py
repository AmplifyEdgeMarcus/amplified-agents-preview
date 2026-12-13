#!/usr/bin/env python3
"""Check every HTML page for title length, description length, one h1, and heading skips."""

from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE_MAX = 60
DESC_MAX = 154  # under 155 characters


def strip_tags(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", unescape(text)).strip()


def visible_html(html: str) -> str:
    html = re.sub(r"<script\b[^>]*>.*?</script>", " ", html, flags=re.I | re.S)
    html = re.sub(r"<style\b[^>]*>.*?</style>", " ", html, flags=re.I | re.S)
    return html


def audit(path: Path) -> list[str]:
    raw = path.read_text()
    issues = []
    title_m = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
    if not title_m:
        issues.append("missing title")
        title = ""
    else:
        title = strip_tags(title_m.group(1))
        if len(title) > TITLE_MAX:
            issues.append(f"title is {len(title)} characters (max {TITLE_MAX}): {title}")
        if not title:
            issues.append("empty title")
    desc_m = re.search(r'<meta name="description" content="([^"]*)"', raw, re.I)
    if not desc_m:
        issues.append("missing meta description")
        desc = ""
    else:
        desc = unescape(desc_m.group(1))
        if len(desc) > DESC_MAX:
            issues.append(f"description is {len(desc)} characters (max {DESC_MAX})")
        if not desc:
            issues.append("empty description")
    for prop, expected in (
        ("og:title", title),
        ("og:description", desc),
    ):
        found = re.search(rf'<meta property="{prop}" content="([^"]*)"', raw)
        if title and desc:
            if not found:
                issues.append(f"missing {prop}")
            elif unescape(found.group(1)) != expected:
                issues.append(f"{prop} does not match the page title or description")
    for name in ("twitter:title", "twitter:description"):
        found = re.search(rf'<meta name="{name}" content="([^"]*)"', raw)
        expected = title if name.endswith("title") else desc
        if title and desc:
            if not found:
                issues.append(f"missing {name}")
            elif unescape(found.group(1)) != expected:
                issues.append(f"{name} does not match the page title or description")
    body = visible_html(raw)
    headings = []
    for match in re.finditer(r"<h([1-6])\b[^>]*>(.*?)</h\1>", body, re.I | re.S):
        headings.append((int(match.group(1)), strip_tags(match.group(2))[:80]))
    h1s = [text for level, text in headings if level == 1]
    if len(h1s) != 1:
        issues.append(f"h1 count is {len(h1s)} (need exactly 1)")
    prev = 0
    for level, text in headings:
        if prev and level > prev + 1:
            issues.append(f"heading skip from h{prev} to h{level}: {text}")
        prev = level
    return issues


def main() -> int:
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    titles = {}
    descs = {}
    failed = 0
    for path in pages:
        rel = str(path.relative_to(ROOT))
        issues = audit(path)
        raw = path.read_text()
        title_m = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
        desc_m = re.search(r'<meta name="description" content="([^"]*)"', raw, re.I)
        if title_m:
            title = strip_tags(title_m.group(1))
            if title in titles:
                issues.append(f"title duplicates {titles[title]}")
            else:
                titles[title] = rel
        if desc_m:
            desc = unescape(desc_m.group(1))
            if desc in descs:
                issues.append(f"description duplicates {descs[desc]}")
            else:
                descs[desc] = rel
        if issues:
            failed += 1
            print(f"{rel}")
            for issue in issues:
                print(f"  - {issue}")
    print(f"\npages: {len(pages)}")
    print(f"pages with issues: {failed}")
    if failed:
        print("FAILED")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
