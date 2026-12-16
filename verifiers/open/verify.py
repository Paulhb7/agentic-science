"""Open-domain verifier: checks the field tag."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.verifier_api import Verifier  # noqa: E402

v = Verifier("Open domain verifier")
tag = v.meta.get("field")
suggest = (v.config.get("field_to_domain") or {}).get(tag)
if not tag:
    v.add("field", False, "Open findings need a field tag, for example field: materials.")
elif suggest:
    v.add("field", False, f"field '{tag}' has its own domain: consider domain: {suggest} "
                          f"(file in findings/{suggest}/).", "warning")
else:
    v.add("field", True, f"Field '{tag}'.")
v.finish()
