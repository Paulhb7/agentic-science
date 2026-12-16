---
id: test-fake-eo-glacier
title: "Test fixture: a fictional glacier retreat"
summary: A made-up glacier front change in made-up imagery, used only to test the checker.
claim: The fictional glacier G-1 front retreated 120 m between two fictional acquisitions.
domain: earth-observation
status: candidate
discovered_at: 2026-10-30
autonomy: human-agent
autonomy_note: A fictional operator steered a fictional agent.
authors:
  - name: Test Operator
agents:
  - name: Test Agent
    model: test-model-1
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
  - name: Example imagery (fake)
    url: https://example.org/imagery
reproduce:
  summary: Digitise the glacier front on both images and measure the distance.
  command: python measure.py
prior_art:
  searched: ["Google Scholar: G-1 glacier retreat"]
earth-observation:
  bbox: [10.1, 46.2, 10.3, 46.4]
  platform: fictional-sat
---
This is a fictional entry written only to test the NAME checker. Nothing in it is a real observation or result, and every name, number and link is made up.

## Method
A made-up agent ran a made-up pipeline on a made-up archive.

## Attempts to refute
The fictional result was compared with a fictional null test and survived it.

## Limitations
Everything here is fake test data; it must never be copied into findings/.
