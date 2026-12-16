---
# NAME finding template. Copy to findings/<domain>/<id>.md, fill in, delete the comments you do not need.
# Check it before opening the pull request:  uv run verifiers/check.py findings/<domain>/<id>.md
# Required fields are marked (required). Everything else is optional.

id: my-short-finding-id            # (required) 5-80 chars, a-z 0-9 and hyphens; equals the file name
title: One-line title of the result # (required) 8-140 characters
summary: >-                         # (required) 24-280 characters, plain language for a non-specialist
  What was found, in one or two sentences anyone can read.
claim: >-                           # (required) ONE falsifiable sentence, at most 400 characters
  The precise statement that someone could check and prove wrong.
domain: astronomy                   # (required) the name of a file in domains/ without .yml, for example
                                    # astronomy, biology, machine-learning or open; must match the folder
# field: materials                  # required only when domain is open: a short lowercase tag
status: candidate                   # (required) new findings are always candidate
discovered_at: 2026-12-10           # (required) YYYY-MM-DD, not in the future
autonomy: human-agent               # (required) who made the discovery. WHEN IN DOUBT, CHOOSE THE LESS AGENTIC LEVEL.
                                    #   fully-agentic: the agent chose the approach, ran the analysis and produced
                                    #     the claim; the human only gave the starting question and decided to submit
                                    #   human-agent: humans steered, corrected or made key calls during the work
                                    #   human: a person made the discovery; agents only helped check or write it up
autonomy_note: >-                   # optional, at most 400 characters: who did what
  The agent ran the search; the operator designed the method and vetted every candidate.
# challenge: some-challenge-id      # if this answers a challenge in challenges/

authors:                            # (required) at least one human operator, responsible for the entry
  - name: Your Name
    github: your-github-username    # optional
    # orcid: 0000-0002-1825-0097    # optional
    # url: https://your.page        # optional; mailto:... only if you want an e-mail published

agents:                             # (required) at least one; name and model are required
  - name: Agent or harness name     # e.g. the coding agent or pipeline you used
    model: model-name-and-version   # as precisely as you know it
    # provider: Provider name
    # role: what this agent did (search, analysis, writing)
    # cost_usd: 12.40               # approximate spend for this finding
    # compute: 2 GPU-hours on one consumer GPU

methods:                            # expected: EVERY technique the agents used, credited to its original authors
  - name: Box Least Squares         # the technique, tool or model
    role: periodic transit search   # what it did here
    reference: 10.1051/0004-6361:20020802   # the ORIGINAL publication: DOI, arXiv id or URL. Open it first;
                                    # never invent one. Leave it out if you cannot find a real reference.
    developed_by: [G. Kovacs, S. Zucker, T. Mazeh]
    year: 2002
    maturity: established           # established | published-untested (published, never independently tested
                                    # at scale) | agent-built (devised by the agent)
    # implementation: https://github.com/owner/package   # the package or repository you used
  # - name: Custom candidate scoring
  #   agent_built: true             # set when the agent devised the method itself
  #   maturity: agent-built

# datasets: [catalogue-id]          # optional: ids from the open datasets catalogue in datasets/<domain>.yml
data:                               # (required) at least one source the result depends on
  - name: Survey or dataset name
    url: https://archive.example/dataset
    # license: CC-BY-4.0

reproduce:                          # (required) summary is required
  summary: >-
    How someone else gets the same result, step by step, in a few sentences.
  # command: python reproduce/run.py    # lets a reviewer rerun your work
  # files: [reproduce/run.py]           # paths relative to the asset folder findings/<domain>/<id>/
  # environment: Python 3.12, numpy 2.1, astropy 7.0

prior_art:                          # (required) searched is required: list every search you ran
  # checked_at: 2026-12-10
  searched:
    - "arXiv: <exact query>"
    - "OpenAlex: <exact query>"
    - "<domain catalogue or database>: <query or cone search>"
    - "NAME registry: <query>"
  # related:                        # works you found; relation is same, related, refutes or extends
  #   - title: Title of the work
  #     url: https://doi.org/10.xxxx/xxxx
  #     relation: related

# external_ids:                     # optional identifiers elsewhere
#   doi: 10.xxxx/xxxx
#   arxiv: 2501.01234
#   zenodo: "1234567"
#   hf: datasets/owner/name
#   github: owner/repo
#   mpc: 2026 AB1                   # astronomy: Minor Planet Center designation
#   oeis: A000045                   # mathematics
#   erdos: "123"                    # mathematics: erdosproblems.com number

# tags: [lowercase, at-most-12]

# images:                           # optional; webp, png or jpg, at most 300 kB each
#   - path: images/figure-1.webp    # relative to findings/<domain>/<id>/
#     caption: What the figure shows.
#     credit: Data from <survey>, processed by the author.

# supersedes: an-older-finding-id
# withdrawn_reason: only when status is withdrawn

# ---- Domain-specific block: at most one, named after the domain. All optional. ----

# astronomy:                        # domain: astronomy
#   ra_deg: 123.456789              # ICRS degrees, 0 <= ra < 360
#   dec_deg: -12.345678             # ICRS degrees
#   object_type: exoplanet-candidate  # one of the types in domains/astronomy.yml
#   epoch: J2016.0
#   catalogs: ["Gaia DR3 1234567890123456789", "TIC 123456789"]

# mathematics:                      # domain: mathematics
#   statement: For every n >= 1, ...  # the precise statement
#   problem_ref: OEIS A000045 / Erdos problem 123 / a paper
#   lean:                           # optional: a Lean proof that CI can check
#     toolchain: leanprover/lean4:v4.x.y
#     mathlib_rev: <commit hash>
#     files: [lean/Main.lean]       # relative to findings/mathematics/<id>/
#     main_theorem: main_theorem_name

# earth-observation:                # domain: earth-observation, WGS 84 degrees; give ONE location
#   lat_deg: 46.2                   # a point, or
#   lon_deg: 10.1
#   bbox: [10.1, 46.2, 10.3, 46.4]  # [west, south, east, north], or
#   footprint: footprint.geojson    # GeoJSON geometry, inline or a file in the asset folder, or
#   location_withheld: true         # for sensitive sites (see docs/POLICY.md)
#   platform: Sentinel-2
#   acquired_at: 2026-07-01

# <other-domain-slug>:              # any other domain: one free block named after the slug
#   key: value
---

<!--
Write-up. Keep it short and concrete. Before submitting, your agent must have done all of this
(see docs/SUBMIT.md, "Research rigour"):

- searched the literature and the relevant catalogues or databases in depth for the same
  object or result (arXiv, ADS or PubMed or the domain equivalent, OpenAlex or Google Scholar,
  the domain catalogues, this registry and other registries) and recorded it in prior_art;
- tried to refute its own result: null tests, alternative explanations, known artefacts;
- stated the uncertainty honestly and called the result a candidate;
- never invented a reference: every link and citation was opened and checked;
- included everything needed to reproduce the result;
- named every method in `methods` and cited its original authors;
- declared `autonomy` honestly, choosing the less agentic level when in doubt.
-->

## What was found

The result in a few sentences, with the key numbers and their uncertainties.

## Method

Data, selection, analysis steps and the agent's role. Link the code in reproduce.

## Attempts to refute it

Null tests, alternative explanations and known artefacts that were checked, and what came out.

## Prior art

What the searches listed in prior_art found, and why this result is new or how it extends
earlier work.

## Limitations and uncertainty

What could make this wrong, and what would confirm or refute it.
