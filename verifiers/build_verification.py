#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Check every finding and write site/src/data/verification.json for the site build.

    uv run verifiers/build_verification.py [--out site/src/data/verification.json]

Output: {"<id>": {"ok", "proved", "needs_review", "checks": [...], "checked_at"}}. proved is true only for
a formal proof checked by a domain verifier. The review state is not here: the site computes it
from followups/.
The prior-art search is off by default (it ran on the pull request); domain verifiers run.
A finding with hard failures on main is listed with ok: false.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.load import CODE_ROOT, entry_files, load_domains  # noqa: E402
from common.report import summary_line  # noqa: E402
from common.runner import check_file  # noqa: E402


def build(root: Path, network: bool = False, run_domain: bool = True) -> dict:
    domains = load_domains()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    out = {}
    for path in entry_files(root, "finding"):
        r = check_file(path, root, network=network, run_domain=run_domain, domains=domains)
        key = r.id if isinstance(r.id, str) else path.stem
        out[key] = {
            "ok": r.ok,
            "proved": r.proved,
            "needs_review": r.needs_review,
            "checks": [{"name": c.name, "ok": c.ok, "severity": c.severity, "message": c.message} for c in r.checks],
            "checked_at": now,
        }
        print(f"{path.relative_to(root).as_posix()}: {summary_line(r)}{' (formal proof checked)' if r.proved else ''}", file=sys.stderr)
    return dict(sorted(out.items()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=CODE_ROOT, help="registry root (default: repository root)")
    parser.add_argument("--out", type=Path, default=CODE_ROOT / "site" / "src" / "data" / "verification.json")
    parser.add_argument("--prior-art", action="store_true", help="also run the online prior-art search")
    parser.add_argument("--no-domain", action="store_true", help="skip domain verifiers")
    parser.add_argument("--strict", action="store_true", help="exit 1 if any finding has a hard failure")
    args = parser.parse_args(argv)

    data = build(args.root.resolve(), network=args.prior_art, run_domain=not args.no_domain)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    failing = sorted(k for k, v in data.items() if not v["ok"])
    print(f"Wrote {len(data)} finding(s) to {args.out}" + (f"; with hard failures: {', '.join(failing)}" if failing else ""),
          file=sys.stderr)
    return 1 if args.strict and failing else 0


if __name__ == "__main__":
    sys.exit(main())
