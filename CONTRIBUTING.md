# Contributing to NAME

There are two kinds of contributions:

- **Entries** (findings, follow-ups, challenges): see [docs/SUBMIT.md](docs/SUBMIT.md) and
  [docs/POLICY.md](docs/POLICY.md).
- **Code and documentation** (checker, verifiers, schemas, site, docs): this file.

Keep entry pull requests and code pull requests separate; CI rejects a submission that also
changes other files.

## Ground rules

- [SPEC.md](SPEC.md) is the contract between the parts of the repository. A change to the
  schemas, the layout or the review states starts with a change to SPEC.md, in the same
  pull request.
- Simple first: few required fields, clear error messages, no extra machinery.
- Write original code and text. Do not copy from projects whose licence does not allow it.
- Never hardcode the list of domains: read `domains/*.yml`.
- English for code, comments and documentation.

## Layout of the checker

```
schema/                       finding, follow-up, challenge, domain and dataset JSON Schemas
domains/<slug>.yml            domain definitions (validated by schema/domain.schema.json)
datasets/<slug>.yml           open datasets catalogue (validated by check.py)
verifiers/sync_schema.py      writes the per-domain blocks into schema/finding.schema.json
verifiers/check.py            CLI: check one or more entries
verifiers/build_verification.py   writes site/src/data/verification.json on main
verifiers/pr_policy.py        pull-request policy + entry checks, used by CI
verifiers/timestamps.py       OpenTimestamps proofs in timestamps/ (main branch only)
verifiers/common/             shared checks, prior-art search, duplicates, reports
verifiers/<module>/verify.py  domain verifiers (astronomy, basic, earth-observation, open, mathematics)
verifiers/tests/              pytest suite; fixtures are fake data and never go in findings/
.github/workflows/            validate.yml, pr-comment.yml (PRs, read-only code run);
                              timestamps.yml (main + daily, the only one that writes); site.yml
```

## Running the tests

```bash
uv run --project verifiers pytest verifiers/tests -q
```

No network is needed: prior-art tests use canned responses.

## Adding a domain

1. Add `domains/<slug>.yml` with `slug`, `name`, `description`, `verifier` and `sensitive`
   (and `policy`, `review_flags` for sensitive domains). The tests validate it.
2. Set `verifier: none` (common checks only), `verifier: basic`
   (reproduce command and files), or the name of a new module.
3. Run `uv run verifiers/sync_schema.py` to add the domain's optional block to the published
   `schema/finding.schema.json` (the tests fail until you do; the site workflow also runs it).
   The checker, CI and the site read the directory; nothing else changes.

## Writing a domain verifier

A domain verifier is a script `verifiers/<module>/verify.py` that the checker runs as

```bash
python verifiers/<module>/verify.py <path/to/finding.md> --json
```

after the schema has passed. It prints one JSON object on stdout:

```json
{
  "ok": true,
  "checks": [
    {"name": "coordinates", "ok": true, "message": "ICRS position 10.5, -20.25 deg."},
    {"name": "epoch", "ok": false, "message": "epoch not recognised", "severity": "warning"}
  ]
}
```

- `ok` is `false` when the finding is wrong for this domain. That is a hard failure.
- `proved` is optional and true only when the verifier checked a formal proof of the claim (today:
  Lean, in mathematics). Everything else is a consistency check: it never says a result is right.
- Each check has a `name`, `ok` and a human-readable `message`. `severity` is optional:
  `error` (default for a failed check), `warning`, `review` (needs a human, never blocks
  automatically) or `info`.
- A crash, a timeout (`verifier_timeout_seconds` in the domain file) or invalid JSON is reported
  as a warning; it does not block the pull request.
- Exit code 0 when `ok` is true, 1 otherwise. Without `--json`, print a readable report.

[`verifiers/common/verifier_api.py`](verifiers/common/verifier_api.py) implements this interface
in a few lines; see `verifiers/basic/verify.py` for a short example. A verifier may use other
tools (for example Lean), as long as the CI workflows install them.

## Licences

Code is MIT ([LICENSE](LICENSE)). Entries are CC BY 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)).
By opening a pull request you agree to publish your contribution under these licences.
