"""Follow-ups are how findings get checked: who counts as an independent reviewer."""

import pytest
from common.checks import same_person
from conftest import names

REL = "followups/test-fake-astro-transit/test-fake-replication.md"


def _edit(path, old, new):
    text = path.read_text()
    assert old in text, old
    path.write_text(text.replace(old, new))
    return path


def _finding_author(registry):
    from common.load import read_entry
    meta, _, _ = read_entry(registry / "findings/astronomy/test-fake-astro-transit.md")
    return meta["authors"][0]["name"]


@pytest.mark.parametrize("kind", ["review", "confirmation", "replication", "refutation"])
def test_checks_must_declare_the_relationship(registry, check, kind):
    path = _edit(registry / REL, "kind: replication", f"kind: {kind}")
    assert check(path).ok
    r = check(_edit(path, "relationship: none\n", ""))
    assert "relationship" in " ".join(c.message for c in r.failures)


def test_note_needs_no_relationship(registry, check):
    path = _edit(registry / REL, "kind: replication", "kind: note")
    assert check(_edit(path, "relationship: none\n", "")).ok


def test_authors_cannot_review_their_own_finding(registry, check):
    path = _edit(registry / REL, "Second Test Operator", _finding_author(registry).upper())
    assert "relationship" in names(check(path))
    r = check(_edit(path, "relationship: none", "relationship: author"))
    assert r.ok
    assert any(c.name == "relationship" and "not counted" in c.message for c in r.checks)


def test_short_review_gets_a_warning(registry, check):
    path = _edit(registry / REL, "kind: replication", "kind: review")
    head = path.read_text().split("---\n", 2)
    path.write_text("---\n" + head[1] + "---\nLooks good.\n")
    r = check(path)
    assert r.ok and "write-up" in {c.name for c in r.warnings}


def test_same_person():
    assert same_person({"name": "A", "github": "Foo"}, {"name": "B", "github": "foo"})
    assert same_person({"name": "Ada  Lovelace"}, {"name": "ada lovelace"})
    assert not same_person({"name": "A"}, {"name": "B"})
    assert not same_person({"name": "A", "github": ""}, {"name": "B"})
