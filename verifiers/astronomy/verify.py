"""Astronomy verifier: sanity checks on the astronomy block (offline, fast).

Coordinates are ICRS degrees.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.verifier_api import Verifier  # noqa: E402

# Accepted at the start of the value (a comment may follow): J2016.0, B1950, 2025.9, 2026-11-04[T...], MJD 60000.5
EPOCH_RE = re.compile(r"^(?:[JB]?\d{4}(?:\.\d+)?|\d{4}-\d{2}-\d{2}(?:T[\d:.]+Z?)?|(?:MJD|JD)\s*\d+(?:\.\d+)?)(?:\s|$)")

v = Verifier("Astronomy domain verifier")
block = v.block
types = v.config.get("object_types") or []
point_like = set(v.config.get("point_like") or [])

if not v.meta.get("astronomy"):
    v.add("astronomy-block", False, "No astronomy block: add at least object_type, and ra_deg/dec_deg for a single "
                                    "object, so readers can find it on the sky.", "warning")
    v.finish()

otype = block.get("object_type")
if otype is None:
    v.add("object-type", False, "astronomy.object_type is missing.", "warning")
elif types and otype not in types:
    v.add("object-type", False, f"astronomy.object_type '{otype}' is not in the list in domains/astronomy.yml: "
                                f"{', '.join(types)}. Use 'other' or propose a new type.")
else:
    v.add("object-type", True, f"Object type '{otype}'.")

has_ra, has_dec = block.get("ra_deg") is not None, block.get("dec_deg") is not None
if has_ra != has_dec:
    v.add("coordinates", False, "Give both astronomy.ra_deg and astronomy.dec_deg, or neither.")
elif has_ra:
    v.add("coordinates", True, f"ICRS position {block['ra_deg']:.6f}, {block['dec_deg']:+.6f} deg.")
elif otype in point_like:
    v.add("coordinates", False, f"A '{otype}' is a single object: add astronomy.ra_deg and astronomy.dec_deg.", "warning")

epoch = block.get("epoch")
if epoch is not None and not isinstance(epoch, (int, float)) and not EPOCH_RE.match(str(epoch).strip()):
    v.add("epoch", False, f"astronomy.epoch '{epoch}' is not recognised; use J2016.0, an ISO date or MJD 60000.", "warning")

v.finish()
