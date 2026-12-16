# Mathematics verifier (Lean 4 + Mathlib)

`verify.py` decides whether a mathematics finding of NAME gets the "Lean proof checked" mark:
its Lean proof compiles against a pinned Lean toolchain and Mathlib release, uses no `sorry`,
no new axioms and nothing that bypasses the kernel, and proves exactly the statement recorded in
`Statement.lean`.

```bash
uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md          # readable report
uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md --json   # {ok, proved, checks: [...]}
```

The output follows the domain-verifier interface (`verifiers/common/verifier_api.py`):
`ok`, `proved` (true only when every check passes; a finding without a Lean proof is valid, with
`ok: true` and `proved: false`) and
`checks: [{name, ok, message}]`. Extra fields: `statement` (the pretty-printed Lean statement that
was checked), `reference_statement`, `axioms`, `print_axioms`, `toolchain`, `mathlib_rev`,
`mathlib_commit`, `sandbox`, `timings` (seconds per step) and `infra_error` (true when the failure
comes from the verifier environment, e.g. no network to fetch Mathlib, rather than from the
submission). Exit code: 0 verified, 1 not verified, 2 usage error.

How to submit a Lean result is described in [docs/MATH.md](../../docs/MATH.md).

## What a finding provides

```yaml
mathematics:
  statement: "Plain-language statement of the result."
  lean:
    toolchain: leanprover/lean4:v4.36.0
    mathlib_rev: v4.36.0
    files: [lean/Main.lean]          # relative to <id>/ (a bare "Main.lean" means lean/Main.lean)
    main_theorem: MyResult.main_theorem
```

```
findings/mathematics/<id>.md
findings/mathematics/<id>/lean/Statement.lean   reference statement, proved by `sorry`
findings/mathematics/<id>/lean/Main.lean        the proof (any number of files, all listed)
```

A file `lean/A/B.lean` is the module `A.B`; files may import each other, Mathlib, Std and
Batteries. `Statement.lean` may import only Mathlib, Std and Batteries, and must not be listed in
`files` or imported by them. Definitions that the statement needs are written in
`Statement.lean` and repeated verbatim in the proof files; the verifier checks that they are
identical.

## Supported pins

| toolchain | Mathlib | status |
|---|---|---|
| `leanprover/lean4:v4.36.0` | `v4.36.0` | default |

The list lives in `versions.json`. Other pins are refused (check `pinned-versions`) so that CI
only downloads caches maintainers have reviewed; `--allow-unlisted-pins` lifts this locally. To
add a pin, add it to `versions.json` after checking that `lake exe cache get` serves a complete
cache for that Mathlib revision and that Mathlib's `lean-toolchain` at that revision equals the
toolchain (the verifier also checks this).

## Checks

| check | what fails it |
|---|---|
| `frontmatter` | unreadable YAML, domain not `mathematics`, no `mathematics.lean`, id differs from the file name |
| `lean-metadata` | malformed toolchain, Mathlib revision, file list or theorem name; missing `statement` |
| `pinned-versions` | toolchain/Mathlib pair not in `versions.json` |
| `lean-files` | missing/unlisted `.lean` files, paths outside `<id>/lean/`, symlinks, files over 1 MB, reserved module roots (`Mathlib`, `Lean`, `Statement`...) |
| `imports` | an `import` outside Mathlib/Std/Batteries/the submitted modules; import cycles |
| `no-sorry-admit` | `sorry`, `admit`, `sorryAx` in proof files (comments are ignored) |
| `no-native-decide` | `native_decide`, `decide +native`, `ofReduceBool`... (allowed with `--allow-native-decide`) |
| `no-new-axioms-or-opaque` | `axiom`, `opaque`, `partial`, `prelude` |
| `no-metaprogramming` | `implemented_by`, `extern`, `unsafe`, `elab`, `macro`, `initialize`, `run_cmd`/`run_tac`, `#eval`/`#exit`, simprocs, `IO`/`MetaM`..., attributes outside an allowlist |
| `options` | `set_option` outside an allowlist (heartbeats, recursion depth, linters, `pp.*`, `trace.*`, `backward.*`...); in particular `debug.skipKernelTC` |
| `workspace` | the pinned toolchain or Mathlib cache cannot be prepared (`infra_error: true`) |
| `statement-compiles` | `Statement.lean` does not compile, has no `sorry` proof, or does not declare `main_theorem` |
| `proof-compiles` | a submitted file has an error, or a `declaration uses 'sorry'` warning |
| `main-theorem` | `main_theorem` is missing, is not a `theorem`, or is not declared by the submitted files |
| `statement-match` | the elaborated type (or universe parameters) of `main_theorem` differs from `Statement.lean`, or a definition from `Statement.lean` that the statement uses is missing or defined differently in the proof |
| `axioms` | `#print axioms main_theorem` lists anything beyond `propext`, `Classical.choice`, `Quot.sound`, or disagrees with the independent traversal of the proof terms |
| `declarations-audit` | any declaration of the submitted modules is an axiom, opaque, unsafe, or depends on a non-standard axiom (catches `sorry` in unused lemmas too) |
| `kernel-replay` | `leanchecker` cannot replay every declaration of the submitted modules through the Lean kernel |

