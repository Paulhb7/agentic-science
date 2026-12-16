"""Prior-art search (with canned responses, no network) and near-duplicate detection."""

import json

from common.prior_art import search
from conftest import names

OPENALEX = json.dumps({"results": [
    {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1234/fake.1",
     "title": "A fictional transit around FAKE-1 every 3.2 days", "publication_year": 2020},
    {"id": "https://openalex.org/W2", "doi": None, "title": "Unrelated study of soil bacteria", "publication_year": 2019},
]}).encode()
ARXIV = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>http://arxiv.org/abs/2001.00001v1</id><title>Periodic dips in FAKE-1</title><published>2020-01-01T00:00:00Z</published></entry>
</feed>"""
CROSSREF = json.dumps({"message": {"items": [{"DOI": "10.1234/fake.1", "title": ["A fictional transit around FAKE-1 every 3.2 days"],
                                              "issued": {"date-parts": [[2020]]}}]}}).encode()


def fake_get(url, timeout=None):
    if "openalex" in url:
        return OPENALEX
    if "arxiv" in url:
        return ARXIV
    if "crossref" in url:
        return CROSSREF
    raise AssertionError(url)


def offline_get(url, timeout=None):
    raise OSError("network disabled in tests")


def test_prior_art_ranks_and_deduplicates():
    found = search({"title": "Test fixture: a fictional transit around FAKE-1",
                    "claim": "The fictional star FAKE-1 shows a periodic dip every 3.2 days."}, fake_get)
    titles = [h["title"] for h in found["hits"]]
    assert titles[0] == "A fictional transit around FAKE-1 every 3.2 days"
    assert titles.count(titles[0]) == 1  # OpenAlex and Crossref hit merged by DOI
    assert found["errors"] == []


def test_prior_art_warns_but_never_fails(registry, check):
    r = check(registry / "findings/astronomy/test-fake-astro-transit.md", network=True, http=fake_get)
    assert r.ok
    pa = [c for c in r.checks if c.name == "prior-art"][0]
    assert pa.is_warning and "fictional transit" in pa.message


def test_prior_art_cited_work_is_not_a_warning(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("  related: []", "  related:\n    - title: Earlier fake paper\n"
                                             "      url: https://doi.org/10.1234/fake.1\n      relation: same"))
    r = check(path, network=True, http=fake_get)
    pa = [c for c in r.checks if c.name == "prior-art"][0]
    assert pa.ok and "already cited" in pa.message


def test_prior_art_offline_is_harmless(registry, check):
    r = check(registry / "findings/astronomy/test-fake-astro-transit.md", network=True, http=offline_get)
    assert r.ok
    assert any(c.name == "prior-art" and "no source reachable" in c.message for c in r.checks)


def test_near_duplicate_text_and_position(registry, check):
    src = registry / "findings/astronomy/test-fake-astro-transit.md"
    twin = registry / "findings/astronomy/test-fake-astro-twin.md"
    twin.write_text(src.read_text().replace("id: test-fake-astro-transit", "id: test-fake-astro-twin")
                    .replace("ra_deg: 10.5", "ra_deg: 10.5002").replace("  files: [reproduce/run.py]\n", ""))
    r = check(twin)
    assert r.ok
    dup = [c for c in r.checks if c.name == "near-duplicates"][0]
    assert dup.is_warning
    assert "similar wording" in dup.message and "arcsec" in dup.message
    assert "near-duplicates" not in names(r)  # advisory only


def test_shared_specific_identifier_is_flagged(registry, check):
    for rel in ("findings/astronomy/test-fake-astro-transit.md", "findings/computing/test-fake-comp-sort.md"):
        path = registry / rel
        path.write_text(path.read_text().replace("status: candidate", "status: candidate\nexternal_ids:\n  doi: 10.1234/fake.9\n  hf: datasets/fake/shared"))
    r = check(registry / "findings/computing/test-fake-comp-sort.md")
    dup = [c for c in r.checks if c.name == "near-duplicates"][0]
    assert dup.is_warning and "external_ids.doi" in dup.message
    assert "external_ids.hf" not in dup.message  # collections are often shared
