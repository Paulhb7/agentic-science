#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Pull-request policy and entry checks, used by .github/workflows/validate.yml.

    uv run verifiers/pr_policy.py --base <sha> --head <sha> [--open-prs N] [--summary-out f.md] [--json-out f.json]

Policy (SPEC "Policy (CI)"): one entry (finding, follow-up or challenge, plus its assets) per
pull request (datasets/<domain>.yml catalogue edits may accompany it); submissions contain
nothing else; no deletions or renames under findings/, followups/, challenges/ or datasets/;
at most 5 open pull requests per author. Then every changed entry
is checked with the same code as check.py. Exit code 1 on any hard failure.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.load import CODE_ROOT  # noqa: E402
from common.report import to_markdown  # noqa: E402
from common.runner import check_file  # noqa: E402

MAX_OPEN_PRS = 5
ENTRY_TOPS = {"findings": "finding", "followups": "follow-up", "challenges": "challenge"}
COMMENT_MARKER = "<!-- NAME-validate -->"


@dataclass(frozen=True)
class Unit:
    """One submitted entry: its Markdown path and kind."""
    kind: str
    md: str


def classify(path: str) -> Unit | None:
    """Map a changed path to the entry it belongs to (None for code, docs, site...)."""
    parts = path.split("/")
    if len(parts) == 2 and parts[0] == "datasets" and parts[1].endswith((".yml", ".yaml")):
        return Unit("datasets", path)
    if len(parts) < 3 or parts[0] not in ENTRY_TOPS:
        return None
    group, name = parts[1], parts[2]
    stem = name[:-3] if len(parts) == 3 and name.endswith(".md") else name
    return Unit(ENTRY_TOPS[parts[0]], f"{parts[0]}/{group}/{stem}.md")


def evaluate_policy(changes: list[tuple[str, str]], open_prs: int | None) -> tuple[list[str], list[str], set[Unit], set[str]]:
    """Return (errors, notes, entries, added markdown paths) for a list of (git status, path)."""
    errors, notes = [], []
    units: set[Unit] = set()
    added: set[str] = set()
    other: list[str] = []
    for status, path in changes:
        unit = classify(path)
        if unit is None:
            other.append(path)
            continue
        if status.startswith("D"):
            errors.append(f"`{path}` is deleted. Entries are never deleted: set `status: withdrawn` with a "
                          f"`withdrawn_reason` instead (challenges: `status: closed`; datasets: edit the file).")
            continue
        units.add(unit)
        if status.startswith("A") and path == unit.md:
            added.add(path)
    entries = {u for u in units if u.kind != "datasets"}  # catalogue edits may accompany one entry
    if len(entries) > 1:
        listed = ", ".join(f"`{u.md}`" for u in sorted(entries, key=lambda u: u.md))
        errors.append(f"This pull request changes {len(entries)} entries ({listed}). Submit one finding, follow-up or "
                      "challenge per pull request, with its assets.")
    if units and other:
        listed = ", ".join(f"`{p}`" for p in other[:8])
        errors.append(f"Submissions contain only the entry and its assets; move these changes to a separate pull "
                      f"request: {listed}.")
    if not units:
        notes.append("No registry entry changed: this is a code or documentation change; maintainers review it.")
    if open_prs is not None:
        if open_prs > MAX_OPEN_PRS:
            errors.append(f"The author has {open_prs} open pull requests; the limit is {MAX_OPEN_PRS}. "
                          "Wait for some to be merged or closed.")
        else:
            notes.append(f"Open pull requests by this author: {open_prs} (limit {MAX_OPEN_PRS}).")
    return errors, notes, units, added


def git_changes(base: str, head: str, cwd: Path) -> list[tuple[str, str]]:
    out = subprocess.run(["git", "diff", "--name-status", "--no-renames", f"{base}...{head}"],
                         cwd=cwd, capture_output=True, text=True, check=True).stdout
    changes = []
    for line in out.splitlines():
        status, _, path = line.partition("\t")
        if path:
            changes.append((status.strip(), path.strip()))
    return changes


def run(changes, open_prs, root: Path, base_ref: str | None, network: bool) -> dict:
    errors, notes, units, added = evaluate_policy(changes, open_prs)
    results = []
    for unit in sorted(units, key=lambda u: u.md):
        md = root / unit.md
        if not md.is_file():
            errors.append(f"Assets changed under `{unit.md.rsplit('.', 1)[0]}/` but `{unit.md}` does not exist.")
            continue
        results.append(check_file(md, root, network=network, is_new=unit.md in added, base_ref=base_ref))
    ok = not errors and all(r.ok for r in results)
    review = any(r.needs_review for r in results)
    return {"ok": ok, "needs_review": review, "policy_errors": errors, "policy_notes": notes,
            "entries": [r.to_dict() for r in results], "_results": results}


def render(report: dict) -> str:
    lines = [COMMENT_MARKER, "### NAME submission check", ""]
    if report["ok"]:
        lines.append("**All hard checks passed.**" + (" A maintainer will review and merge." if report["entries"] else ""))
    else:
        lines.append("**Some checks failed.** Fix the items marked FAIL and push again; the checks re-run automatically.")
    if report["needs_review"]:
        lines += ["", "**Needs human review:** the entry touches a sensitive-domain policy (see FLAG rows). "
                      "It will not be merged automatically. See docs/POLICY.md."]
    lines += ["", "#### Pull-request policy", ""]
    for e in report["policy_errors"]:
        lines.append(f"- FAIL: {e}")
    for n in report["policy_notes"]:
        lines.append(f"- {n}")
    if not report["policy_errors"] and not report["policy_notes"]:
        lines.append("- One entry, no deletions.")
    for r in report["_results"]:
        lines += ["", to_markdown(r)]
    lines += ["", "<sub>CI checks the file (format, secrets, duplicates, policy flags), not the science: people review "
                  "findings in follow-ups. Prior-art and duplicate results are advisory. "
                  "Run locally: <code>uv run verifiers/check.py &lt;file&gt;</code>.</sub>"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pull-request policy and entry checks.")
    parser.add_argument("--base", required=True, help="base commit (pull request base sha)")
    parser.add_argument("--head", default="HEAD", help="head commit (pull request head sha)")
    parser.add_argument("--base-ref", help="ref on which follow-up parents must exist (default: --base)")
    parser.add_argument("--open-prs", type=int, help="number of open pull requests by the author")
    parser.add_argument("--root", type=Path, default=CODE_ROOT)
    parser.add_argument("--offline", action="store_true", help="skip the prior-art search")
    parser.add_argument("--summary-out", type=Path, help="write the Markdown summary here")
    parser.add_argument("--json-out", type=Path, help="write the JSON report here")
    args = parser.parse_args(argv)

    changes = git_changes(args.base, args.head, args.root)
    report = run(changes, args.open_prs, args.root, args.base_ref or args.base, network=not args.offline)
    text = render(report)
    if args.summary_out:
        args.summary_out.write_text(text, encoding="utf-8")
    if args.json_out:
        args.json_out.write_text(json.dumps({k: v for k, v in report.items() if not k.startswith("_")}, indent=2),
                                 encoding="utf-8")
    print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
