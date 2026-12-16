"""Run every check on one entry."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from . import checks
from .datasets import check_catalogue_file, check_dataset_refs
from .duplicates import check_duplicates
from .load import CODE_ROOT, VERIFIERS_DIR, FrontmatterError, entry_kind, load_domains, parse_markdown
from .model import Result
from .prior_art import check_prior_art, http_get

DEFAULT_VERIFIER_TIMEOUT = 300


def find_root(path: Path) -> Path:
    """The registry root: the directory that contains findings/, followups/, challenges/ or datasets/."""
    for parent in path.resolve().parents:
        if parent.name in ("findings", "followups", "challenges", "datasets"):
            return parent.parent
    return CODE_ROOT


def run_domain_verifier(module: str, path: Path, timeout: int, verifiers_dir: Path) -> tuple[dict | None, str]:
    """Run verifiers/<module>/verify.py <path> --json. Returns (parsed output, problem)."""
    script = verifiers_dir / module / "verify.py"
    skipped = {m.strip() for m in os.environ.get("SKIP_DOMAIN_VERIFIERS", "").split(",") if m.strip()}
    if module in skipped:
        return None, f"verifier '{module}' is skipped here (SKIP_DOMAIN_VERIFIERS); it runs in its own sandboxed workflow"
    if not script.is_file():
        return None, f"verifier '{module}' is not installed (verifiers/{module}/verify.py)"
    try:
        proc = subprocess.run(
            [sys.executable, str(script), str(path), "--json"],
            capture_output=True, text=True, timeout=timeout, cwd=CODE_ROOT,
        )
    except subprocess.TimeoutExpired:
        return None, f"verifier '{module}' timed out after {timeout} s"
    except OSError as exc:
        return None, f"verifier '{module}' could not start: {exc}"
    try:
        data = json.loads(proc.stdout)
        if not isinstance(data, dict) or not isinstance(data.get("checks", []), list):
            raise ValueError("unexpected shape")
    except ValueError:
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-1:] or ["no output"]
        return None, f"verifier '{module}' crashed or printed invalid JSON (exit {proc.returncode}): {tail[0][:200]}"
    return data, ""


def check_file(
    path: Path | str,
    root: Path | None = None,
    *,
    network: bool = True,
    run_domain: bool = True,
    is_new: bool = False,
    base_ref: str | None = None,
    domains: dict | None = None,
    verifiers_dir: Path = VERIFIERS_DIR,
    http=http_get,
) -> Result:
    path = Path(path).resolve()
    root = (root or find_root(path)).resolve()
    domains = domains if domains is not None else load_domains()
    try:
        display = path.relative_to(root).as_posix()
    except ValueError:
        display = path.as_posix()

    if path.suffix in (".yml", ".yaml") and path.parent.name == "datasets":
        return check_catalogue_file(path, root, domains)

    result = Result(path=display, kind=entry_kind(path))
    try:
        text = path.read_text(encoding="utf-8")
        meta, body, body_line = parse_markdown(text)
    except FileNotFoundError:
        result.add("frontmatter", False, f"File not found: {path}")
        return result
    except UnicodeDecodeError:
        result.add("frontmatter", False, "The file is not valid UTF-8 text.")
        return result
    except FrontmatterError as exc:
        result.add("frontmatter", False, str(exc))
        return result

    result.kind = entry_kind(path, meta)
    result.id = meta.get("id") if result.kind != "followup" else path.stem
    result.domain = meta.get("domain")
    entry = checks.Entry(path=path, kind=result.kind, meta=meta, body=body, body_line=body_line, text=text,
                         root=root, domains=domains, base_ref=base_ref, is_new=is_new)

    schema_ok = checks.check_schema(entry, result)
    checks.check_domain(entry, result)
    checks.check_location(entry, result)
    checks.check_unique(entry, result)
    checks.check_references(entry, result)
    checks.check_status(entry, result)
    checks.check_dates(entry, result)
    checks.check_assets(entry, result)
    checks.check_hygiene(entry, result)
    checks.check_links(entry, result)
    checks.check_body(entry, result)
    checks.check_methods(entry, result)
    checks.check_bounty(entry, result)
    checks.check_reviewer(entry, result)
    check_dataset_refs(entry, result)

    domain = entry.domain
    if result.kind == "followup":
        domain = _parent_domain(root, meta.get("parent"), domains)
    checks.check_review_flags(entry, result, domain)

    if result.kind == "finding":
        check_duplicates(meta, path, root, result)
        if network:
            check_prior_art(meta, result, http)
        else:
            result.add("prior-art", False, "Prior-art search not run (offline mode).", "info", group="advisory")
        _run_domain_checks(result, meta, path, domain, schema_ok, run_domain, verifiers_dir)
    return result


def _parent_domain(root: Path, parent: str | None, domains: dict) -> dict | None:
    if not parent:
        return None
    for slug, dom in domains.items():
        if (root / "findings" / slug / f"{parent}.md").is_file():
            return dom
    return None


def _run_domain_checks(result: Result, meta: dict, path: Path, domain: dict | None, schema_ok: bool,
                       run_domain: bool, verifiers_dir: Path) -> None:
    module = (domain or {}).get("verifier", "none")
    name = (domain or {}).get("slug", meta.get("domain"))
    if not domain:
        pass
    elif module == "none":
        result.add("domain-verifier", True, f"Domain '{name}' has no verifier yet; common checks only.", "info", "domain")
    elif not schema_ok:
        result.add("domain-verifier", True, f"Verifier '{module}' not run: fix the schema errors first.", "info", "domain")
    elif not run_domain:
        result.add("domain-verifier", True, f"Verifier '{module}' not run (disabled).", "info", "domain")
    else:
        timeout = int(domain.get("verifier_timeout_seconds") or DEFAULT_VERIFIER_TIMEOUT)
        data, problem = run_domain_verifier(module, path, timeout, verifiers_dir)
        if data is None:
            result.add("domain-verifier", False, problem + ".", "warning", "domain")
        else:
            for c in data.get("checks", []):
                if not isinstance(c, dict):
                    continue
                ok = bool(c.get("ok"))
                severity = c.get("severity") if c.get("severity") in ("error", "warning", "review", "info") else "error"
                result.add(str(c.get("name", "domain-check")), ok, str(c.get("message", "")), severity, "domain")
            if not data.get("ok") and not any(c.is_failure and c.group == "domain" for c in result.checks):
                result.add("domain-verifier", False, f"Verifier '{module}' reported a failure.", "error", "domain")
            result.proved = data.get("ok") is True and data.get("proved") is True and result.ok
