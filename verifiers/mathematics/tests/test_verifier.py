#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Tests of the mathematics verifier.

    uv run verifiers/mathematics/tests/test_verifier.py            # scanner unit tests + all fixtures
    uv run verifiers/mathematics/tests/test_verifier.py --fast     # scanner unit tests only (no Lean)
    uv run verifiers/mathematics/tests/test_verifier.py fixture-sorry-proof   # selected fixtures

Fixtures live in tests/fixtures/<id>.md + tests/fixtures/<id>/lean/ and their expected results
in tests/fixtures/expected.json. They are test data: never copy them into findings/.
Extra arguments after `--` are passed to verify.py (e.g. `-- --offline --sandbox none`).
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent / "verify.py"
FIXTURES = HERE / "fixtures"
sys.path.insert(0, str(HERE.parent))

import verify  # noqa: E402


def scanner_cases() -> list[tuple[str, str, set[str]]]:
    """(name, source, expected violation categories)."""
    return [
        ("clean", "import Mathlib\ntheorem t : 1 + 1 = 2 := by norm_num\n", set()),
        ("sorry", "theorem t : 1 = 1 := by sorry\n", {"tactics"}),
        ("admit", "theorem t : 1 = 1 := by admit\n", {"tactics"}),
        ("sorry in comments and docs is fine",
         "/-- no sorry here, no axiom -/\ntheorem t : 1 = 1 := rfl -- sorry\n/- nested /- sorry -/ axiom -/\n", set()),
        ("axiom", "axiom bad : False\n", {"declarations"}),
        ("opaque", "opaque c : Nat\n", {"declarations"}),
        ("native_decide", "theorem t : 2 ^ 10 = 1024 := by native_decide\n", {"native"}),
        ("decide +native", "theorem t : 2 ^ 10 = 1024 := by decide +native\n", {"native"}),
        ("#eval", "#eval IO.println 1\n", {"metaprogramming"}),
        ("#eval hidden after a string containing --", 'def s := "--" #eval 1\n', {"metaprogramming"}),
        ("#eval hidden after a char literal quote", "def c := '\"' def s := \"x\" #eval 1\n", {"metaprogramming"}),
        ("guillemet identifier containing --", "def «a--b» := 1 #eval 2\n", {"metaprogramming"}),
        ("raw string", 'def s := r#"a "-- b"# #eval 3\n', {"metaprogramming"}),
        ("implemented_by", "@[implemented_by foo] def bar : Nat := 1\n", {"metaprogramming"}),
        ("extern", '@[extern "c_fn"] def bar : Nat := 1\n', {"metaprogramming"}),
        ("unknown attribute", "@[my_tactic_ext] def bar : Nat := 1\n", {"metaprogramming"}),
        ("allowed attributes", "@[simp, to_additive (attr := simp) \"doc\"] theorem t : 1 = 1 := rfl\nattribute [local instance] foo\n", set()),
        ("elab", 'elab "x" : tactic => pure ()\n', {"metaprogramming"}),
        ("macro", 'macro "x" : tactic => `(tactic| rfl)\n', {"metaprogramming"}),
        ("initialize", "initialize foo : IO.Ref Nat ← IO.mkRef 0\n", {"metaprogramming"}),
        ("run_tac", "example : True := by run_tac pure ()\n", {"metaprogramming"}),
        ("set_option debug", "set_option debug.skipKernelTC true in\ntheorem t : True := trivial\n", {"options"}),
        ("set_option allowed", "set_option maxHeartbeats 400000 in\nset_option linter.unusedVariables false\ntheorem t : True := trivial\n", set()),
        ("two imports on one line", "import Mathlib.Tactic import Lean.Elab.Command\ntheorem t : True := trivial\n", set()),
        ("card notation is not a command", "example (s : Finset Nat) : #s = s.card := rfl\n", set()),
    ]


