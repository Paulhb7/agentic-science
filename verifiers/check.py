#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Check NAME entries: findings, follow-ups, challenges and datasets/<domain>.yml catalogues.

    uv run verifiers/check.py findings/astronomy/<id>.md
    uv run verifiers/check.py findings/astronomy/<id>.md --json

Runs the schema, the common checks and the domain verifier, and prints a report. These checks
cover the file, not the science: people review findings in follow-ups. Exit code 0 when there is no hard failure, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.report import to_text  # noqa: E402
from common.runner import check_file  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check NAME findings, follow-ups and challenges.")
    parser.add_argument("paths", nargs="+", type=Path, help="entry Markdown file(s) or datasets/<domain>.yml")
    parser.add_argument("--json", action="store_true", help="machine-readable output (object, or array for several files)")
    parser.add_argument("--offline", action="store_true", help="skip the prior-art search (no network)")
    parser.add_argument("--no-domain", action="store_true", help="skip the domain verifier")
    parser.add_argument("--new", action="store_true", help="the entry is newly submitted (status must be candidate)")
    parser.add_argument("--base-ref", help="git ref on which follow-up parents must exist, e.g. origin/main")
    parser.add_argument("--root", type=Path, help="registry root (default: found from the file path)")
    parser.add_argument("--quiet", action="store_true", help="text output: only show checks that did not pass")
    args = parser.parse_args(argv)

    results = [
        check_file(p, args.root, network=not args.offline, run_domain=not args.no_domain,
                   is_new=args.new, base_ref=args.base_ref)
        for p in args.paths
    ]
    if args.json:
        data = [r.to_dict() for r in results]
        print(json.dumps(data[0] if len(data) == 1 else data, indent=2))
    else:
        print("\n\n".join(to_text(r, verbose=not args.quiet) for r in results))
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
