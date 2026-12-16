"""Earth-observation verifier: a valid location and linked data sources.

Location, in the earth-observation block (WGS 84 degrees), one of:
  lat_deg + lon_deg                    a point
  bbox: [west, south, east, north]     a bounding box
  footprint: <GeoJSON geometry>        inline object, or a path to a .geojson file in <id>/
  location_withheld: true              allowed for sensitive sites
Precise coordinates (finer than the policy precision) next to archaeological or
endangered-species terms are flagged for human review.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.verifier_api import Verifier  # noqa: E402

GEOMETRIES = {"Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon"}

v = Verifier("Earth-observation verifier")
block = v.block
precision = float(v.config.get("sensitive_precision_deg", 0.1))
coords: list[tuple[float, float]] = []
problems: list[str] = []


def lonlat(lon, lat, where):
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (lon, lat)):
        problems.append(f"{where}: coordinates must be numbers")
    elif not (-180 <= lon <= 180 and -90 <= lat <= 90):
        problems.append(f"{where}: ({lon}, {lat}) is outside longitude -180..180 / latitude -90..90")
    else:
        coords.append((lon, lat))


def walk(c, where):
    if isinstance(c, list) and len(c) >= 2 and all(isinstance(x, (int, float)) for x in c[:2]):
        lonlat(c[0], c[1], where)
    elif isinstance(c, list) and c:
        for item in c:
            walk(item, where)
    else:
        problems.append(f"{where}: malformed GeoJSON coordinates")


def geometry(g, where):
    if isinstance(g, dict) and g.get("type") == "Feature":
        return geometry(g.get("geometry"), where)
    if isinstance(g, dict) and g.get("type") == "FeatureCollection":
        for i, f in enumerate(g.get("features") or []):
            geometry(f, f"{where}.features[{i}]")
        return
    if not isinstance(g, dict) or g.get("type") not in GEOMETRIES:
        problems.append(f"{where}: expected a GeoJSON geometry ({', '.join(sorted(GEOMETRIES))})")
        return
    walk(g.get("coordinates"), where)


kinds = []
if "lat_deg" in block or "lon_deg" in block:
    kinds.append("point")
    lonlat(block.get("lon_deg"), block.get("lat_deg"), "earth-observation.lat_deg/lon_deg")
if "bbox" in block:
    kinds.append("bbox")
    b = block["bbox"]
    if isinstance(b, list) and len(b) == 4:
        lonlat(b[0], b[1], "earth-observation.bbox (west, south)")
        lonlat(b[2], b[3], "earth-observation.bbox (east, north)")
        if all(isinstance(x, (int, float)) for x in b) and b[1] > b[3]:
            problems.append("earth-observation.bbox: south must be smaller than north")
    else:
        problems.append("earth-observation.bbox must be [west, south, east, north]")
if "footprint" in block:
    kinds.append("footprint")
    fp = block["footprint"]
    if isinstance(fp, str):
        target = v.asset_dir / fp
        try:
            geometry(json.loads(target.read_text(encoding="utf-8")), f"footprint file {fp}")
        except FileNotFoundError:
            problems.append(f"earth-observation.footprint: file '{fp}' not found in the asset folder")
        except ValueError:
            problems.append(f"earth-observation.footprint: '{fp}' is not valid JSON")
    else:
        geometry(fp, "earth-observation.footprint")

if problems:
    v.add("location", False, "; ".join(problems[:5]))
elif kinds:
    v.add("location", True, f"Valid location ({', '.join(kinds)}, {len(coords)} coordinate pair(s)).")
elif block.get("location_withheld"):
    v.add("location", True, "Location withheld (sensitive site).", "info")
else:
    v.add("location", False, "Add a location in the earth-observation block: lat_deg + lon_deg, bbox, or a GeoJSON "
                             "footprint (or location_withheld: true for a sensitive site).", "warning")

sources = [d for d in v.meta.get("data") or [] if isinstance(d, dict) and str(d.get("url", "")).startswith(("http://", "https://"))]
if sources:
    v.add("data-sources", True, f"{len(sources)} data source(s) linked.")
else:
    v.add("data-sources", False, "Link the imagery or data used in data[].url.")

text = json.dumps(v.meta) + "\n" + v.body
terms = [t for t in v.config.get("sensitive_terms") or [] if re.search(t, text, re.I)]
precise = [c for c in coords if any(abs(x / precision - round(x / precision)) > 1e-6 for x in c)]
if terms and precise:
    v.add("sensitive-location", False,
          f"The entry mentions a sensitive site and gives coordinates finer than {precision} degree "
          f"(e.g. {precise[0][1]}, {precise[0][0]}). Generalise them to {precision} degree or withhold them, "
          "unless the site is protected and public.", "review")

v.finish()
