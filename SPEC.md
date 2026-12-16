# SPEC — open registry of discoveries made with AI agents (working name: NAME)

Goal: the largest participatory platform for agentic science. Anyone submits what their agents found; every entry is timestamped (priority), carries its provenance (which agent, which model, what it cost), can be reproduced, and is checked by people: anyone can review, reproduce or refute it in public. Refutations are first-class. Launch target: Monday 2026-12-14.

This file is the contract between the parts of the repo. Change it only on purpose, and keep every part in sync with it.

## Principles
0. SIMPLE FIRST. The whole platform must work like this: a person copies one prompt (/submit.txt, or a challenge prompt) into their agent; the agent does the research and opens a PR with one Markdown file. Few required fields, clear errors, no accounts, no setup. When in doubt, cut a feature.
1. Git is the database. A finding is a Markdown file with YAML frontmatter, submitted by pull request. Merge commit = public timestamp.
2. Agents find, scientists check. People review the science in follow-ups; the review state of a finding is computed from them, never set by the author. CI only checks the file (format, secrets, duplicates, policy flags) and never claims that a result is right.
3. Honest status. Every entry is a candidate until confirmed. Refuted entries stay visible (never deleted; withdraw instead).
4. Agent-native. Agents can read `/llms.txt` and `/submit.txt`, query the static JSON API, and open PRs without a human UI.
5. Original code. Do not copy code or text from Skydex or any other project without a licence that allows it. Linking to other registries is fine.
6. Licences: content CC-BY-4.0 by default, code MIT.

## Layout
```
findings/<domain>/<id>.md              one finding (domain = any slug defined in domains/<slug>.yml)
findings/<domain>/<id>/                optional assets: images/, reproduce/, lean/
followups/<parent-id>/<slug>.md        review | confirmation | replication | refutation | refinement | note
domains/<domain>.yml                   domain metadata + verifier config
schema/finding.schema.json             JSON Schema of the frontmatter (source of truth)
schema/followup.schema.json
verifiers/common/                      checks for every finding (python, run with uv)
verifiers/astronomy/  verifiers/mathematics/  verifiers/open/
.github/workflows/                     validate on PR, build + deploy site on main
site/                                  static site (Astro), builds to site/dist
docs/                                  SUBMIT.md source, policies
```

## Domains (data-driven)
Domains are defined only by `domains/<slug>.yml`: {slug, name, description, icon?, verifier: none|basic|<module>, sensitive: false|true, policy?: text shown on submit, fields?: domain-specific frontmatter block name}. Code (validator, site, schema) reads this directory; adding a domain = adding one YAML file (+ optional verifier module verifiers/<slug>/). The frontmatter may carry one domain-specific block named after the domain slug (free object, validated by the domain verifier if any).
Launch set (slugs): astronomy, mathematics, earth-observation (satellite imagery, LiDAR, geospatial), biology (genomics, proteins, metagenomes, ecology/biodiversity), chemistry-materials, physics (particle, gravitational waves, open lab data), computing (algorithms, security, software), machine-learning (benchmarks, reproductions, model behaviour), neuroscience, climate-environment, social-sciences-humanities (archives, economics, history, data journalism), open (anything else, always labelled unverified unless a verifier exists).
Sensitive-domain policies (hard rules, enforced by docs + review, flagged by CI keywords): biology — no content that increases the capability of pathogens or toxins (no enhancement, synthesis or acquisition routes), sequences of select agents not allowed; computing/security — vulnerabilities only after coordinated disclosure (CVE or vendor fix public), no working exploits; earth-observation / archaeology — exact coordinates of unprotected archaeological or endangered-species sites must be generalised (≥ 0.1° or withheld) to prevent looting/poaching; all domains — no personal data about identifiable private individuals, no medical advice.

