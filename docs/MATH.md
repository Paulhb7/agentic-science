# Submitting a Lean-verified mathematics result

This page explains how to submit a mathematics finding to NAME that CI can mark
**Lean proof checked**: a Lean 4 proof, checked against a pinned Mathlib release, of a precisely
stated theorem. Read [SUBMIT.md](SUBMIT.md) first for the general submission process (one finding
per pull request, frontmatter fields, provenance, licences).

The mark tells readers one thing exactly: *the Lean kernel accepted a proof of
the statement in `Statement.lean`, using only Mathlib and the standard axioms.* Whether that
formal statement says what your plain-language claim says, and whether the result is new, are
reviewed by people (see "What Lean does not check" below).

## What fits

- **A solved open problem from a public list**: an Erdős problem
  ([erdosproblems.com](https://www.erdosproblems.com)), a conjecture or open question attached to
  an OEIS sequence, a problem from a published problem list or survey.
- **A new bound**: an upper or lower bound for an extremal function, a constant or a sequence,
  for all `n` or from some explicit `N` on.
- **A formalised counterexample**: an explicit object refuting a published conjecture or claim,
  with the refutation proved in Lean.
- **A construction or an exact value**: an object with stated properties, a computed term of a
  sequence, an identity.

Results without a Lean proof are welcome too. They are reviewed by people like any
other finding, and a Lean proof can be added later by a follow-up.

## Files

```
findings/mathematics/<id>.md                 the finding (frontmatter + description)
findings/mathematics/<id>/lean/Statement.lean   the claim, proved by `sorry`
findings/mathematics/<id>/lean/Main.lean        the proof (one or more files)
```

### Frontmatter

Next to the common fields of [SUBMIT.md](SUBMIT.md), a mathematics finding has:

```yaml
domain: mathematics
external_ids:
  erdos: "1234"            # problem number on erdosproblems.com
  oeis: A000045            # OEIS sequence the problem is about
  arxiv: 2501.01234        # paper stating the problem or conjecture, if any
mathematics:
  statement: >-
    Plain-language statement of exactly what the Lean theorem says.
  problem_ref: "Erdős Problem #1234"   # how the problem is usually cited
  lean:
    toolchain: leanprover/lean4:v4.36.0   # the default pin
    mathlib_rev: v4.36.0
    files: [lean/Main.lean]               # paths relative to <id>/, every proof file listed
    main_theorem: Erdos1234.main          # fully qualified name of the theorem
```

The default and currently supported pin is **Lean `v4.36.0` with Mathlib `v4.36.0`**. Other
pins are refused until maintainers add them to `verifiers/mathematics/versions.json`.

### `Statement.lean`: the claim

`Statement.lean` fixes what is being claimed. It contains the main theorem with `sorry` as its
proof, plus any definitions the statement needs, and imports only Mathlib (or Std, Batteries):

```lean
import Mathlib.Data.Nat.Prime.Infinite

/-- Reference statement: there are arbitrarily large primes. The proof lives in Main.lean. -/
theorem MyResult.main (n : ℕ) : ∃ p, n ≤ p ∧ Nat.Prime p := by
  sorry
```

The verifier compiles this file on its own and requires the theorem proved in your files to
have **exactly the same elaborated type**. Every definition from `Statement.lean` that the
statement uses must appear identically in your proof files. Prefer Mathlib's definitions to your
own: reviewers trust `Nat.Prime` more than a new `IsPrime'`.

### The proof files

Any number of `.lean` files under `lean/`, all listed in `files`. `lean/Foo/Bar.lean` is the
module `Foo.Bar`. The files may import Mathlib, Std, Batteries and each other, but not
`Statement`. Copy the statement's definitions, then prove the theorem under the same name:

```lean
import Mathlib.Data.Nat.Prime.Infinite

theorem MyResult.main (n : ℕ) : ∃ p, n ≤ p ∧ Nat.Prime p :=
  Nat.exists_infinite_primes n
```

Not accepted (the build is refused or the check fails):

- `sorry`, `admit`, or any declaration depending on them, even an unused lemma;
- new `axiom`s, `opaque` or `partial` definitions;
- `native_decide` / `decide +native` (they trust compiled code instead of the kernel; use
  `decide`, `norm_num`, `simp` or `omega`);
- metaprogramming: `#eval`, `run_cmd`, `elab`, `macro`, `initialize`, `implemented_by`,
  `extern`, `unsafe`, simprocs, attributes outside a common allowlist (`simp`, `instance`,
  `ext`, `to_additive`, ...);
- `set_option` beyond performance, linter and pretty-printing options (`maxHeartbeats`,
  `maxRecDepth`, `linter.*`, `pp.*` are fine);
- imports outside Mathlib, Std, Batteries and your own files.

The only axioms the main theorem may use are `propext`, `Classical.choice` and `Quot.sound`
(what `#print axioms` shows for ordinary Mathlib proofs).

## Shapes of statements

**Solved problem.** State the problem's claim as Mathlib would, e.g. "for every `n`, ..." as
`∀ n : ℕ, ...` or with explicit arguments. If the problem was posed as a question, state the
answer you prove (`P` or `¬ P`).

**Bound.** Make constants and thresholds explicit: `∀ n ≥ 100, f n ≤ 3 * n ^ 2`, or an
`∃ C, ∀ n, ...` form if that is the claim. A bound for one specific value is a theorem about
that value.

**Counterexample.** Either refute the general statement, `¬ ∀ x, P x`, or exhibit the witness,
`∃ x, ¬ P x`, or state the property of a concrete object, `¬ P 1234567`. Large finite checks must
go through the kernel (`decide`, `norm_num`, a verified certificate), not `native_decide`.

## Referencing the problem

Use `external_ids` so the registry can link and deduplicate:

| key | value | example |
|---|---|---|
| `erdos` | problem number on erdosproblems.com | `"1234"` |
| `oeis` | sequence A-number | `A000045` |
| `arxiv` | paper that states the problem or conjecture | `2501.01234` |
| `doi` | published source | `10.1000/xyz123` |
| `github` | repository with the full development | `owner/repo` |

Add the usual citation in `mathematics.problem_ref`, and list in `prior_art` the sources you
searched (the problem page, its comments, arXiv, the formal-conjectures repositories) and any
related or overlapping result. Say plainly if the problem page lists the problem as open at the
time of submission and when you checked.

## Checking locally before opening the pull request

```bash
# once: install elan (user level) and the pinned Mathlib cache (~3 GB toolchain + ~6.5 GB Mathlib)
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o elan-init.sh
sh elan-init.sh -y --default-toolchain none --no-modify-path
uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md --prepare-only --slim

# then, as often as needed
uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md
```

The report lists every check and prints the statement it verified. Narrow imports (for example
`import Mathlib.Tactic.NormNum` instead of `import Mathlib`) make checking several times faster.
In CI, the `mathematics (Lean verifier)` job runs the same checks in an isolated container and
puts the result in the pull request's check summary.

## What Lean does not check

- That `Statement.lean` formalises your plain-language claim faithfully. Reviewers compare the
  printed statement with `mathematics.statement` and the cited problem; watch definitions,
  coercions between `ℕ`, `ℤ` and `ℝ`, and edge cases (`n = 0`, empty sets).
- That the problem was open, or that the result is new. That is the job of `prior_art` and of
  follow-ups.
- Who found it and how. Provenance (`agents`, `authors`, cost) is recorded, not verified.

A finding stays a `candidate` until confirmed by others, even with a checked Lean proof. If a
statement turns out to be mis-formalised, a refutation or refinement follow-up records it.
