#!/usr/bin/env python3
"""Offline check of internal links, asset references, and anchors in HTML files."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SKIP_SCHEMES = ("http", "https", "mailto", "tel", "javascript", "data")
LINK_ATTRS = {
    "a": ("href",),
    "link": ("href",),
    "img": ("src",),
    "script": ("src",),
    "source": ("src",),
    "use": ("href", "xlink:href"),
}
IGNORE_DIRS = {".git", ".github", ".claude"}


class HtmlCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.refs: list[tuple[int, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        element_id = attr_map.get("id")
        if element_id:
            self.ids.add(element_id)
        if tag == "a" and attr_map.get("name"):
            self.ids.add(attr_map["name"])
        for attr in LINK_ATTRS.get(tag, ()):
            value = attr_map.get(attr)
            if value is not None:
                self.refs.append((self.getpos()[0], value.strip()))


def iter_html_files(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*.html")):
        if any(part in IGNORE_DIRS for part in path.relative_to(root).parts):
            continue
        files.append(path)
    return files


def resolve_target(root: Path, source: Path, raw_path: str) -> Path | None:
    if not raw_path:
        return source
    decoded = unquote(raw_path)
    if decoded.startswith("/"):
        candidate = (root / decoded.lstrip("/")).resolve()
    else:
        candidate = (source.parent / decoded).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def check_site(root: Path) -> tuple[int, int, list[str]]:
    root = root.resolve()
    html_files = iter_html_files(root)
    ids_by_file: dict[Path, set[str]] = {}
    refs_by_file: dict[Path, list[tuple[int, str]]] = {}

    for path in html_files:
        parser = HtmlCollector()
        parser.feed(path.read_text(encoding="utf-8"))
        ids_by_file[path] = parser.ids
        refs_by_file[path] = parser.refs

    errors: list[str] = []
    checked = 0

    for source, refs in refs_by_file.items():
        rel_source = source.relative_to(root)
        for line, raw_ref in refs:
            if not raw_ref or raw_ref == "#" or raw_ref.startswith("//"):
                continue
            parsed = urlsplit(raw_ref)
            if parsed.scheme.lower() in SKIP_SCHEMES:
                continue

            checked += 1
            target = resolve_target(root, source, parsed.path)
            if target is None:
                errors.append(f"{rel_source}:{line}: {raw_ref} (outside repository root)")
                continue
            if not target.is_file():
                errors.append(f"{rel_source}:{line}: {raw_ref} (missing file)")
                continue
            if parsed.fragment:
                fragment = unquote(parsed.fragment)
                if target not in ids_by_file:
                    errors.append(f"{rel_source}:{line}: {raw_ref} (anchor on non-HTML target)")
                elif fragment not in ids_by_file[target]:
                    errors.append(f"{rel_source}:{line}: {raw_ref} (missing anchor #{fragment})")

    return len(html_files), checked, errors


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    file_count, ref_count, errors = check_site(root)
    if errors:
        for err in errors:
            print(f"FAIL {err}", file=sys.stderr)
        print(f"Found {len(errors)} broken internal link(s) across {file_count} HTML files.", file=sys.stderr)
        return 1
    print(f"OK: checked {ref_count} internal links/anchors across {file_count} HTML files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