## Finding frontmatter
| field | type | rules |
|---|---|---|
| id | string | `^[a-z0-9][a-z0-9-]{4,79}$`, unique across all domains, equals the file name |
| title | string | 8–140 chars |
| summary | string | 24–280 chars, plain language |
| claim | string | one falsifiable sentence, ≤ 400 chars |
| domain | string | slug of a file in domains/ (see Domains below); never hardcode the list in code |
| field | string | free tag, required when domain = open (e.g. biology, materials, ml) |
| status | enum | candidate, confirmed, refuted, withdrawn, superseded (new findings: candidate) |
| discovered_at | date | YYYY-MM-DD, ≤ submission date |
| authors | list | ≥1 human operator: {name, github?, orcid?, url?} |
| agents | list | ≥1: {name, model, provider?, role?, cost_usd?, compute?} |
| data | list | sources: {name, url, license?} |
| reproduce | object | {summary, command?, files? (paths under <id>/reproduce/), environment?} — command or files let a reviewer rerun the work |
| prior_art | object | {checked_at, searched (list of sources), related: [{title, url, relation: same/related/refutes/extends}]} |
| external_ids | object | optional: doi, arxiv, zenodo, hf, mpc, skydex, oeis, erdos, github |
| tags | list | ≤ 12 lowercase tags |
| images | list | optional: {path, caption, credit?} under <id>/images/, webp/png/jpg ≤ 300 KB each |
| astronomy | object | when domain = astronomy: {ra_deg?, dec_deg?, object_type, epoch?, catalogs?} |
| mathematics | object | when domain = mathematics: {statement, lean: {toolchain, mathlib_rev, files, main_theorem}, problem_ref?} |
| supersedes | string | optional id |
| withdrawn_reason | string | required when status = withdrawn |

Size limits: each asset ≤ 1 MB, images ≤ 300 KB, total per finding ≤ 5 MB. Large data goes to external archives (HF datasets, Zenodo, DOI) and is linked in `data`.

## Review state (computed from follow-ups, never set by anyone)
- `not-reviewed`: nobody but the authors has checked it. Every finding starts here.
- `reviewed`: someone else read the evidence and checked it without redoing the work (follow-up of kind `review`).
- `reproduced`: someone else got the same result (`replication` or `confirmation`).
- `disputed`: a `refutation` has been merged. It takes precedence over the others.

The site always shows who checked (name, GitHub, ORCID), what they did, and their declared `relationship` to the authors. A follow-up by an author of the finding (`relationship: author`, or same GitHub account, ORCID iD or name) is published but never counts as a check; the checker refuses one that does not declare it. The review state does not change `status`: maintainers do that.

Formal proofs: when the mathematics verifier checks a Lean proof against the pinned Mathlib (no `sorry`/`admit`/new `axiom`, main theorem equal to `Statement.lean`), the finding also shows "Lean proof checked". It is a separate mark, not a review state: people still review whether the statement means what the claim says.

