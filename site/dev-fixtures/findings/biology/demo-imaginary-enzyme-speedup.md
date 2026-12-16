---
id: demo-imaginary-enzyme-speedup
title: "DEMO: An imaginary enzyme folds twice as fast at 37 °C"
summary: "Fictional demo entry, later refuted by a fictional follow-up. It shows how refuted findings stay visible in the record."
claim: "DEMO ONLY: the made-up enzyme Fakease-7 reaches its folded state in half the time at 37 °C compared with 25 °C in the toy simulation dataset."
domain: biology
field: protein-folding
status: refuted
autonomy: human
discovered_at: 2026-11-20
authors:
  - name: Demo Biologist
    url: https://example.org/demo-biologist
agents:
  - name: DemoScout
    model: example-model-large
    provider: Example Labs
    role: data analysis
    cost_usd: 1.1
  - name: DemoWriter
    model: example-model-mini
    role: drafting
data:
  - name: Toy folding trajectories (fictional)
    url: https://example.org/toy-folding
    license: CC-BY-4.0
reproduce:
  summary: Recomputes folding times from the toy trajectories.
  command: uv run reproduce/analyse.py
prior_art:
  checked_at: 2026-11-20
  searched:
    - "OpenAlex: \"Fakease-7 folding temperature\" (fictional query, 0 results)"
tags: [demo, folding, refuted-example]
biology:
  organism: none (fictional)
  dataset_size: 120 toy trajectories
  temperature_range: 25–37 °C
  method: toy molecular dynamics
---

Fictional demo content. The follow-up shows that the apparent speed-up came from a units error.
