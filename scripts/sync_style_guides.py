#!/usr/bin/env python3
"""Keep the plugin skill reference copies in sync with style-guides/ (the source of truth).

Usage:
    scripts/sync_style_guides.py          write style-guides/ into the plugins
    scripts/sync_style_guides.py --check  report drift and exit 1 if any (no writes)

Relative links between style guides (e.g. ./javascript.md#13-testing) are rewritten
to point at the sibling plugin copy when both live in the same plugin, so links still
resolve when the plugin is installed remotely. Links to guides in other plugins are
left as they are.
"""

import argparse
import difflib
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# source (in style-guides/) -> destination copy. Add a line when adding a guide or skill.
MAPPINGS = {
    "docker.md": "plugins/docker/skills/docker-style-guide/references/docker-style-guide.md",
    "github-actions.md": "plugins/github-actions/skills/github-actions-style-guide/references/github-actions-style-guide.md",
    "javascript.md": "plugins/javascript/skills/javascript-style-guide/references/javascript-style-guide.md",
    "javascript-review.md": "plugins/javascript/skills/javascript-review-standards/references/javascript-review-standards.md",
    "javascript-testing.md": "plugins/javascript/skills/javascript-testing-standards/references/javascript-testing-standards.md",
    "python.md": "plugins/python/skills/python-style-guide/references/python-style-guide.md",
}

LINK = re.compile(r"\]\(\./([\w-]+\.md)((?:#[^)]*)?)\)")


def plugin_of(dest: str) -> str:
    return dest.split("/")[1]


def render(source: str) -> str:
    dest = MAPPINGS[source]
    text = (REPO / "style-guides" / source).read_text()

    def rewrite(match: re.Match) -> str:
        target, anchor = match.groups()
        target_dest = MAPPINGS.get(target)
        if target_dest is None or plugin_of(target_dest) != plugin_of(dest):
            return match.group(0)
        rel = os.path.relpath(REPO / target_dest, (REPO / dest).parent)
        return f"]({rel}{anchor})"

    return LINK.sub(rewrite, text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()

    status = 0

    for guide in sorted((REPO / "style-guides").glob("*.md")):
        if guide.name not in MAPPINGS:
            print(f"Error: style-guides/{guide.name} has no entry in MAPPINGS", file=sys.stderr)
            status = 1

    for source, dest in MAPPINGS.items():
        if not (REPO / "style-guides" / source).is_file():
            print(f"Error: missing source style-guides/{source}", file=sys.stderr)
            status = 1
            continue

        expected = render(source)
        path = REPO / dest
        current = path.read_text() if path.is_file() else None

        if current == expected:
            print(f"OK:      {dest}")
        elif args.check:
            print(f"::error file={dest}::Out of sync with style-guides/{source}. Run scripts/sync_style_guides.py")
            diff = difflib.unified_diff((current or "").splitlines(), expected.splitlines(), "current", "expected", lineterm="")
            print("\n".join(diff))
            status = 1
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected)
            print(f"Updated: {dest}")

    return status


if __name__ == "__main__":
    sys.exit(main())
