"""Methods and credit, autonomy, the datasets catalogue, and domain blocks in the published schema."""

import json
import re

import yaml
from jsonschema import Draft202012Validator

from common.load import CODE_ROOT, load_domains, parse_markdown
from conftest import names
from pr_policy import Unit, classify, evaluate_policy
from sync_schema import render

FINDING = "findings/astronomy/test-fake-astro-transit.md"


def _edit(path, old, new):
    text = path.read_text()
    assert old in text, old
    path.write_text(text.replace(old, new, 1))
    return path


def _raw(name):
    return json.loads((CODE_ROOT / "schema" / f"{name}.schema.json").read_text())


def _meta(registry, rel=FINDING):
    return parse_markdown((registry / rel).read_text())[0]


# ------------------------------------------------------------------ autonomy

def test_autonomy_is_required(registry, check):
    path = _edit(registry / FINDING, "autonomy: human-agent\n", "")
    r = check(path)
    assert any("missing required field 'autonomy'" in c.message for c in r.failures)


def test_autonomy_values(registry, check):
    path = _edit(registry / FINDING, "autonomy: human-agent", "autonomy: mostly-agentic")
    assert any("fully-agentic, human-agent, human" in c.message for c in check(path).failures)


# ------------------------------------------------------------------ methods

def test_methods_missing_is_a_warning(registry, check):
    path = registry / FINDING
    text = path.read_text()
    start, end = text.index("methods:\n"), text.index("data:\n")
    path.write_text(text[:start] + text[end:])
    r = check(path)
    assert r.ok
    assert "methods" in {c.name for c in r.warnings}


def test_method_without_reference_or_maturity_is_a_warning(registry, check):
    path = _edit(registry / FINDING, "    reference: https://example.org/fake-method-paper\n", "")
    _edit(path, "    maturity: established\n", "")
    r = check(path)
    assert r.ok
    warned = {c.name: c.message for c in r.warnings}
    assert "Fictional box search" in warned["methods"]
    assert "Fictional box search" in warned["methods-maturity"]


def test_method_reference_formats(registry, check):
    for ref in ("10.1051/0004-6361:20020802", "arXiv:2002.00691", "astro-ph/0206099", "https://example.org/x"):
        path = registry / FINDING
        text = path.read_text()
        path.write_text(re.sub(r"reference: .*", f"reference: {ref}", text, count=1))
        assert check(path).ok, ref
    path.write_text(re.sub(r"reference: .*", "reference: Kovacs et al. 2002", path.read_text(), count=1))
    assert "schema" in names(check(path))


# ------------------------------------------------------------------ datasets catalogue

CATALOGUE = [
    {"id": "fake-archive", "name": "Fake archive", "provider": "Fictional observatory",
     "url": "https://example.org/archive", "access": "HTTP download, no account",
     "licence": "CC0-1.0", "description": "A fictional archive used only by the tests."},
]


def _catalogue(registry, slug="astronomy", items=CATALOGUE):
    folder = registry / "datasets"
    folder.mkdir(exist_ok=True)
    path = folder / f"{slug}.yml"
    path.write_text(yaml.safe_dump(items, sort_keys=False))
    return path


def test_valid_catalogue(registry, check):
    r = check(_catalogue(registry))
    assert r.ok, [c.message for c in r.failures]
    assert r.kind == "datasets"


def test_catalogue_errors(registry, check):
    bad = [dict(CATALOGUE[0], url="ftp://nope"), dict(CATALOGUE[0], description="x" * 300)]
    r = check(_catalogue(registry, items=bad))
    msgs = " ".join(c.message for c in r.failures)
    assert "[0].url" in msgs and "too long" in msgs and "Duplicate ids" in msgs


def test_catalogue_file_name_must_be_a_domain(registry, check):
    assert "domain" in names(check(_catalogue(registry, slug="nowhere")))


def test_catalogue_ids_unique_across_files(registry, check):
    _catalogue(registry)
    assert "unique-id" in names(check(_catalogue(registry, slug="physics")))


def test_finding_and_challenge_dataset_refs(registry, check):
    _catalogue(registry)
    path = _edit(registry / FINDING, "data:\n", "datasets: [fake-archive]\ndata:\n")
    assert check(path).ok
    _edit(path, "datasets: [fake-archive]", "datasets: [fake-archive, no-such-dataset]")
    assert any("no-such-dataset" in c.message for c in check(path).failures)
    ch = _edit(registry / "challenges/astronomy/test-fake-challenge.md", "data:\n", "datasets: [fake-archive]\ndata:\n")
    assert check(ch).ok


def test_policy_allows_catalogue_edit_with_one_entry():
    assert classify("datasets/astronomy.yml") == Unit("datasets", "datasets/astronomy.yml")
    errors, *_ = evaluate_policy([("A", "challenges/astronomy/c-one.md"), ("M", "datasets/astronomy.yml")], 1)
    assert errors == []
    errors, *_ = evaluate_policy([("D", "datasets/astronomy.yml")], 1)
    assert errors


# ------------------------------------------------------------------ published schema

def test_published_schema_is_in_sync_with_domains():
    current, wanted = render()
    assert current == wanted, "run: uv run verifiers/sync_schema.py"


def test_raw_schema_accepts_every_domain_block(registry):
    raw = Draft202012Validator(_raw("finding"))
    meta = _meta(registry, "findings/open/test-fake-open-result.md")
    for slug, dom in load_domains().items():
        if slug in ("astronomy", "mathematics"):
            continue
        m = dict(meta, domain=slug, field="x-test", **{dom.get("fields") or slug: {"anything": [1, 2]}})
        assert not list(raw.iter_errors(m)), slug


def test_raw_schema_rejects_block_of_another_domain(registry, check):
    raw = Draft202012Validator(_raw("finding"))
    meta = dict(_meta(registry), biology={"organism": "fictional"})
    assert list(raw.iter_errors(meta))
    path = _edit(registry / FINDING, "astronomy:\n", "biology:\n  organism: fictional\nastronomy:\n")
    assert any("'biology' block is only allowed" in c.message for c in check(path).failures)


def test_raw_schemas_accept_new_fields(registry):
    meta = _meta(registry)
    assert {"methods", "autonomy", "autonomy_note"} <= set(meta)
    meta["datasets"] = ["fake-archive"]
    assert not list(Draft202012Validator(_raw("finding")).iter_errors(meta))
    ch = _meta(registry, "challenges/astronomy/test-fake-challenge.md")
    ch["datasets"] = ["fake-archive"]
    assert not list(Draft202012Validator(_raw("challenge")).iter_errors(ch))
    fu = _meta(registry, "followups/test-fake-astro-transit/test-fake-replication.md")
    fu["methods"] = [{"name": "Fictional re-analysis", "agent_built": True, "maturity": "agent-built"}]
    assert not list(Draft202012Validator(_raw("followup")).iter_errors(fu))
