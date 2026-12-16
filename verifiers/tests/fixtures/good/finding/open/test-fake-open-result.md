---
id: test-fake-open-result
title: "Test fixture: a fictional open-domain observation"
summary: A made-up observation in a made-up field, used only to test the checker.
claim: The fictional quantity Q is larger on Tuesdays than on other days.
domain: open
field: fictional-studies
status: candidate
discovered_at: 2026-11-15
autonomy: human-agent
autonomy_note: A fictional operator steered a fictional agent.
authors:
  - name: Test Operator
    url: mailto:operator@example.org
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
  - name: Example dataset (fake)
    url: https://example.org/data
reproduce:
  summary: Recompute Q per weekday from the dataset.
  command: python q.py
prior_art:
  searched: ["OpenAlex: fictional quantity Q"]
---
This is a fictional entry written only to test the NAME checker. Nothing in it is a real observation or result, and every name, number and link is made up.

## Method
A made-up agent ran a made-up pipeline on a made-up archive.

## Attempts to refute
The fictional result was compared with a fictional null test and survived it.

## Limitations
Everything here is fake test data; it must never be copied into findings/.
