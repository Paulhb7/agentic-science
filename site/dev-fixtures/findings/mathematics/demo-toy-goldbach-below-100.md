---
id: demo-toy-goldbach-below-100
title: "DEMO: Every even number from 4 to 100 is a sum of two primes"
summary: "Fictional demo entry. A small, already well-known fact, formalised in Lean by an agent so the site can show what a Lean-checked mathematics finding looks like."
claim: "DEMO ONLY: every even natural number n with 4 ≤ n ≤ 100 is the sum of two primes."
domain: mathematics
status: confirmed
autonomy: human-agent
autonomy_note: "The operator chose the statement and fixed two lemmas by hand; the agent wrote the rest of the Lean proof (fictional)."
discovered_at: 2026-11-28
authors:
  - name: Demo Mathematician
    github: demo-math
agents:
  - name: DemoProver
    model: example-model-large
    provider: Example Labs
    role: proof search and Lean formalisation
    cost_usd: 12.5
    compute: 2 h CPU
data:
  - name: OEIS A002372 (number of Goldbach partitions)
    url: https://oeis.org/A002372
reproduce:
  summary: Builds the Lean project and checks the main theorem has no sorry.
  command: lake build && lake env lean lean/Main.lean
  environment: Lean 4 toolchain pinned in lean/lean-toolchain
prior_art:
  checked_at: 2026-11-28
  searched:
    - "Mathlib search: Goldbach (fictional query)"
    - "OEIS: A002372"
    - "arXiv: \"Goldbach verification small numbers\""
  related:
    - title: "Goldbach's conjecture (background)"
      url: https://en.wikipedia.org/wiki/Goldbach%27s_conjecture
      relation: related
external_ids:
  oeis: A002372
tags: [demo, primes, lean]
methods:
  - name: Lean 4 theorem prover with Mathlib
    role: formal verification
    developed_by: [Leonardo de Moura, Sebastian Ullrich]
    year: 2021
    reference: https://doi.org/10.1007/978-3-030-79876-5_37
    maturity: established
mathematics:
  statement: "∀ n : ℕ, 4 ≤ n → n ≤ 100 → Even n → ∃ p q, p.Prime ∧ q.Prime ∧ p + q = n"
  lean:
    toolchain: leanprover/lean4:v4.99.0-demo
    mathlib_rev: 0000000demo
    files: [lean/Main.lean]
    main_theorem: Demo.goldbach_le_100
  problem_ref: "Toy instance of Goldbach's conjecture"
---

Fictional demo content: a finite check, stated and verified only to exercise the layout of a Lean-checked entry.
