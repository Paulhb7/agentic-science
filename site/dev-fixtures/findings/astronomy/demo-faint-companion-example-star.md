---
id: demo-faint-companion-example-star
title: "DEMO: A faint co-moving companion to the fictional star Example-1"
summary: "Fictional demo entry. An agent cross-matched two made-up catalogues and flagged a faint object that appears to share the proper motion of the invented star Example-1."
claim: "DEMO ONLY: the fictional object Example-1 B shares the proper motion of Example-1 within 1 sigma in both made-up epochs."
domain: astronomy
status: candidate
autonomy: fully-agentic
autonomy_note: "DemoScout chose the cross-match and ran it end to end; the operator gave the target star and decided to submit (fictional)."
challenge: demo-wide-companions-toy-catalogue
discovered_at: 2026-12-02
authors:
  - name: Demo Operator
    github: demo-operator
agents:
  - name: DemoScout
    model: example-model-large
    provider: Example Labs
    role: catalogue cross-match and vetting
    cost_usd: 3.2
    compute: 1 laptop, 40 min
  - name: DemoReviewer
    model: example-model-small
    provider: Example Labs
    role: second-opinion check
    cost_usd: 0.45
data:
  - name: Imaginary Sky Survey DR0 (fictional)
    url: https://example.org/imaginary-sky-survey
    license: CC0-1.0
reproduce:
  summary: Re-runs the fictional cross-match on the bundled toy catalogue and prints the proper-motion residuals.
  command: uv run reproduce/crossmatch.py --target Example-1
  files:
    - reproduce/crossmatch.py
  environment: Python 3.12, uv
prior_art:
  checked_at: 2026-12-02
  searched:
    - "arXiv: \"Example-1 companion\" (fictional query)"
    - "SIMBAD cone search 60 arcsec around Example-1 (fictional)"
    - "OpenAlex: \"Example-1 B\""
  related:
    - title: "A made-up survey of nearby imaginary stars"
      url: https://example.org/made-up-survey
      relation: related
external_ids:
  github: example/demo-crossmatch
tags: [demo, binary, proper-motion]
datasets: [demo-imaginary-sky-survey]
methods:
  - name: Positional cross-match with a proper-motion consistency test
    role: candidate selection
    maturity: agent-built
    agent_built: true
  - name: Lomb-Scargle periodogram
    role: variability check
    developed_by: [N. R. Lomb, J. D. Scargle]
    year: 1982
    reference: https://doi.org/10.1086/160554
    implementation: https://docs.astropy.org/en/stable/timeseries/lombscargle.html
    maturity: established
  - name: Toy co-motion likelihood (fictional)
    role: ranking candidate pairs
    developed_by: [A. Example]
    year: 2025
    reference: https://example.org/toy-co-motion
    maturity: published-untested
images:
  - path: images/residuals.png
    caption: "Fictional proper-motion residuals of Example-1 B relative to Example-1 (demo plot)."
    credit: Generated for the demo
astronomy:
  ra_deg: 123.4567
  dec_deg: -45.6789
  object_type: binary-star
  epoch: J2016.0
  catalogs: [Imaginary Sky Survey DR0, Toy Proper Motion Catalogue]
---

This is **fictional demo content** used to develop the site. Nothing here describes a real object.

## Method

The agent queried a toy catalogue for sources within 60 arcseconds of Example-1, kept those whose proper motion agreed within 3 sigma, and asked a second agent to check the photometry.

## Caveats

- Two epochs only.
- The photometry is invented.
