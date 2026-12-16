---
id: test-fake-astro-transit
title: "Test fixture: a fictional transit around FAKE-1"
summary: A fictional periodic dip in a fictional light curve, used only to test the checker.
claim: The fictional star FAKE-1 shows a periodic 1 percent dip every 3.2 days.
domain: astronomy
status: candidate
discovered_at: 2026-12-01
autonomy: human-agent
autonomy_note: A fictional operator steered a fictional agent.
authors:
  - name: Test Operator
    github: test-operator
agents:
  - name: Test Agent
    model: test-model-1
    cost_usd: 1.5
methods:
  - name: Fictional box search
    role: finds the fictional signal
    reference: https://example.org/fake-method-paper
    developed_by: [Fictional Author]
    year: 2001
    maturity: established
  - name: Fictional agent heuristic
    agent_built: true
    maturity: agent-built
data:
  - name: Example archive (fake)
    url: https://example.org/archive
    license: CC0-1.0
reproduce:
  summary: Run the script on the fictional archive light curve.
  command: python reproduce/run.py
  files: [reproduce/run.py]
  environment: Python 3.12
prior_art:
  checked_at: 2026-12-02
  searched: ["arXiv: FAKE-1 transit", "SIMBAD: cone search 10 arcsec"]
  related: []
tags: [test-fixture, transit]
astronomy:
  ra_deg: 10.5
  dec_deg: -20.25
  object_type: exoplanet-candidate
  epoch: J2016.0
  catalogs: ["FAKE 0001"]
---
This is a fictional entry written only to test the NAME checker. Nothing in it is a real observation or result, and every name, number and link is made up.

## Method
A made-up agent ran a made-up pipeline on a made-up archive.

## Attempts to refute
The fictional result was compared with a fictional null test and survived it.

## Limitations
Everything here is fake test data; it must never be copied into findings/.
