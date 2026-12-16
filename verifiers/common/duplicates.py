"""Advisory near-duplicate detection against the findings already in the registry."""

from __future__ import annotations

import math
from pathlib import Path

from .load import FrontmatterError, entry_files, read_entry
from .model import Result
from .prior_art import similarity

TEXT_THRESHOLD = 0.6
SAME_POSITION_ARCSEC = 3.0
# Identifiers of one specific result or object. Collections (hf, github, zenodo) are often shared.
SPECIFIC_IDS = ("doi", "arxiv", "mpc", "oeis", "erdos", "skydex")


def _text(meta: dict) -> str:
    return " ".join(str(meta.get(k) or "") for k in ("title", "summary", "claim"))


def _ids(meta: dict) -> set[tuple[str, str]]:
    ids = meta.get("external_ids") if isinstance(meta.get("external_ids"), dict) else {}
    return {(k, str(v).lower()) for k, v in ids.items() if k in SPECIFIC_IDS}


def _separation_arcsec(a: dict, b: dict) -> float | None:
    try:
        ra1, de1, ra2, de2 = (math.radians(float(x)) for x in (a["ra_deg"], a["dec_deg"], b["ra_deg"], b["dec_deg"]))
    except (KeyError, TypeError, ValueError):
        return None
    c = math.sin(de1) * math.sin(de2) + math.cos(de1) * math.cos(de2) * math.cos(ra1 - ra2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 3600


_CACHE: dict[tuple[str, float], dict | None] = {}


def _read_meta(path: Path) -> dict | None:
    """Frontmatter of another finding, cached by path and modification time (build runs are N x N)."""
    try:
        key = (str(path), path.stat().st_mtime)
    except OSError:
        return None
    if key not in _CACHE:
        try:
            _CACHE[key] = read_entry(path)[0]
        except (FrontmatterError, OSError, UnicodeDecodeError):
            _CACHE[key] = None
    return _CACHE[key]


def check_duplicates(meta: dict, path: Path, root: Path, r: Result) -> None:
    mine = _text(meta)
    my_ids = _ids(meta)
    my_sky = meta.get("astronomy") if isinstance(meta.get("astronomy"), dict) else None
    notes = []
    for other in entry_files(root, "finding"):
        if other.resolve() == path.resolve() or other.stem == meta.get("id"):
            continue
        om = _read_meta(other)
        if om is None:
            continue
        oid = om.get("id", other.stem)
        score = similarity(mine, _text(om))
        if score >= TEXT_THRESHOLD:
            notes.append(f"'{oid}' has very similar wording (similarity {score:.2f})")
        shared = my_ids & _ids(om)
        for key, value in sorted(shared):
            notes.append(f"'{oid}' has the same external_ids.{key} ({value})")
        if my_sky and isinstance(om.get("astronomy"), dict):
            sep = _separation_arcsec(my_sky, om["astronomy"])
            if sep is not None and sep <= SAME_POSITION_ARCSEC:
                notes.append(f"'{oid}' is {sep:.1f} arcsec away on the sky (same object?)")
    if notes:
        r.add("near-duplicates", False, "Check whether this repeats an existing finding; if it adds to it, "
                                        "submit a follow-up instead: " + "; ".join(notes[:5]), "warning", group="advisory")
    else:
        r.add("near-duplicates", True, "No near-duplicate among existing findings.", group="advisory")
