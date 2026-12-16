"""Each bad fixture fails with a specific, readable hard failure."""

import pytest
from conftest import add_entry, names

CASES = [
    ("finding", "astronomy/test-fake-missing-model.md", "schema", "agents[0].model"),
    ("finding", "astronomy/test-fake-wrong-name.md", "file-name", "must equal the id"),
    ("finding", "astronomy/test-fake-local-path.md", "local-paths", "/Users/fake-user"),
    ("finding", "astronomy/test-fake-email.md", "emails", "someone.fake@example.org"),
    ("finding", "astronomy/test-fake-future-date.md", "dates", "in the future"),
    ("finding", "astronomy/test-fake-bad-object.md", "object-type", "flying-teapot"),
    ("finding", "astronomy/test-fake-missing-file.md", "assets", "reproduce/run.py"),
    ("finding", "astronomy/test-fake-bad-ra.md", "schema", "astronomy.ra_deg"),
    ("finding", "astronomy/test-fake-unknown-challenge.md", "challenge", "test-fake-no-such-challenge"),
    ("finding", "astronomy/test-fake-wrong-block.md", "schema", "'earth-observation' block is only allowed"),
    ("finding", "astronomy/test-fake-bad-yaml.md", "frontmatter", "not valid YAML"),
    ("finding", "open/test-fake-open-no-field.md", "schema", "missing required field 'field'"),
    ("finding", "earth-observation/test-fake-eo-bad-bbox.md", "location", "outside"),
    ("finding", "nowhere/test-fake-unknown-domain.md", "domain", "Unknown domain 'nowhere'"),
    ("followup", "test-fake-missing-parent/test-fake-orphan.md", "parent", "does not exist"),
    ("challenge", "astronomy/test-fake-bad-challenge.md", "schema", "starter, intermediate, hard"),
]


@pytest.mark.parametrize("kind,rel,check_name,text", CASES, ids=[c[1] for c in CASES])
def test_bad_fixture(registry, check, kind, rel, check_name, text):
    path = add_entry(registry, kind, rel)
    r = check(path)
    assert not r.ok
    assert check_name in names(r), [(c.name, c.message) for c in r.failures]
    messages = " ".join(c.message for c in r.failures if c.name == check_name)
    assert text in messages, messages


def test_duplicate_id_across_domains(registry, check):
    src = registry / "findings/astronomy/test-fake-astro-transit.md"
    other = registry / "findings/open/test-fake-astro-transit.md"
    other.write_text(src.read_text().replace("domain: astronomy", "domain: open\nfield: x-test"))
    r = check(src)
    assert "unique-id" in names(r)


def _write_with(registry, extra_body: str) -> object:
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text() + "\n" + extra_body + "\n")
    return path


def test_secrets_are_hard_failures(registry, check):
    # Built at runtime so that no token-shaped string is stored in the repository.
    token = "ghp" + "_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    r = check(_write_with(registry, f"Use token {token} to download."))
    assert "secrets" in names(r)
    assert token not in " ".join(c.message for c in r.checks)  # redacted in the report


def test_secret_in_reproduce_script(registry, check):
    script = registry / "findings/astronomy/test-fake-astro-transit/reproduce/run.py"
    script.write_text('API_KEY = "' + "sk-" + "ant-" + "x" * 30 + '"\n')
    assert "secrets" in names(check(registry / "findings/astronomy/test-fake-astro-transit.md"))


def test_windows_path(registry, check):
    r = check(_write_with(registry, "Data was in C:\\Users\\fake\\data.csv before upload."))
    assert "local-paths" in names(r)


def test_urls_with_home_segment_are_not_local_paths(registry, check):
    r = check(_write_with(registry, "See [the page](https://example.org/home/page) and https://example.org/Users/list."))
    assert "local-paths" not in names(r)


def test_malformed_link(registry, check):
    r = check(_write_with(registry, "See [this](https:/broken) for details."))
    assert "links" in names(r)


def test_relative_link_must_exist(registry, check):
    r = check(_write_with(registry, "See [the script](test-fake-astro-transit/reproduce/missing.py)."))
    assert "links" in names(r)


def test_relative_link_to_existing_asset(registry, check):
    r = check(_write_with(registry, "See [the script](test-fake-astro-transit/reproduce/run.py)."))
    assert "links" not in names(r)


def test_mailto_author_url_is_allowed(registry, check):
    r = check(registry / "findings/open/test-fake-open-result.md")
    assert "emails" not in names(r)


def test_asset_path_with_id_prefix_is_explained(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("files: [reproduce/run.py]", "files: [test-fake-astro-transit/reproduce/run.py]"))
    r = check(path)
    assert any(c.name == "assets" and "write 'reproduce/run.py'" in c.message for c in r.failures)


def test_path_traversal_is_rejected(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("files: [reproduce/run.py]", "files: [reproduce/../../../SPEC.md]"))
    assert "schema" in names(check(path))


def _image(registry, name: str, data: bytes) -> object:
    folder = registry / "findings/astronomy/test-fake-astro-transit/images"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(data)
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("tags:", f"images:\n  - path: images/{name}\n    caption: Fake plot\ntags:"))
    return path


def test_valid_png(registry, check):
    r = check(_image(registry, "plot.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 100))
    assert r.ok, [c.message for c in r.failures]


def test_image_too_large(registry, check):
    r = check(_image(registry, "plot.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 300_001))
    assert "sizes" in names(r)


def test_fake_image_content(registry, check):
    r = check(_image(registry, "plot.webp", b"not really an image"))
    assert "image-formats" in names(r)


def test_asset_too_large(registry, check):
    (registry / "findings/astronomy/test-fake-astro-transit/reproduce/data.csv").write_bytes(b"1,2\n" * 300_000)
    r = check(registry / "findings/astronomy/test-fake-astro-transit.md")
    assert "sizes" in names(r)


def test_duplicate_yaml_key(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("status: candidate", "status: candidate\nstatus: confirmed"))
    r = check(path)
    assert "frontmatter" in names(r)
    assert "duplicate key 'status'" in r.failures[0].message


def test_missing_frontmatter(registry, check):
    path = registry / "findings/astronomy/test-fake-plain.md"
    path.write_text("# Just a title\n")
    r = check(path)
    assert r.failures[0].name == "frontmatter"
    assert "must start with a line containing only '---'" in r.failures[0].message


def test_withdrawn_needs_reason(registry, check):
    path = registry / "findings/astronomy/test-fake-astro-transit.md"
    path.write_text(path.read_text().replace("status: candidate", "status: withdrawn"))
    r = check(path)
    assert any("withdrawn_reason" in c.message for c in r.failures)


def test_refutation_needs_evidence(registry, check):
    path = registry / "followups/test-fake-astro-transit/test-fake-replication.md"
    text = path.read_text().replace("kind: replication", "kind: refutation")
    text = text.split("evidence:")[0] + "---\nBody of a fake refutation.\n"
    path.write_text(text)
    r = check(path)
    assert any("evidence" in c.message for c in r.failures), [c.message for c in r.failures]


def test_followup_parent_checked_on_base_ref(registry, check):
    # Not a git repository: the checker warns and falls back to the working tree.
    r = check(registry / "followups/test-fake-astro-transit/test-fake-replication.md", base_ref="origin/main")
    assert r.ok
    assert any(c.name == "parent" and c.is_warning for c in r.checks)
