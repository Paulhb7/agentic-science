"""Shared helpers: build a throwaway registry from the fake fixtures in tests/fixtures."""

import shutil
import sys
from pathlib import Path

import pytest

VERIFIERS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VERIFIERS))

FIXTURES = Path(__file__).resolve().parent / "fixtures"
TOP = {"finding": "findings", "followup": "followups", "challenge": "challenges"}


def add_entry(root: Path, kind: str, rel: str, quality: str = "bad") -> Path:
    """Copy fixtures/<quality>/<kind>/<rel> (and its asset folder) into the registry."""
    src = FIXTURES / quality / kind / rel
    dst = root / TOP[kind] / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    assets = src.with_suffix("")
    if assets.is_dir():
        shutil.copytree(assets, dst.with_suffix(""))
    return dst


@pytest.fixture
def registry(tmp_path: Path) -> Path:
    """A registry containing every good fixture."""
    for kind, top in TOP.items():
        src = FIXTURES / "good" / kind
        if src.is_dir():
            shutil.copytree(src, tmp_path / top)
    return tmp_path


@pytest.fixture
def check(registry):
    """check(path, **kw) -> Result, offline by default."""
    from common.runner import check_file

    def run(path, **kw):
        kw.setdefault("network", False)
        return check_file(path, registry, **kw)

    return run


def names(result, failing_only=True):
    return {c.name for c in result.checks if (c.is_failure if failing_only else True)}