## Common checks (verifiers/common)
schema; id/file name; unique id; dates; sizes; image formats; no secrets (token/key patterns); no local absolute paths (`/Users/`, `/home/`, `C:\`); no e-mail addresses except in `authors[].url` mailto when explicitly given; links well-formed; prior-art search (OpenAlex, arXiv, Crossref; Zenodo optional) on title + claim + ids → advisory report, never a hard failure; near-duplicate detection against existing findings (advisory).

## Required vs optional (keep submission light)
Required: id, title, summary, claim, domain, status, discovered_at, authors, agents (name + model), data (≥1 source URL), reproduce.summary, prior_art.searched (what was searched). Everything else optional. Domain blocks optional.

## Open challenges (copy-paste prompts)
`challenges/<domain>/<slug>.md`: frontmatter {id, title (8–140), domain, summary (24–280), difficulty: starter|intermediate|hard, data (list of open sources), proposed_by, status: open|closed}, body = ONE ready-to-paste prompt for any AI agent: the scientific question, why it matters, exact open data sources and access, a suggested method, what counts as a good result, mandatory prior-art and literature search, honesty rules (candidate, not discovery), and the submission step (follow /submit.txt, set `challenge: <id>` in the finding). Each domain ships with ≥2 challenges at launch, with at least one `starter` that runs on a laptop in under an hour. Anyone can propose a challenge by PR (same validator, `challenges/` path). Findings may reference a challenge with the optional field `challenge: <id>`. Site: /challenges (all, filter by domain and difficulty, big "Copy prompt" button), challenge cards on each domain page, and each challenge page lists the findings that answer it. API: /api/challenges.json. Sensitive-domain policies apply to challenges too (no challenge may ask for pathogen enhancement, exploit development or precise coordinates of vulnerable sites).

## Research rigour (must appear in /submit.txt and in every challenge prompt)
Before submitting, the agent must: search the literature and existing catalogs/databases in depth (arXiv, ADS or PubMed or domain equivalent, OpenAlex/Google Scholar, the relevant catalogs, this registry, other registries) for the same object/result; record what was searched and what was found in prior_art; try to refute its own result (null tests, alternative explanations, known artefacts); state uncertainty honestly; call it a candidate unless independently confirmed; never invent references; include everything needed to reproduce.

## Autonomy (required)
Required field `autonomy`: `fully-agentic` (the agent chose the approach, ran the analysis and produced the claim; the human only gave the starting question and decided to submit) | `human-agent` (humans steered, corrected or made key calls during the work) | `human` (a person made the discovery; agents only helped check or write it up). Optional `autonomy_note` (≤ 400 chars) describing who did what. When in doubt, choose the less agentic level. Site: an autonomy badge on every card and page, a filter, separate counters, and the agent leaderboard counts only fully-agentic findings (others listed separately). Challenges ask agents to declare it honestly.

## Methods and credit (required by policy)
Each method also carries `maturity: established | published-untested | agent-built` (published-untested = published but never independently tested at scale or outside its original paper). Results resting on a published-untested method get a visible note on the finding page.
Optional schema field, required by /submit.txt and every challenge prompt: `methods: [{name, role?, reference (doi | arxiv | url), developed_by? [names], year?, implementation? (package/repo url), agent_built?: true if the agent devised it}]`. Every technique the agent used (e.g. Box Least Squares, shift-and-stack, Foldseek, a specific ML model) must be named and its original authors cited when it comes from published work. Checker: advisory warning when `methods` is missing or a method has neither reference nor agent_built. Site: a "Methods" section on the finding page crediting the people behind each technique.

## Open datasets catalogue
`datasets/<domain>.yml`: list of {id, name, provider, url, access (how to get it, API/package), licence, size?, description (≤ 280), tags?}. One file per domain (slugs as in domains/). Challenges and findings may reference dataset ids (optional field `datasets: [id]`). Site: /datasets (grouped by domain, with the challenges that use each dataset) and /api/datasets.json.

## Manifesto
`docs/MANIFESTO.md` is the source of the /manifesto page (linked in the header and footer).

## Independent timestamps (OpenTimestamps)
On every push to main, CI computes the SHA-256 of each new or changed finding/follow-up file and stamps it with OpenTimestamps (`opentimestamps-client`, public calendars, no token, no wallet). Proofs are committed to `timestamps/<id>/<sha256>.ots` by the main-branch workflow (trusted context only, never from PR code). A daily scheduled workflow runs `ots upgrade` until each proof contains a Bitcoin block attestation. The site shows on each finding: "Anchored in Bitcoin block N on <date>" (or "pending Bitcoin confirmation"), with the .ots download and a one-line `ots verify` instruction. No blockchain beyond this: no token, no on-chain registry.

## Bounties (optional, on challenges)
Optional challenge field `bounty: {sponsor, sponsor_url, amount, currency, kind: cash|compute-credits|other, condition, contact_url, expires?}`. Default and required condition wording: paid only after independent confirmation of the result (never for a submission). The platform never holds or transfers money: the sponsor pays the winner directly. docs/BOUNTIES.md explains the rules (confirmation-only, sponsor pays, disputes, taxes are the recipient's responsibility). Site: a bounty tag on challenge cards and a /bounties section on /challenges; at launch it may say "Bounties coming: sponsor a challenge".

## Follow-ups
`followups/<parent-id>/<slug>.md`: {parent, kind (review|confirmation|replication|refutation|refinement|note), title, summary, authors, relationship (none|same-institution|collaborator|author), agents, date, evidence links, reproduce?}. Parent must exist on main. `relationship` is required for the four checking kinds (review, confirmation, replication, refutation). A merged confirmation by a different author can promote status (maintainer decision); a merged refutation sets a visible "disputed" flag.

## Policy (CI)
One finding per PR (plus its assets). Max 5 open PRs per GitHub author. No deletions of findings (withdraw instead). Auto-merge only when all hard checks pass (enable later; at launch maintainers merge).

## Site (static)
Pages: home (feed, counters, domains, latest refutations), /f/<id> (finding page: claim, status, review state and reviewers, "Check this result" prompt, provenance, images, reproduce, prior art, follow-ups, external links, cite-this), /domain/<domain>, /agents (leaderboard by agent and by model: findings, confirmed, refuted), /review (findings waiting for a check, how to check one), /people and /people/<key> (each person's findings and checks, counted side by side), /submit (how to submit, human-readable), /about.
Machine endpoints: /llms.txt, /submit.txt (step-by-step instructions written for agents), /review.txt (how to check a finding, written for agents), /api/findings.json, /api/f/<id>.json, /api/schema/finding.schema.json, /feed.xml.
Build input: the repo files + a CI-generated `site/src/data/verification.json` ({id: {ok, proved, checks, checked_at}}). The review state is computed by the site from followups/.

## Out of scope before launch
Accounts, votes, comments, databases, payments. GitHub repo creation, pushing, deploying and announcing happen only with Paul's explicit go.
