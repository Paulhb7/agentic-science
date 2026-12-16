"""The open datasets catalogue: datasets/<domain>.yml, a list of open datasets per domain."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from . import checks
from .load import _UniqueKeyLoader, load_schema
from .model import Result


def catalogue_files(root: Path) -> list[Path]:
    base = root / "datasets"
    return sorted(base.glob("*.yml")) if base.is_dir() else []


def _ids(path: Path) -> list[str]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return []
    if not isinstance(data, list):
        return []
    return [d["id"] for d in data if isinstance(d, dict) and isinstance(d.get("id"), str)]


def dataset_ids(root: Path) -> set[str]:
    return {i for p in catalogue_files(root) for i in _ids(p)}


def check_dataset_refs(e: checks.Entry, r: Result) -> None:
    """Findings and challenges may list datasets: [id]; each id must exist in datasets/*.yml."""
    refs = e.meta.get("datasets")
    if not isinstance(refs, list) or not refs:
        return
    known = dataset_ids(e.root)
    missing = [x for x in refs if isinstance(x, str) and x not in known]
    if missing:
        r.add("datasets", False, "Unknown dataset id(s): " + ", ".join(missing)
              + ". Use ids from datasets/<domain>.yml, or add the dataset there in a separate pull request.")
    else:
        r.add("datasets", True, f"{len(refs)} dataset(s) from the catalogue.")


def check_catalogue_file(path: Path, root: Path, domains: dict) -> Result:
    display = path.relative_to(root).as_posix() if root in path.parents else path.as_posix()
    r = Result(path=display, kind="datasets", domain=path.stem)
    try:
        text = path.read_text(encoding="utf-8")
        data = yaml.load(text, Loader=_UniqueKeyLoader)
    except (OSError, UnicodeDecodeError) as exc:
        r.add("yaml", False, f"Cannot read the file: {exc}")
        return r
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f" (line {mark.line + 1})" if mark else ""
        r.add("yaml", False, f"Not valid YAML{where}: {getattr(exc, 'problem', None) or exc}.")
        return r

    if path.stem not in domains:
        r.add("domain", False, f"datasets/{path.name}: the file name must be a domain slug from domains/ "
                               f"({', '.join(sorted(domains))}).")
    else:
        r.add("domain", True, f"Catalogue for domain '{path.stem}'.")

    validator = Draft202012Validator(load_schema("dataset"), format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda x: [str(p) for p in x.absolute_path])
    if errors:
        seen = []
        for err in errors:
            msg = checks._describe(err)
            if msg not in seen:
                seen.append(msg)
                r.add("schema", False, msg, group="schema")
    else:
        r.add("schema", True, f"{len(data)} dataset(s) match schema/dataset.schema.json.", group="schema")

    mine = [d["id"] for d in data or [] if isinstance(d, dict) and isinstance(d.get("id"), str)] if isinstance(data, list) else []
    dupes = sorted(i for i, n in Counter(mine).items() if n > 1)
    others = {}
    for other in catalogue_files(root):
        if other.resolve() != path.resolve():
            for i in _ids(other):
                others.setdefault(i, other.name)
    clashes = sorted(i for i in set(mine) if i in others)
    if dupes:
        r.add("unique-id", False, "Duplicate ids in this file: " + ", ".join(dupes) + ".")
    if clashes:
        r.add("unique-id", False, "Ids already used in another datasets file: "
              + ", ".join(f"{i} ({others[i]})" for i in clashes) + ".")
    if not dupes and not clashes:
        r.add("unique-id", True, "Dataset ids are unique.")

    entry = checks.Entry(path=path, kind="datasets", meta={}, body="", body_line=1, text=text,
                         root=root, domains=domains)
    entry.texts = {display: text}
    checks.check_hygiene(entry, r)
    return r
