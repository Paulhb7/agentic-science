#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["opentimestamps-client>=0.7"]
# ///
"""Independent timestamps for findings and follow-ups with OpenTimestamps (Bitcoin-anchored).

    uv run verifiers/timestamps.py stamp [FILE ...]   # stamp the given entries, or every entry whose
                                                      # current SHA-256 has no proof yet
    uv run verifiers/timestamps.py upgrade            # add Bitcoin attestations to pending proofs
    uv run verifiers/timestamps.py status             # write site/src/data/timestamps.json

Proofs live in timestamps/<id>/<sha256>.ots (a follow-up's id is <parent-id>/<slug>). They use the
public OpenTimestamps calendars: no account, no token, no wallet. A new proof is "pending" for a
few hours until a calendar commits it to a Bitcoin block; `upgrade` then completes it.
Anyone can check a proof:  ots verify -f findings/<domain>/<id>.md timestamps/<id>/<sha256>.ots

Run only in trusted contexts (the main branch), never on pull-request code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCK_API = "https://blockstream.info/api"
BLOCK_RE = re.compile(r"BitcoinBlockHeaderAttestation\((\d+)\)")


def ots_command() -> list[str]:
    exe = shutil.which("ots") or shutil.which("ots", path=str(Path(sys.executable).parent))
    if not exe:
        sys.exit("The OpenTimestamps client is missing: run this script with `uv run verifiers/timestamps.py`.")
    return [exe]


def entries(root: Path) -> dict[str, Path]:
    """All findings and follow-ups: {id: path}."""
    out = {p.stem: p for p in sorted((root / "findings").glob("*/*.md"))}
    for p in sorted((root / "followups").glob("*/*.md")):
        out[f"{p.parent.name}/{p.stem}"] = p
    return out


def entry_id(path: Path) -> str:
    return f"{path.parent.name}/{path.stem}" if path.parent.parent.name == "followups" else path.stem


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def proof_path(root: Path, eid: str, digest: str) -> Path:
    return root / "timestamps" / eid / f"{digest}.ots"


def stamp(root: Path, paths: list[Path], run=subprocess.run) -> list[Path]:
    """Stamp each file's current SHA-256 unless a proof for it already exists."""
    todo = {}
    for path in paths:
        target = proof_path(root, entry_id(path), sha256(path))
        if not target.exists():
            todo[target] = path
    if not todo:
        print("Every entry already has a proof for its current content.")
        return []
    with tempfile.TemporaryDirectory() as tmp:
        # The proof commits to the file's bytes only, so stamping a copy named after its hash is
        # equivalent and keeps the working tree clean.
        copies = []
        for target, path in todo.items():
            copy = Path(tmp) / target.stem
            shutil.copyfile(path, copy)
            copies.append((copy, target))
        run(ots_command() + ["stamp"] + [str(c) for c, _ in copies], check=True)
        created = []
        for copy, target in copies:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(copy) + ".ots", target)
            created.append(target)
            print(f"stamped {target.relative_to(root)}")
    return created


def proofs(root: Path) -> list[Path]:
    base = root / "timestamps"
    return sorted(base.rglob("*.ots")) if base.is_dir() else []


def info(path: Path, run=subprocess.run) -> dict:
    out = run(ots_command() + ["info", str(path)], capture_output=True, text=True, check=True).stdout
    heights = [int(h) for h in BLOCK_RE.findall(out)]
    if heights:
        return {"state": "bitcoin", "block_height": min(heights)}
    return {"state": "pending"}


def upgrade(root: Path, run=subprocess.run) -> int:
    pending = [p for p in proofs(root) if info(p, run)["state"] == "pending"]
    if not pending:
        print("No pending proofs.")
        return 0
    # Exit status is non-zero while some proofs are still pending; that is expected.
    run(ots_command() + ["upgrade"] + [str(p) for p in pending], check=False)
    for p in pending:
        Path(str(p) + ".bak").unlink(missing_ok=True)
    done = [p for p in pending if info(p, run)["state"] == "bitcoin"]
    print(f"{len(done)} of {len(pending)} pending proof(s) now anchored in Bitcoin.")
    return len(done)


def block_time(height: int, timeout: float = 10) -> int | None:
    try:
        with urllib.request.urlopen(f"{BLOCK_API}/block-height/{height}", timeout=timeout) as r:
            block_hash = r.read().decode().strip()
        with urllib.request.urlopen(f"{BLOCK_API}/block/{block_hash}", timeout=timeout) as r:
            return int(json.load(r)["timestamp"])
    except Exception:  # advisory: the time is shown when available
        return None


def status(root: Path, out: Path, run=subprocess.run, lookup=block_time) -> dict:
    """One record per entry: the proof of its current content, else its most recent proof."""
    previous = json.loads(out.read_text()) if out.is_file() else {}
    current = {eid: sha256(p) for eid, p in entries(root).items()}
    by_id: dict[str, list[Path]] = {}
    for p in proofs(root):
        by_id.setdefault(p.parent.relative_to(root / "timestamps").as_posix(), []).append(p)
    data = {}
    for eid, items in sorted(by_id.items()):
        chosen = next((p for p in items if p.stem == current.get(eid)), max(items, key=lambda p: p.stat().st_mtime))
        rec = {"sha256": chosen.stem, **info(chosen, run), "proof_path": chosen.relative_to(root).as_posix()}
        if rec["state"] == "bitcoin":
            old = previous.get(eid, {})
            cached = old.get("block_time") if old.get("block_height") == rec["block_height"] else None
            t = cached or lookup(rec["block_height"])
            if t:
                rec["block_time"] = t
        rec["matches_current"] = chosen.stem == current.get(eid)
        data[eid] = rec
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(data)} timestamp record(s) to {out}")
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenTimestamps proofs for NAME entries.")
    parser.add_argument("--root", type=Path, default=ROOT)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stamp", help="stamp entries (default: every entry without a proof for its current content)")
    s.add_argument("files", nargs="*", type=Path)
    sub.add_parser("upgrade", help="complete pending proofs with Bitcoin attestations")
    st = sub.add_parser("status", help="write the site's timestamps.json")
    st.add_argument("--out", type=Path, default=ROOT / "site" / "src" / "data" / "timestamps.json")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.cmd == "stamp":
        files = [f.resolve() for f in args.files] or list(entries(root).values())
        stamp(root, files)
    elif args.cmd == "upgrade":
        upgrade(root)
    else:
        status(root, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
