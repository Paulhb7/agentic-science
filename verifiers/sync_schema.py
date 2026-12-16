#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Write the domain blocks from domains/*.yml into schema/finding.schema.json.

    uv run verifiers/sync_schema.py           # update the file
    uv run verifiers/sync_schema.py --check   # exit 1 if the file is out of date

Run it after adding a domain; the tests and the site workflow check it too.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.domain_blocks import with_domain_blocks  # noqa: E402
from common.load import CODE_ROOT, load_domains  # noqa: E402

SCHEMA = CODE_ROOT / "schema" / "finding.schema.json"


def render() -> tuple[str, str]:
    current = SCHEMA.read_text(encoding="utf-8")
    synced = with_domain_blocks(json.loads(current), load_domains())
    return current, json.dumps(synced, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="only report whether the file is up to date")
    args = parser.parse_args(argv)
    current, wanted = render()
    if current == wanted:
        print("schema/finding.schema.json is up to date with domains/.")
        return 0
    if args.check:
        print("schema/finding.schema.json is out of date: run uv run verifiers/sync_schema.py", file=sys.stderr)
        return 1
    SCHEMA.write_text(wanted, encoding="utf-8")
    print("Updated schema/finding.schema.json from domains/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
