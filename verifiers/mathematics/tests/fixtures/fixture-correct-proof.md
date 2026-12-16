---
id: fixture-correct-proof
title: "A tiny correct Lean proof: 25 is a sum of two squares"
summary: "Test fixture for the NAME mathematics verifier. Not a finding; never copy it into findings/."
claim: "25 is the sum of the squares of two natural numbers."
domain: mathematics
status: candidate
discovered_at: 2026-12-10
authors:
  - name: Verifier test suite
agents:
  - name: fixture-generator
    model: none
data: []
reproduce:
  summary: "uv run verifiers/mathematics/verify.py verifiers/mathematics/tests/fixtures/fixture-correct-proof.md --json"
prior_art:
  checked_at: 2026-12-10
  searched: []
  related: []
tags: [test-fixture]
mathematics:
  statement: "25 is a sum of two squares of natural numbers (25 = 3^2 + 4^2)."
  lean:
    toolchain: leanprover/lean4:v4.36.0
    mathlib_rev: v4.36.0
    files:
      - lean/Fixture/Defs.lean
      - lean/Fixture/Main.lean
    main_theorem: Fixture.twentyfive_sum_two_squares
---

Test fixture for `verifiers/mathematics/verify.py`. See `../expected.json` for the expected result.
