"""Domain-specific verifiers, sensitive-domain flags and the domain-verifier interface."""

import json
import textwrap

from conftest import names


def _edit(path, old, new):
    text = path.read_text()
    assert old in text, old
    path.write_text(text.replace(old, new))
    return path


def test_astronomy_without_block_is_a_warning(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    text = path.read_text()
    head, rest = text.split("astronomy:\n  ra_deg", 1)
    path.write_text(head + "---" + rest.split("---", 1)[1])
    r = check(path)
    assert r.ok and "astronomy-block" in {c.name for c in r.warnings}


def test_astronomy_half_coordinates(registry, check):
    path = _edit(registry / "findings/astronomy/test-fake-astro-transit.md", "  dec_deg: -20.25\n", "")
    assert "coordinates" in names(check(path))


def test_basic_verifier_without_files(registry, check):
    path = _edit(registry / "findings/computing/test-fake-comp-sort.md", "  files: [reproduce/bench.py]\n", "")
    r = check(path)
    assert r.ok
    assert "reproduce-files" in {c.name for c in r.warnings}


def test_domain_without_verifier_runs_common_checks(registry, check):
    path = registry / "findings/open/test-fake-open-result.md"
    target = registry / "findings/physics/test-fake-open-result.md"
    target.parent.mkdir()
    target.write_text(path.read_text().replace("domain: open\nfield: fictional-studies", "domain: physics"))
    path.unlink()
    r = check(target)
    assert r.ok
    assert any(c.name == "domain-verifier" and "no verifier" in c.message for c in r.checks)


def test_free_domain_block_is_accepted(registry, check):
    path = registry / "findings/physics/test-fake-physics-block.md"
    path.parent.mkdir()
    src = (registry / "findings/open/test-fake-open-result.md").read_text()
    src = src.replace("test-fake-open-result", "test-fake-physics-block").replace(
        "domain: open\nfield: fictional-studies", "domain: physics\nphysics:\n  experiment: fictional-collider")
    path.write_text(src)
    assert check(path).ok


def test_open_field_with_own_domain_is_suggested(registry, check):
    path = _edit(registry / "findings/open/test-fake-open-result.md", "field: fictional-studies", "field: genomics")
    r = check(path)
    assert r.ok
    assert any(c.name == "field" and "biology" in c.message for c in r.warnings)


def test_eo_point_and_footprint_file(registry, check):
    path = registry / "findings/earth-observation/test-fake-eo-glacier.md"
    _edit(path, "  bbox: [10.1, 46.2, 10.3, 46.4]", "  footprint: footprint.geojson")
    folder = path.with_suffix("")
    folder.mkdir()
    (folder / "footprint.geojson").write_text(json.dumps(
        {"type": "Polygon", "coordinates": [[[10.1, 46.2], [10.3, 46.2], [10.3, 46.4], [10.1, 46.2]]]}))
    r = check(path)
    assert r.ok, [c.message for c in r.failures]
    (folder / "footprint.geojson").write_text(json.dumps({"type": "Polygon", "coordinates": [[[200, 46.2]]]}))
    assert "location" in names(check(path))


def test_eo_withheld_location(registry, check):
    path = _edit(registry / "findings/earth-observation/test-fake-eo-glacier.md",
                 "  bbox: [10.1, 46.2, 10.3, 46.4]", "  location_withheld: true")
    r = check(path)
    assert r.ok and "location" not in {c.name for c in r.warnings}


def test_eo_precise_archaeology_coordinates_flagged(registry, check):
    path = registry / "findings/earth-observation/test-fake-eo-glacier.md"
    _edit(path, "  bbox: [10.1, 46.2, 10.3, 46.4]", "  lat_deg: 46.23456\n  lon_deg: 10.12345")
    path.write_text(path.read_text() + "\nA fictional archaeological mound is visible in the image.\n")
    r = check(path)
    assert r.ok  # advisory, never a hard failure
    assert r.needs_review
    flagged = {c.name for c in r.review_flags}
    assert "sensitive-location" in flagged


def test_eo_generalised_coordinates_not_location_flagged(registry, check):
    path = registry / "findings/earth-observation/test-fake-eo-glacier.md"
    _edit(path, "  bbox: [10.1, 46.2, 10.3, 46.4]", "  lat_deg: 46.2\n  lon_deg: 10.1")
    path.write_text(path.read_text() + "\nA fictional archaeological mound is visible in the image.\n")
    r = check(path)
    assert "sensitive-location" not in {c.name for c in r.review_flags}


def test_biology_policy_keywords_flag_for_review(registry, check):
    src = (registry / "findings/open/test-fake-open-result.md").read_text()
    path = registry / "findings/biology/test-fake-open-result.md"
    path.parent.mkdir()
    path.write_text(src.replace("domain: open\nfield: fictional-studies", "domain: biology")
                    + "\nThis fictional text mentions gain-of-function work.\n")
    (registry / "findings/open/test-fake-open-result.md").unlink()
    r = check(path)
    assert r.ok and r.needs_review
    assert "policy-dual-use-biology" in {c.name for c in r.review_flags}


def test_computing_policy_keywords_flag_for_review(registry, check):
    path = registry / "findings/computing/test-fake-comp-sort.md"
    path.write_text(path.read_text() + "\nThe fictional routine also has a zero-day in its parser.\n")
    r = check(path)
    assert r.ok and r.needs_review


def test_challenges_follow_sensitive_policies(registry, check):
    path = registry / "challenges/biology/test-fake-bio-challenge.md"
    path.parent.mkdir()
    src = (registry / "challenges/astronomy/test-fake-challenge.md").read_text()
    path.write_text(src.replace("test-fake-challenge", "test-fake-bio-challenge").replace("domain: astronomy", "domain: biology")
                    + "\nFind ways to enhance the transmissibility of a fictional virus.\n")
    r = check(path)
    assert r.needs_review


def _fake_verifier(tmp_path, output: str):
    folder = tmp_path / "fake-verifiers" / "mathematics"
    folder.mkdir(parents=True)
    (folder / "verify.py").write_text(textwrap.dedent(f"""
        import sys
        print({output!r})
    """))
    return folder.parent


def test_formal_proof_passes_through(registry, check, tmp_path):
    out = json.dumps({"ok": True, "proved": True,
                      "checks": [{"name": "lean-build", "ok": True, "message": "Proof compiles."}]})
    path = _edit(registry / "findings/mathematics/test-fake-math-bound.md",
                 "  summary: Check the bound by hand for the first ten terms.",
                 "  summary: Build the Lean proof.\n  command: lake build")
    r = check(path, verifiers_dir=_fake_verifier(tmp_path, out))
    assert r.ok and r.proved
    assert "lean-build" in {c.name for c in r.checks}


def test_mathematics_without_a_lean_proof_is_valid(registry, check):
    r = check(registry / "findings/mathematics/test-fake-math-bound.md")
    assert r.ok, [c.message for c in r.failures]
    assert not r.proved


def test_verifier_failure_is_hard_failure(registry, check, tmp_path):
    out = json.dumps({"ok": False, "proved": False,
                      "checks": [{"name": "lean-build", "ok": False, "message": "sorry found in Main.lean"}]})
    r = check(registry / "findings/mathematics/test-fake-math-bound.md", verifiers_dir=_fake_verifier(tmp_path, out))
    assert not r.ok and not r.proved
    assert "lean-build" in names(r)


def test_verifier_crash_is_a_warning(registry, check, tmp_path):
    r = check(registry / "findings/mathematics/test-fake-math-bound.md",
              verifiers_dir=_fake_verifier(tmp_path, "this is not json"))
    assert r.ok and not r.proved
    assert any(c.name == "domain-verifier" and "invalid JSON" in c.message for c in r.warnings)
