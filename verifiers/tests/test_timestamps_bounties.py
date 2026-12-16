"""OpenTimestamps helper (with a fake `ots`, no network) and challenge bounties."""

import hashlib
import json
import subprocess
from pathlib import Path

import timestamps
from conftest import names

CHALLENGE = "challenges/astronomy/test-fake-challenge.md"
BOUNTY = """bounty:
  sponsor: Fictional Sponsor
  sponsor_url: https://example.org/sponsor
  amount: 100
  currency: USD
  kind: cash
  condition: Paid only after independent confirmation of the result, never for a submission.
  contact_url: https://example.org/terms
"""


class FakeOts:
    """Stands in for the ots CLI: `stamp` writes FILE.ots, `info` reports the configured state."""

    def __init__(self, anchored=()):
        self.anchored = set(anchored)
        self.calls = []

    def __call__(self, cmd, **kw):
        self.calls.append(cmd[1])
        if cmd[1] == "stamp":
            for f in cmd[2:]:
                Path(f + ".ots").write_bytes(b"fake proof")
        out = ""
        if cmd[1] == "info":
            digest = Path(cmd[2]).stem
            out = "verify BitcoinBlockHeaderAttestation(901234)\n" if digest in self.anchored else "verify PendingAttestation('x')\n"
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")


def test_stamp_status_and_idempotence(registry, monkeypatch):
    monkeypatch.setattr(timestamps, "ots_command", lambda: ["ots"])
    finding = registry / "findings/astronomy/test-fake-astro-transit.md"
    followup = registry / "followups/test-fake-astro-transit/test-fake-replication.md"
    fake = FakeOts()
    created = timestamps.stamp(registry, [finding, followup], run=fake)
    digest = hashlib.sha256(finding.read_bytes()).hexdigest()
    assert registry / f"timestamps/test-fake-astro-transit/{digest}.ots" in created
    assert any("timestamps/test-fake-astro-transit/test-fake-replication/" in p.as_posix() for p in created)
    assert timestamps.stamp(registry, [finding], run=fake) == []  # same content: no new proof

    fake.anchored.add(digest)
    out = registry / "timestamps.json"
    data = timestamps.status(registry, out, run=fake, lookup=lambda h: 1_800_000_000)
    rec = data["test-fake-astro-transit"]
    assert rec == {"sha256": digest, "state": "bitcoin", "block_height": 901234, "block_time": 1_800_000_000,
                   "proof_path": f"timestamps/test-fake-astro-transit/{digest}.ots", "matches_current": True}
    assert data["test-fake-astro-transit/test-fake-replication"]["state"] == "pending"
    assert json.loads(out.read_text()) == data

    finding.write_text(finding.read_text() + "\nEdited.\n")  # a new version needs a new proof
    assert len(timestamps.stamp(registry, [finding], run=fake)) == 1


def test_bounty_with_confirmation_condition(registry, check):
    path = registry / CHALLENGE
    path.write_text(path.read_text().replace("status: open\n", "status: open\n" + BOUNTY))
    r = check(path)
    assert r.ok, [c.message for c in r.failures]
    assert any(c.name == "bounty" and c.ok for c in r.checks)


def test_bounty_must_be_confirmation_only(registry, check):
    path = registry / CHALLENGE
    bad = BOUNTY.replace("Paid only after independent confirmation of the result, never for a submission.",
                         "Paid to the first submission that passes CI.")
    path.write_text(path.read_text().replace("status: open\n", "status: open\n" + bad))
    r = check(path)
    assert "bounty" in names(r)


def test_bounty_fields_required(registry, check):
    path = registry / CHALLENGE
    path.write_text(path.read_text().replace("status: open\n", "status: open\nbounty:\n  sponsor: Someone\n"))
    assert any("bounty.amount" in c.message for c in check(path).failures)
