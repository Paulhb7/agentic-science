"""Repository-level contracts: domains, schemas, template, CLI, policy and the site data build."""

import json
import subprocess
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from build_verification import build
from common.load import CODE_ROOT, load_domains, load_schema, parse_markdown
from pr_policy import Unit, classify, evaluate_policy


def test_domain_files_are_valid():
    schema = load_schema("domain")
    Draft202012Validator.check_schema(schema)
    files = sorted((CODE_ROOT / "domains").glob("*.yml"))
    assert len(files) >= 12
    for path in files:
        data = yaml.safe_load(path.read_text())
        errors = [e.message for e in Draft202012Validator(schema).iter_errors(data)]
        assert not errors, (path.name, errors)
        assert data["slug"] == path.stem
        if data["sensitive"]:
            assert data.get("policy"), f"{path.name}: sensitive domains need a policy"


def test_domain_verifier_modules_exist():
    for slug, dom in load_domains().items():
        module = dom["verifier"]
        if module in ("none", "mathematics"):  # mathematics is maintained separately; missing = a warning
            continue
        assert (CODE_ROOT / "verifiers" / module / "verify.py").is_file(), slug


def test_review_flag_terms_compile():
    import re
    for dom in load_domains().values():
        for flag in dom.get("review_flags") or []:
            for term in flag["terms"]:
                re.compile(term)


def test_schemas_are_valid_and_share_definitions():
    schemas = {k: load_schema(k) for k in ("finding", "followup", "challenge")}
    for s in schemas.values():
        Draft202012Validator.check_schema(s)
    finding_defs = schemas["finding"]["$defs"]
    for kind in ("followup", "challenge"):
        for name, definition in schemas[kind]["$defs"].items():
            assert definition == finding_defs[name], f"{kind}.$defs.{name} drifted from finding.schema.json"


def test_required_fields_match_spec():
    required = set(load_schema("finding")["required"])
    assert required == {"id", "title", "summary", "claim", "domain", "status", "discovered_at", "autonomy",
                        "authors", "agents", "data", "reproduce", "prior_art"}


def test_template_keys_are_in_schema():
    meta, body, _ = parse_markdown((CODE_ROOT / "templates" / "finding.md").read_text())
    props = load_schema("finding")["properties"]
    assert set(meta) <= set(props), set(meta) - set(props)
    assert "prior" in body.lower()


def test_cli_exit_codes_and_json(registry):
    good = registry / "findings/astronomy/test-fake-astro-transit.md"
    cli = [sys.executable, str(CODE_ROOT / "verifiers" / "check.py"), "--offline"]
    ok = subprocess.run(cli + [str(good), "--json"], capture_output=True, text=True)
    assert ok.returncode == 0, ok.stderr
    data = json.loads(ok.stdout)
    assert data["ok"] and data["proved"] is False
    good.write_text(good.read_text().replace("discovered_at: 2026-12-01", "discovered_at: 2999-12-01"))
    bad = subprocess.run(cli + [str(good)], capture_output=True, text=True)
    assert bad.returncode == 1
    assert "FAIL" in bad.stdout and "not the science" not in bad.stdout


def test_build_verification(registry):
    data = build(registry, network=False)
    assert set(data) == {"test-fake-astro-transit", "test-fake-comp-sort", "test-fake-eo-glacier",
                         "test-fake-math-bound", "test-fake-open-result"}
    assert data["test-fake-astro-transit"]["ok"]
    for v in data.values():
        assert v["proved"] is False
        assert v["checked_at"].endswith("Z")
        # a search that did not run is never reported as passed
        assert not any(c["name"] == "prior-art" and c["ok"] for c in v["checks"])
        assert isinstance(v["checks"], list)


def test_classify_paths():
    assert classify("findings/astronomy/abc-def.md") == Unit("finding", "findings/astronomy/abc-def.md")
    assert classify("findings/astronomy/abc-def/images/x.webp") == Unit("finding", "findings/astronomy/abc-def.md")
    assert classify("followups/abc-def/my-note.md") == Unit("follow-up", "followups/abc-def/my-note.md")
    assert classify("challenges/biology/ch-one.md") == Unit("challenge", "challenges/biology/ch-one.md")
    assert classify("site/src/pages/index.astro") is None
    assert classify("findings/README.md") is None


def test_policy_one_entry_per_pr():
    errors, *_ = evaluate_policy([("A", "findings/astronomy/one-a.md"), ("A", "findings/open/two-b.md")], 1)
    assert any("2 entries" in e for e in errors)


def test_policy_entry_with_assets_is_one_entry():
    errors, _, units, added = evaluate_policy([("A", "findings/astronomy/one-a.md"),
                                               ("A", "findings/astronomy/one-a/images/p.webp")], 1)
    assert not errors and len(units) == 1 and added == {"findings/astronomy/one-a.md"}


def test_policy_no_deletions():
    errors, *_ = evaluate_policy([("D", "findings/astronomy/one-a.md")], 1)
    assert any("withdrawn" in e for e in errors)


def test_policy_no_mixed_changes():
    errors, *_ = evaluate_policy([("A", "findings/astronomy/one-a.md"), ("M", "verifiers/check.py")], 1)
    assert any("separate pull request" in e for e in errors)


def test_policy_open_pr_limit():
    assert evaluate_policy([("A", "findings/astronomy/one-a.md")], 5)[0] == []
    assert evaluate_policy([("A", "findings/astronomy/one-a.md")], 6)[0]


def test_policy_code_only_pr():
    errors, notes, units, _ = evaluate_policy([("M", "README.md")], None)
    assert not errors and not units and "code or documentation" in notes[0]
