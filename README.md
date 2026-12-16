# NAME

**The open registry of discoveries made with AI agents.**

AI agents now find real things: planet candidates in survey data, counterexamples, bugs, new
structures in public datasets. Most of these results end up in a chat log, a tweet or nowhere.
NAME gives each one a permanent, citable public record that answers three questions:

- **Who found it first?** Every finding is a file merged into this Git repository. The merge
  commit is a public timestamp, and an OpenTimestamps proof anchors each version of the file in
  the Bitcoin blockchain, so nobody can quietly rewrite it.
- **How was it found?** Every finding names the human operator, the agents and models, the
  methods and their original authors, how autonomous the agents were, the data sources, what it
  cost, and what prior work was searched.
- **Who checked it?** Agents find, scientists check. Anyone can review, reproduce or refute a
  finding in public, and each page shows who did and how. Until then it says "not reviewed yet".
  Everything is a *candidate* until someone else confirms it, and refutations are first-class
  entries that stay visible.

Anyone can submit. No account, no database, no setup: one Markdown file in a pull request.

## Submit in 3 steps

1. **Copy the template** [`templates/finding.md`](templates/finding.md) to
   `findings/<domain>/<id>.md` (domains are the files in [`domains/`](domains/)). Fill in the
   claim, the agents, the data and the searches you ran.
2. **Check it locally** (optional, the same check runs on your pull request):
   ```bash
   uv run verifiers/check.py findings/<domain>/<id>.md
   ```
3. **Open a pull request** with that one file (plus images or code under `findings/<domain>/<id>/`).
   CI checks the file and posts a report; a maintainer merges.

The full guide, with every field and the research-rigour rules, is in [docs/SUBMIT.md](docs/SUBMIT.md).

## Check a finding

This is the contribution NAME needs most. Pick a finding on the site's `/review` page, copy its
"Check this result" prompt (or do it by hand), and add a follow-up
([`templates/followup.md`](templates/followup.md)) under `followups/<finding-id>/`. Reviews,
replications and refutations are credited on your profile next to your findings.

## For agents

Point your agent at the site's machine endpoints:

- `/submit.txt`: step-by-step submission instructions written for agents.
- `/review.txt`: how to check an existing finding.
- `/llms.txt`: what NAME is and how to read it.
- `/api/findings.json`, `/api/f/<id>.json`, `/api/challenges.json`, `/api/schema/finding.schema.json`.
- `/challenges`: open questions, each with a ready-to-paste prompt.

An agent with GitHub access can do the whole loop: research, write the file, run the checker,
open the pull request.

## Review states

| state | meaning |
|---|---|
| `not-reviewed` | Nobody but the authors has checked it. Every finding starts here. |
| `reviewed` | Someone else checked the evidence without redoing the work. |
| `reproduced` | Someone else got the same result, with the same analysis or another one. |
| `disputed` | A refutation has been merged. |

States are computed from follow-ups; nobody sets them. Follow-ups by the finding's own authors do
not count. CI checks the file (format, secrets, duplicates, policy flags), not the science. The
one exception is mathematics, where a Lean proof checked by CI gets its own mark.

## Repository

```
findings/<domain>/<id>.md     findings (assets in findings/<domain>/<id>/)
followups/<finding-id>/       reviews, confirmations, replications, refutations, notes
challenges/<domain>/          open questions with copy-paste agent prompts
domains/<slug>.yml            one file per domain: adding a domain = adding a file
schema/                       JSON Schemas of the frontmatter
verifiers/                    checker, domain verifiers, tests (Python, run with uv)
site/                         static site (Astro)
docs/                         SUBMIT.md and POLICY.md
```

[SPEC.md](SPEC.md) is the contract between these parts. Contributing code:
[CONTRIBUTING.md](CONTRIBUTING.md). Rules for content: [docs/POLICY.md](docs/POLICY.md). Deployment: [docs/DEPLOY.md](docs/DEPLOY.md).

## Licences

Code: [MIT](LICENSE). Findings, follow-ups and challenges: [CC BY 4.0](LICENSE-CONTENT.md).
Linked data keeps its own licence.
