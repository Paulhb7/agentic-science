"""Every good fixture passes."""

import pytest
from conftest import names

GOOD = [
    "findings/astronomy/test-fake-astro-transit.md",
    "findings/computing/test-fake-comp-sort.md",
    "findings/earth-observation/test-fake-eo-glacier.md",
    "findings/open/test-fake-open-result.md",
]


@pytest.mark.parametrize("rel", GOOD)
def test_good_findings(registry, check, rel):
    r = check(registry / rel)
    assert r.ok, [c.message for c in r.failures]
    assert not r.proved  # only a formal proof sets it
    assert not r.warnings or {c.name for c in r.warnings} <= {"environment", "write-up"}


def test_earth_observation_domain_checks(registry, check):
    # the glacier fixture has a valid bbox and a data URL
    r = check(registry / "findings/earth-observation/test-fake-eo-glacier.md")
    assert r.ok
    assert {c.name for c in r.checks if c.group == "domain" and c.ok} >= {"location", "data-sources"}


def test_mathematics_without_verifier_module_is_not_proved(registry, check, tmp_path):
    empty = tmp_path / "no-verifiers"
    empty.mkdir()
    r = check(registry / "findings/mathematics/test-fake-math-bound.md", verifiers_dir=empty)
    assert r.ok
    assert not r.proved
    assert any(c.name == "domain-verifier" and c.is_warning for c in r.checks)


def test_good_followup(registry, check):
    r = check(registry / "followups/test-fake-astro-transit/test-fake-replication.md")
    assert r.ok, [c.message for c in r.failures]
    assert r.kind == "followup"
    assert any(c.name == "relationship" and c.ok for c in r.checks)


def test_good_challenge(registry, check):
    r = check(registry / "challenges/astronomy/test-fake-challenge.md")
    assert r.ok, [c.message for c in r.failures]
    assert r.kind == "challenge"
    assert not r.warnings


def test_finding_answering_existing_challenge(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("status: candidate", "status: candidate\nchallenge: test-fake-challenge"))
    r = check(path)
    assert r.ok
    assert any(c.name == "challenge" and c.ok for c in r.checks)


def test_new_finding_must_be_candidate(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("status: candidate", "status: confirmed"))
    assert check(path).ok  # an existing finding may be confirmed by maintainers
    assert "status" in names(check(path, is_new=True))
