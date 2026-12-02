#!/usr/bin/env python3
"""Local quality checks for the Birthday Wishes GitHub Pages project.

Run from the project folder with: python check_site.py
Python is used only for local checks; GitHub Pages serves the HTML, CSS and
JavaScript directly and does not execute Python.
"""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "index.html"

class PageCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicate_ids = set()
        self.scripts = 0
        self.styles = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)
        if tag == "script":
            self.scripts += 1
        if tag == "style":
            self.styles += 1

def main():
    if not PAGE.exists():
        print("ERROR: index.html was not found.")
        return 1

    source = PAGE.read_text(encoding="utf-8")
    parser = PageCheck()
    parser.feed(source)

    required_ids = {
        "lock", "pass", "unlock", "letter", "envelopeScene",
        "interactiveEnvelope", "envelopeTypedText", "letterCard",
        "letterNext", "photoGrid"
    }
    missing = sorted(required_ids - parser.ids)
    checks = {
        "Birthday page exists": True,
        "Interactive 3D envelope markup": "env-flap" in source and "env-paper" in source,
        "Envelope click and keyboard support": 'addEventListener("click",openBirthdayEnvelope)' in source and 'addEventListener("keydown"' in source,
        "Letter typing logic": "function openBirthdayEnvelope()" in source and "SETTINGS.typingSpeed" in source,
        "Reduced-motion support": "prefers-reduced-motion:reduce" in source,
        "No duplicate HTML IDs": not parser.duplicate_ids,
        "Required page elements": not missing,
    }

    for label, passed in checks.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {label}")

    if missing:
        print("Missing IDs:", ", ".join(missing))
    if parser.duplicate_ids:
        print("Duplicate IDs:", ", ".join(sorted(parser.duplicate_ids)))

    failed = [name for name, passed in checks.items() if not passed]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed.")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
