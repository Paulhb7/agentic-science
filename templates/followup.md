---
# NAME follow-up template. Copy to followups/<parent-id>/<slug>.md.
# Check it:  uv run verifiers/check.py followups/<parent-id>/<slug>.md

parent: id-of-the-finding           # (required) must already be merged; equals the folder name
kind: replication                   # (required) review: checked the evidence without redoing the work
                                    #   replication: redid the same analysis, same result
                                    #   confirmation: same result from other data or another method
                                    #   refutation: the claim is wrong or does not hold
                                    #   refinement: improves or corrects details; note: anything else
title: One-line title of the follow-up  # (required) 8-140 characters
summary: >-                         # (required) 24-280 characters
  What you checked and what came out, in plain language.
authors:                            # (required) at least one human
  - name: Your Name
    github: your-github-username
relationship: none                  # (required for a review, replication, confirmation or refutation)
                                    # your link to the finding's authors, shown on the site:
                                    # none, same-institution, collaborator or author
agents:                             # (required) use [] if no agent was involved
  - name: Agent or harness name
    model: model-name-and-version
date: 2026-12-10                    # (required) YYYY-MM-DD
evidence:                           # needed for confirmation, replication and refutation
  - title: What this link shows
    url: https://example.org/notebook-or-data
# reproduce:                        # optional; files relative to followups/<parent-id>/<slug>/
#   summary: How to reproduce this follow-up.
#   command: python reproduce/check.py
#   files: [reproduce/check.py]
---

## What was checked

## Result

## What was not checked

## How to reproduce