def run_scanner_tests() -> int:
    failures = 0
    for name, src, expected in scanner_cases():
        res = verify.scan_source("T.lean", src, allow_sorry=False, allow_native=False)
        got = {v.category for v in res.violations}
        if got != expected:
            failures += 1
            print(f"  FAIL scanner/{name}: expected {sorted(expected)}, got {sorted(got)}: {[v.render() for v in res.violations]}")
        else:
            print(f"  ok   scanner/{name}")
    res = verify.scan_source("T.lean", "import Mathlib.Tactic\nimport Fixture.Defs\nimport Lean.Elab -- c\n/- import X -/ import all Std.Data import Qq\n", allow_sorry=False, allow_native=False)
    mods = [m for m, _ in res.imports]
    allowed = [verify.import_allowed(m, {"Fixture.Defs"}) for m in mods]
    if mods != ["Mathlib.Tactic", "Fixture.Defs", "Lean.Elab", "Std.Data", "Qq"] or allowed != [True, True, False, True, False]:
        failures += 1
        print(f"  FAIL scanner/imports: {mods} {allowed}")
    else:
        print("  ok   scanner/imports")
    return failures


def test_scanner() -> None:
    """pytest entry point for the fast tests (no Lean needed)."""
    assert run_scanner_tests() == 0


def test_files_entries_accept_lean_prefix() -> None:
    assert verify.normalize_file_entry("lean/Fixture/Main.lean") == "Fixture/Main.lean"
    assert verify.normalize_file_entry("./Main.lean") == "Main.lean"
    assert verify.normalize_file_entry("Main.lean") == "Main.lean"


def run_fixture(key: str, spec: dict, extra: list[str]) -> tuple[bool, str, float]:
    fixture = spec.get("fixture", key)
    cmd = [sys.executable, str(VERIFY), str(FIXTURES / f"{fixture}.md"), "--json", *spec.get("args", []), *extra]
    t0 = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.monotonic() - t0
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        return False, f"no JSON output (exit {p.returncode}): {p.stderr[-800:]}", dt
    checks = {c["name"]: c for c in out["checks"]}
    problems = []
    if out["ok"] != spec["ok"]:
        problems.append(f"ok={out['ok']}, expected {spec['ok']}")
    if out["proved"] is not spec["ok"]:
        problems.append(f"proved={out['proved']}")
    if (p.returncode == 0) != spec["ok"]:
        problems.append(f"exit code {p.returncode}")
    for name in spec["fail"]:
        c = checks.get(name)
        if c is None or c["ok"] or c["message"].startswith("not run"):
            problems.append(f"check {name} should fail but is {c}")
    for name, c in checks.items():
        if name in spec["fail"] or c["ok"]:
            continue
        if c["message"].startswith("not run") and (spec.get("not_compiled") or not spec["ok"]):
            continue
        problems.append(f"unexpected failure {name}: {c['message']}")
    if spec.get("not_compiled") and "proof" in out.get("timings", {}):
        problems.append("files were compiled although the source policy should block them")
    if out.get("infra_error"):
        problems.append("infrastructure error")
    summary = "; ".join(f"{c['name']}: {c['message'][:160]}" for c in out["checks"] if not c["ok"] and not c["message"].startswith("not run"))
    return not problems, "; ".join(problems) if problems else (summary or out.get("statement", "")), dt


def main() -> int:
    args = sys.argv[1:]
    extra: list[str] = []
    if "--" in args:
        i = args.index("--")
        args, extra = args[:i], args[i + 1:]
    fast = "--fast" in args
    selected = [a for a in args if not a.startswith("--")]
    print("scanner unit tests")
    failures = run_scanner_tests()
    try:
        test_files_entries_accept_lean_prefix()
        print("  ok   files/lean-prefix")
    except AssertionError:
        failures += 1
        print("  FAIL files/lean-prefix")
    if not fast:
        expected = json.loads((FIXTURES / "expected.json").read_text())
        print("fixtures (end to end, compiles Lean)")
        for key, spec in expected.items():
            if key == "comment" or (selected and key not in selected):
                continue
            ok, msg, dt = run_fixture(key, spec, extra)
            failures += not ok
            print(f"  {'ok  ' if ok else 'FAIL'} {key} ({dt:.0f} s): {msg}")
    print("all tests passed" if not failures else f"{failures} test(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
