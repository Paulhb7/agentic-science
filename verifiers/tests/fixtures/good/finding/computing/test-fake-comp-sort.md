---
id: test-fake-comp-sort
title: "Test fixture: a fictional sorting speed-up"
summary: A made-up benchmark of a made-up sorting routine, used only to test the checker.
claim: The fictional routine sorts one million integers 5 percent faster than the fictional baseline.
domain: computing
status: candidate
discovered_at: 2026-11-01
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
  - name: Example benchmark inputs (fake)
    url: https://example.org/inputs
reproduce:
  summary: Run the benchmark script five times and compare medians.
  command: python reproduce/bench.py
  files: [reproduce/bench.py]
  environment: Python 3.12 on any laptop
prior_art:
  searched: ["arXiv: fast integer sorting"]
---
This is a fictional entry written only to test the NAME checker. Nothing in it is a real observation or result, and every name, number and link is made up.

## Method
A made-up agent ran a made-up pipeline on a made-up archive.

## Attempts to refute
The fictional result was compared with a fictional null test and survived it.

## Limitations
Everything here is fake test data; it must never be copied into findings/.
