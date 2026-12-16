"""Reading the repository: Markdown frontmatter, domains/*.yml, schemas and the entry index."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from functools import lru_cache
from pathlib import Path

import yaml

# Repository that holds schema/, domains/ and verifiers/ (the code). The registry root that
# holds findings/, followups/ and challenges/ is the same directory in normal use; tests point
# the checker at a temporary registry instead.
CODE_ROOT = Path(__file__).resolve().parents[2]
VERIFIERS_DIR = CODE_ROOT / "verifiers"

ENTRY_DIRS = {"finding": "findings", "followup": "followups", "challenge": "challenges"}


class FrontmatterError(ValueError):
    pass


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses duplicate keys instead of silently keeping the last one."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, f"duplicate key '{key}'", key_node.start_mark
                )
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _plain(value):
    """YAML turns 2026-12-10 into a date object; the schemas expect ISO strings."""
    if isinstance(value, dt.datetime):
        return value.isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def parse_markdown(text: str) -> tuple[dict, str, int]:
    """Split a Markdown file into (frontmatter, body, line number where the body starts)."""
    if text.startswith("﻿"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("The file must start with a line containing only '---', followed by the YAML frontmatter.")
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            break
    else:
        raise FrontmatterError("The frontmatter is not closed: add a line containing only '---' after it.")
    try:
        meta = yaml.load("\n".join(lines[1:i]), Loader=_UniqueKeyLoader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None) or getattr(exc, "context_mark", None)
        where = f" (frontmatter line {mark.line + 1})" if mark else ""
        problem = getattr(exc, "problem", None) or str(exc).splitlines()[0]
        raise FrontmatterError(f"The frontmatter is not valid YAML{where}: {problem}.") from None
    if not isinstance(meta, dict):
        raise FrontmatterError("The frontmatter must be a YAML mapping of field: value pairs.")
    return _plain(meta), "\n".join(lines[i + 1:]), i + 2


def read_entry(path: Path) -> tuple[dict, str, int]:
    return parse_markdown(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def load_schema(kind: str) -> dict:
    with open(CODE_ROOT / "schema" / f"{kind}.schema.json", encoding="utf-8") as fh:
        return json.load(fh)


def load_domains(domains_dir: Path | None = None) -> dict[str, dict]:
    """All domains, keyed by slug. Validation of the files themselves lives in the tests."""
    domains_dir = domains_dir or CODE_ROOT / "domains"
    out = {}
    for path in sorted(domains_dir.glob("*.yml")):
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        data.setdefault("slug", path.stem)
        data.setdefault("fields", data["slug"])
        data.setdefault("verifier", "none")
        out[path.stem] = data
    return out


def entry_kind(path: Path, meta: dict | None = None) -> str:
    """finding, followup or challenge, from the path first and the frontmatter second."""
    parts = path.parts
    if "followups" in parts:
        return "followup"
    if "challenges" in parts:
        return "challenge"
    if "findings" in parts:
        return "finding"
    if meta:
        if "parent" in meta and "kind" in meta:
            return "followup"
        if "difficulty" in meta or "proposed_by" in meta:
            return "challenge"
    return "finding"


def entry_files(root: Path, kind: str) -> list[Path]:
    """Entry Markdown files of one kind: <dir>/<group>/<name>.md (assets live in <name>/)."""
    base = root / ENTRY_DIRS[kind]
    if not base.is_dir():
        return []
    return sorted(p for p in base.glob("*/*.md") if p.is_file())


def ids_on_ref(root: Path, ref: str, kind: str = "finding") -> set[str] | None:
    """Entry ids that exist on a git ref (for 'parent must exist on main'). None if git fails."""
    folder = ENTRY_DIRS[kind]
    try:
        out = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", ref, "--", folder],
            cwd=root, capture_output=True, text=True, timeout=30, check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    ids = set()
    for line in out.splitlines():
        parts = line.split("/")
        if len(parts) == 3 and parts[2].endswith(".md"):
            ids.add(parts[2][:-3])
    return ids
