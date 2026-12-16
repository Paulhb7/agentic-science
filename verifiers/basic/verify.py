"""Basic reproducibility verifier, shared by domains that set `verifier: basic`.

Looks for a reproduce command and the files it needs, so that a reviewer can rerun the work. It never
runs them. File existence and sizes are checked by the common checks.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.verifier_api import Verifier  # noqa: E402

v = Verifier("Basic reproducibility verifier")
rep = v.meta.get("reproduce") if isinstance(v.meta.get("reproduce"), dict) else {}
command, files = rep.get("command"), rep.get("files") or []

if command:
    v.add("reproduce-command", True, f"Command: {command[:200]}")
else:
    v.add("reproduce-command", False, "Add reproduce.command: the exact command that reproduces the result.", "warning")
if files:
    missing = [f for f in files if not (v.asset_dir / f).is_file()]
    if missing:
        v.add("reproduce-files", False, "Missing reproduce files: " + ", ".join(missing))
    else:
        v.add("reproduce-files", True, f"{len(files)} reproduce file(s) present.")
else:
    v.add("reproduce-files", False, "Add the code needed to reproduce under <id>/reproduce/ and list it in reproduce.files.", "warning")
if not rep.get("environment"):
    v.add("environment", False, "Add reproduce.environment (language, package versions, hardware).", "warning")

v.finish()
