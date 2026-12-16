"""Small helper for domain verifiers.

Interface every domain verifier implements (see CONTRIBUTING.md):

    python verifiers/<module>/verify.py <path/to/finding.md> --json

prints one JSON object on stdout:

    {"ok": bool, "proved"?: bool,
     "checks": [{"name": str, "ok": bool, "message": str, "severity"?: "error"|"warning"|"review"|"info"}]}

- ok is false when the finding is wrong for this domain (a hard failure).
- proved is true only when the verifier checked a formal proof of the claim (today: Lean, in
  mathematics). Everything else is consistency checking and says nothing about the science.
- severity defaults to "error" for a failed check.
The exit code is 0 when ok is true and 1 otherwise. Without --json, print a readable report.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .load import CODE_ROOT, FrontmatterError, load_domains, read_entry
from .model import Check


class Verifier:
    """Collects checks for one finding and prints them in the interface format."""

    def __init__(self, description: str):
        parser = argparse.ArgumentParser(description=description)
        parser.add_argument("path", type=Path, help="finding Markdown file")
        parser.add_argument("--json", action="store_true", help="print the machine-readable result")
        self.args = parser.parse_args()
        self.path: Path = self.args.path.resolve()
        self.checks: list[Check] = []
        self.meta: dict = {}
        self.body = ""
        try:
            self.meta, self.body, _ = read_entry(self.path)
        except (OSError, FrontmatterError, UnicodeDecodeError) as exc:
            self.add("read", False, f"Cannot read the finding: {exc}")
        slug = self.meta.get("domain", "")
        self.domain: dict = load_domains(CODE_ROOT / "domains").get(slug, {}) if slug else {}
        self.config: dict = self.domain.get("verifier_config") or {}
        self.block: dict = self.meta.get(self.domain.get("fields") or slug) or {}
        if not isinstance(self.block, dict):
            self.block = {}

    @property
    def asset_dir(self) -> Path:
        return self.path.with_suffix("")

    def add(self, name: str, ok: bool, message: str, severity: str = "error") -> None:
        self.checks.append(Check(name, ok, message, severity, "domain"))

    @property
    def ok(self) -> bool:
        return not any(c.is_failure for c in self.checks)

    def finish(self) -> None:
        out = {"ok": self.ok,
               "checks": [{"name": c.name, "ok": c.ok, "message": c.message, "severity": c.severity} for c in self.checks]}
        if self.args.json:
            print(json.dumps(out, indent=2))
        else:
            for c in self.checks:
                tag = "PASS" if c.ok else {"error": "FAIL", "warning": "WARN", "review": "FLAG"}.get(c.severity, "INFO")
                print(f"  {tag}  {c.name}: {c.message}")
            print(f"ok={self.ok}")
        sys.exit(0 if self.ok else 1)
