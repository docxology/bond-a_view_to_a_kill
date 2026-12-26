#!/usr/bin/env python3
"""Refresh tracked docs/manuscript/hydrated/ copies from output/manuscript/.

The tokenized numbered sections remain canonical for the rendering pipeline.
This script copies the rendered sections listed in docs/manuscript/config.yaml
and rewrites figure links for the hydrated snapshot's depth in docs/.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "docs" / "manuscript" / "config.yaml"
RENDERED = ROOT / "output" / "manuscript"
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def main() -> int:
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    files = config.get("files") or []
    hydrated = [f for f in files if isinstance(f, str) and f.startswith("hydrated/")]
    if not hydrated:
        print("config.yaml has no hydrated/ entries", file=sys.stderr)
        return 2
    missing = []
    for rel in hydrated:
        name = rel.removeprefix("hydrated/")
        source = RENDERED / name
        if not source.is_file():
            missing.append(str(source))
            continue
        text = source.read_text(encoding="utf-8")
        text = text.replace("](../figures/", "](../../../output/figures/")
        if PLACEHOLDER.search(text):
            print(f"unresolved placeholder in {source}", file=sys.stderr)
            return 1
        target = ROOT / "docs" / "manuscript" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print(f"refreshed {rel}")
    if missing:
        print("render the manuscript first; missing: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