The source checks (`imports` to `options`) are textual and only defence in depth: they block
compilation outright when a file imports something unexpected or contains metaprogramming, and
otherwise let the build continue so the semantic checks report too. The authoritative checks are
the kernel replay, the term-level axiom audit and the statement comparison.

### How the statement comparison works

`Statement.lean` is compiled on its own, as module `Statement`, into a separate build directory.
The proof files are compiled into another one. `lean/Audit.lean`, a small trusted Lean program,
then loads both environments (without loading environment extensions or running initializers)
and compares the two declarations of `main_theorem` with `Expr` equality: same type up to
bound-variable names, same universe parameters. Every declaration of `Statement.lean` that the
statement refers to (transitively) must exist in the proof environment with the same kind, type,
and, for definitions, the same body. So a proof cannot change the claim, either by editing the
theorem or by weakening a definition it mentions (see the `fixture-redefined-definition` test).
The pretty-printed statement is reported for human review against `mathematics.statement`; the
plain-language statement itself cannot be checked mechanically.

## Running it

Requirements: Python 3.10+ with PyYAML (`uv run` installs it), git, and
[elan](https://github.com/leanprover/elan). The first run for a pin installs the toolchain with
elan and builds a pinned Lake workspace in the cache directory
(`~/.cache/registry-verifiers/mathematics/workspaces/<mathlib_rev>/`, override with
`--cache-dir` or `MATH_VERIFIER_CACHE`): `lake update` and `lake exe cache get` download the
prebuilt Mathlib `.olean` files. Later runs reuse it and need no network.

```bash
# install elan (user level, no sudo, no shell profile changes)
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o elan-init.sh
sh elan-init.sh -y --default-toolchain none --no-modify-path

# prepare the default pin once (network), trimming files that checking does not need
uv run verifiers/mathematics/verify.py verifiers/mathematics/tests/fixtures/fixture-correct-proof.md --prepare-only --slim

# verify without network
uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md --offline
```

Useful options: `--timeout` (seconds per Lean process, default 900), `--total-timeout` (default
1500, below the domain's 1800 s budget), `--memory-mb` (Lean's `-M`, default 8192; a full
`import Mathlib` needs more than 4096), `--sandbox auto|macos|bwrap|none`, `--work-dir`,
`--keep-work-dir`, `--elan-home`, `--allow-native-decide` (or `MATH_VERIFIER_ALLOW_NATIVE_DECIDE=1`,
or `verifier_config: {allow_native_decide: true}` in `domains/mathematics.yml`; never settable
from the finding).

Disk: the v4.36.0 toolchain takes about 3.0 GB, the pinned workspace about 7.3 GB after
download and 6.4 GB with `--slim` (the `.olean` files are needed in full: proofs and private
declarations are stored there). On macOS, `ditto --hfsCompression` on
`.lake/packages/mathlib/.lake/build/lib` brings the workspace to about 3 GB; Lean reads the
compressed files transparently, at some cost in load time.

Each Lean process that imports Mathlib loads its `.olean` files. A submission that imports only
what it needs (e.g. `Mathlib.Tactic.NormNum`) checks in one to two minutes; one that uses
`import Mathlib` takes several minutes, because the statement, every proof file, the probe, the
audit and the kernel replay each load Mathlib.

## Tests

```bash
uv run verifiers/mathematics/tests/test_verifier.py --fast    # scanner unit tests, no Lean
uv run verifiers/mathematics/tests/test_verifier.py           # + every fixture end to end
uv run verifiers/mathematics/tests/test_verifier.py fixture-sorry-proof -- --offline
```

Fixtures (`tests/fixtures/`, expected results in `expected.json`) are test data, never findings:

| fixture | expected |
|---|---|
| `fixture-correct-proof` | `proved: true` (two files, a definition shared with the statement) |
| `fixture-sorry-proof` | fails `no-sorry-admit`, `proof-compiles`, `axioms`, `declarations-audit` |
| `fixture-extra-axiom` | fails `no-new-axioms-or-opaque`, `axioms`, `declarations-audit` |
| `fixture-statement-mismatch` | fails `statement-match` (same name, different claim) |
| `fixture-redefined-definition` | fails `statement-match` (same theorem text, weakened definition) |
| `fixture-eval-metaprogramming` | fails `no-metaprogramming`; never compiled (`#eval` hidden after a string containing `--`) |
| `fixture-native-decide` | fails without `--allow-native-decide`, passes with it |

## Threat model

### What is protected

1. **The verdict.** `proved: true` must mean: the Lean kernel accepted a proof of exactly
   the statement in `Statement.lean`, relative to the pinned Mathlib and the three standard
   axioms.
2. **The machines that run the verifier** (CI runners, maintainers' laptops) and what they
   hold: credentials, other repositories, the shared Mathlib cache.

### Adversary

Anyone who opens a pull request: they control the finding's frontmatter, every file under
`<id>/lean/`, and, in a pull request that touches it, the verifier code of that branch.

The central fact is that **compiling Lean runs code chosen by the author**: `#eval`, `run_cmd`,
custom elaborators, macros, tactics, `initialize` blocks of imported modules, and so on execute
with the full rights of the `lean` process. A Lean file is a program, not data.

### Trusted computing base

The Lean kernel and toolchain of the pinned release; the pinned Mathlib release as downloaded
from the Mathlib cache (an attacker who could alter that cache could alter any theorem); this
verifier (`verify.py`, `lean/Audit.lean`, `versions.json`) **as found on the base branch**; the
container runtime or OS sandbox; and the reviewer who compares the reported statement with the
plain-language claim.

### Attacks and mitigations

| attack | mitigation |
|---|---|
| `sorry` / `admit`, possibly hidden in a helper lemma or produced by a tactic | textual scan; `sorry` warnings fail the build; `sorryAx` in any submitted declaration fails `declarations-audit`; axiom traversal of `main_theorem` |
| new `axiom`, `opaque` stand-ins, `partial` | textual scan; environment audit of every submitted declaration (`axiom`/`opaque` kinds, axiom dependencies) |
| `native_decide` (trusts the compiler, not the kernel) | refused unless the operator enables it; its generated axioms (`<thm>._native...`) are then the only extra axioms accepted |
| proving a different statement under the same name, or weakening a definition the statement mentions | `Expr` equality with `Statement.lean`, plus body equality of every statement-level definition it depends on |
| changing `Statement.lean` itself | it is part of the diff: reviewers see it, and the reported pretty-printed statement must match `mathematics.statement` (human check). A later change to a merged statement is a visible edit of the finding |
| notation or coercion tricks that make the printed statement misleading | `Statement.lean` may import only Mathlib/Std/Batteries; reviewers read the statement as Lean source; custom `notation` is visible there |
| environment hacking: metaprograms that add declarations without the kernel, `debug.skipKernelTC`, forged `.olean` files, forged precomputed axiom tables | metaprogramming and unsafe options blocked before compiling; `leanchecker` replays every submitted declaration through the kernel; `Audit.lean` computes axioms by walking the proof terms, never from the tables stored in submitted `.olean` files, and loads environments without running initializers |
| a module shadowing Mathlib or verifier-generated modules | reserved module roots refused; submitted build directory comes last on `LEAN_PATH`; Mathlib is mounted read-only in CI |
| imports of code outside Mathlib (e.g. `Lean.Elab` to write elaborators, network clients) | import allowlist: Mathlib, Std, Batteries, the submitted modules |
| arbitrary code execution during elaboration (escaping the checks above) | CI: container with no network, no credentials, read-only root and mounts, dropped capabilities, non-root user, memory/CPU/PID limits, wall-clock timeout; macOS: `sandbox-exec` profile (no network, no writes outside the run directory, no reads in the home directory except the toolchain and Mathlib cache); Linux: `bwrap` when installed. Child processes get a minimal environment (no tokens), RLIMIT_CPU/RLIMIT_FSIZE limits, Lean's `-M` memory limit, and are killed with their process group on timeout |
| resource exhaustion (infinite loops, huge outputs, memory bombs, fork bombs) | per-process and total wall-clock timeouts, `lean -M`, CPU and file-size limits; in CI also container memory and PID limits; job `timeout-minutes` |
| a pull request that weakens the verifier and submits a bad proof at the same time | `lean-verify.yml` runs `verify.py` from the **base** branch against the pull request's files; the self-test job that runs the branch's verifier code has no secrets and decides nothing about findings |
| exfiltration through the report (e.g. printing a local file in an error message) | no secrets inside the container; on macOS the sandbox denies reading the home directory; messages are truncated; the report is plain text in an artifact and never executed |
| pulling arbitrary toolchains or caches | only pins listed in `versions.json` are fetched; the fetch step runs trusted code and no submitted code |
| path tricks (`..`, absolute paths, symlinks) | paths validated, symlinks refused, sources copied into a fresh temporary directory before compiling |

### Residual risks

- **Local runs without a sandbox.** Running `verify.py` on an untrusted finding with
  `--sandbox none`, or on Linux without `bwrap`, executes the author's code with your user's
  rights. The textual scan is not a sandbox. Use the container setup of `lean-verify.yml` for
  untrusted input.
- The macOS sandbox (`sandbox-exec`) is deprecated by Apple but still enforced; it does not limit
  memory. A Linux host without unprivileged user namespaces cannot use `bwrap`.
- `leanchecker` replays declarations against the imported Mathlib environment; it trusts the
  pinned Mathlib `.olean` files as downloaded. Use `lean4lean` or `nanoda` (both shipped with the
  toolchain) for an independent kernel if that matters.
- The comparison is with `Statement.lean`, not with the English sentence. Whether the formal
  statement means what `mathematics.statement` claims (definitions, coercions, edge cases such as
  `0` or `n = 1`) remains a human review.
- The general `validate.yml` pipeline (owned by the core checker) may run this verifier on the
  runner host without the container. Treat `lean-verify.yml` as the authoritative
  `proved` signal for untrusted pull requests.
