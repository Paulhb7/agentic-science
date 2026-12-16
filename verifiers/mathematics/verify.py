#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Mathematics verifier of NAME: machine-checks a Lean 4 / Mathlib proof attached to a finding.

    uv run verifiers/mathematics/verify.py findings/mathematics/<id>.md --json

The finding's frontmatter must contain

    mathematics:
      statement: <plain-language statement>
      lean:
        toolchain: leanprover/lean4:v4.36.0
        mathlib_rev: v4.36.0
        files: [Main.lean]            # paths relative to <id>/lean/
        main_theorem: Namespace.name  # fully qualified

and the directory `<id>/lean/` next to the finding must contain the listed files plus
`Statement.lean`: the reference statement of `main_theorem`, proved by `sorry`.

The result is `proved: true` only if every check passes. See README.md for the checks
and the threat model. Exit code: 0 verified, 1 not verified, 2 usage error.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

VERIFIER_VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
AUDIT_PROGRAM = HERE / "lean" / "Audit.lean"
VERSIONS_FILE = HERE / "versions.json"

ALLOWED_AXIOMS = ("propext", "Classical.choice", "Quot.sound")
ALLOWED_IMPORT_ROOTS = ("Mathlib", "Std", "Batteries")
# Module roots a submitted file may not use: they belong to the toolchain, to Mathlib and its
# dependencies, or to files the verifier generates.
RESERVED_MODULE_ROOTS = {
    "Init", "Lean", "Lake", "Std", "Mathlib", "Batteries", "Aesop", "Qq", "ProofWidgets",
    "Plausible", "ImportGraph", "LeanSearchClient", "Cli", "LeanChecker", "LeanExport",
    "LeanIR", "Leanc", "LakeMain", "Cache", "Statement", "VerifierProbe", "Audit",
}
MAX_FILE_BYTES = 1_000_000
MAX_FILES = 64
MAX_MESSAGE_CHARS = 1500

TOOLCHAIN_RE = re.compile(r"^leanprover/lean4:v\d+\.\d+\.\d+(-rc\d+)?$")
MATHLIB_REV_RE = re.compile(r"^(v\d+\.\d+\.\d+(-rc\d+)?|[0-9a-f]{40})$")
IDENT_COMPONENT = r"[^\W\d][\w'!?]*"
DECL_NAME_RE = re.compile(rf"^{IDENT_COMPONENT}(\.{IDENT_COMPONENT})*$")
MODULE_COMPONENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# ---------------------------------------------------------------------------------------------
# Source policy (defence in depth; the authoritative checks are the kernel and the audit)
# ---------------------------------------------------------------------------------------------

# Tokens forbidden in proof files, by category. "blocking" categories mean the files are not
# compiled at all, because they could run code during elaboration.
FORBIDDEN_TACTICS = {"sorry", "admit", "sorryAx"}
NATIVE_TOKENS = {"native_decide", "ofReduceBool", "ofReduceNat", "trustCompiler"}
FORBIDDEN_DECLARATIONS = {"axiom", "opaque", "partial", "prelude"}
FORBIDDEN_META = {
    "unsafe", "implemented_by", "extern", "elab", "elab_rules", "macro", "macro_rules",
    "initialize", "builtin_initialize", "run_cmd", "run_elab", "run_meta", "run_tac", "by_elab",
    "simproc", "dsimproc", "simproc_decl", "dsimproc_decl", "builtin_simproc", "builtin_dsimproc",
    "register_simp_attr", "register_option", "register_label_attr", "register_builtin_option",
    "declare_aesop_rule_sets", "declare_config_elab", "MetaM", "TacticM", "TermElabM",
    "CommandElabM", "CoreM", "IO", "EIO", "BaseIO", "unsafeCast", "unsafeIO", "unsafeBaseIO",
    "unsafeEIO", "evalConst",
}
FORBIDDEN_HASH_COMMANDS = {
    "eval", "exit", "guard", "test", "time", "leansearch", "moogle", "loogle", "statesearch",
    "widget", "html", "find", "help", "lint", "count_heartbeats",
}
ALLOWED_ATTRIBUTES = {
    "simp", "simps", "norm_cast", "push_cast", "instance", "reducible", "irreducible",
    "semireducible", "inline", "noinline", "macro_inline", "always_inline", "specialize",
    "nospecialize", "ext", "symm", "refl", "trans", "congr", "gcongr", "mono", "fun_prop",
    "measurability", "continuity", "aesop", "to_additive", "to_dual", "deprecated", "nolint",
    "match_pattern", "elab_as_elim", "induction_eliminator", "cases_eliminator", "pp_nodot",
    "coe", "inherit_doc", "nontriviality", "field_simps", "grind", "bound", "default_instance",
    "class", "mfld_simps", "parity_simps", "zify_simps", "qify_simps", "rify_simps",
    "functor_norm", "expose", "local", "scoped", "wf_preprocess", "simp_arith", "norm_num_ext",
    "implicit_reducible", "instance_reducible", "push_neg",
}
ALLOWED_OPTION_PATTERNS = [
    r"maxHeartbeats", r"maxRecDepth", r"synthInstance\.maxHeartbeats", r"synthInstance\.maxSize",
    r"maxSynthPendingDepth", r"linter(\..+)?", r"pp\..+", r"autoImplicit", r"relaxedAutoImplicit",
    r"trace\..+", r"push_neg\.use_distrib", r"simprocs", r"backward\..+",
    r"exponentiation\.threshold", r"warningAsError", r"diagnostics", r"diagnostics\.threshold",
    r"profiler", r"profiler\.threshold", r"tactic\.hygienic", r"hygiene", r"Elab\.async",
    r"grind\.warning",
]
ALLOWED_OPTION_RE = re.compile(r"^(" + "|".join(ALLOWED_OPTION_PATTERNS) + r")$")

CHAR_LIT_RE = re.compile(r"'(\\(x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|.)|[^\\'\n])'")
WORD_RE = re.compile(r"(?<![\w'.!?])([^\W\d][\w'!?]*)")
HASH_CMD_RE = re.compile(r"(?<![\w'])#([A-Za-z_]\w*)")
SET_OPTION_RE = re.compile(r"\bset_option\s+([^\s]+)")
# Every `import`, anywhere (Lean accepts several on one line: `import A import B`).
IMPORT_RE = re.compile(r"(?<![\w'.])import\s+(?:all\s+)?([^\s]+)")
NATIVE_CONFIG_RE = re.compile(r"\+\s*native\b|\bnative\s*:=")


def is_ident_char(c: str) -> bool:
    return c.isalnum() or c in "_'!?"


def strip_comments(src: str) -> str:
    """Replace Lean comments by spaces (newlines kept), leaving code, strings, char literals and
    «quoted» identifiers untouched, so offsets and line numbers are preserved. String contents
    are kept on purpose: interpolated strings contain code, so scanning them is conservative."""
    out: list[str] = []
    i, n = 0, len(src)
    prev_ident = False
    while i < n:
        c = src[i]
        if src.startswith("--", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i, prev_ident = j, False
            continue
        if src.startswith("/-", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if src.startswith("/-", j):
                    depth, j = depth + 1, j + 2
                elif src.startswith("-/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            out.append(re.sub(r"[^\n]", " ", src[i:j]))
            i, prev_ident = j, False
            continue
        if c == "r" and not prev_ident:
            m = re.match(r'r(#*)"', src[i:i + 64])
            if m:
                hashes = m.group(1)
                end = src.find('"' + hashes, i + len(m.group(0)))
                j = n if end < 0 else end + 1 + len(hashes)
                out.append(src[i:j])
                i, prev_ident = j, False
                continue
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(src[i:j])
            i, prev_ident = j, False
            continue
        if c == "'" and not prev_ident:
            m = CHAR_LIT_RE.match(src, i)
            if m:
                out.append(m.group(0))
                i, prev_ident = m.end(), False
                continue
        if c == "«":
            j = src.find("»", i)
            j = n if j < 0 else j + 1
            out.append(src[i:j])
            i, prev_ident = j, True
            continue
        out.append(c)
        prev_ident = is_ident_char(c)
        i += 1
    return "".join(out)


def bracket_blocks(code: str, opener: re.Pattern[str]) -> list[tuple[int, str]]:
    """Contents of `@[...]` / `attribute [...]` blocks, with nested brackets."""
    blocks = []
    for m in opener.finditer(code):
        start = m.end()
        depth, j = 1, start
        while j < len(code) and depth:
            if code[j] in "[(":
                depth += 1
            elif code[j] in "])":
                depth -= 1
            j += 1
        blocks.append((m.start(), code[start:j - 1]))
    return blocks


def split_top_level(s: str) -> list[str]:
    parts, depth, cur = [], 0, []
    for ch in s:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return parts


ATTR_OPEN_RE = re.compile(r"@\[|\battribute\s*\[")


def attribute_names(code: str) -> list[tuple[int, str]]:
    names = []
    for pos, body in bracket_blocks(code, ATTR_OPEN_RE):
        for item in split_top_level(body):
            item = item.strip()
            item = re.sub(r"^(local|scoped)\s+", "", item).lstrip("-").strip()
            m = re.match(r"[\w.]+", item)
            if m:
                names.append((pos, m.group(0)))
            elif item:
                names.append((pos, item[:20]))
    return names


@dataclass
class Violation:
    file: str
    line: int
    category: str  # tactics | native | declarations | metaprogramming | options | imports
    detail: str

    def render(self) -> str:
        return f"{self.file}:{self.line}: {self.detail}"


@dataclass
class ScanResult:
    imports: list[tuple[str, int]] = field(default_factory=list)
    violations: list[Violation] = field(default_factory=list)
    sorry_count: int = 0


def scan_source(name: str, src: str, *, allow_sorry: bool, allow_native: bool) -> ScanResult:
    code = strip_comments(src)
    res = ScanResult()

    def line_of(pos: int) -> int:
        return code.count("\n", 0, pos) + 1

    def add(pos: int, category: str, detail: str) -> None:
        res.violations.append(Violation(name, line_of(pos), category, detail))

    for m in WORD_RE.finditer(code):
        w = m.group(1)
        if w in FORBIDDEN_TACTICS:
            if w == "sorry" and allow_sorry:
                res.sorry_count += 1
                continue
            add(m.start(), "tactics", f"`{w}` is not allowed")
        elif w in NATIVE_TOKENS and not allow_native:
            add(m.start(), "native", f"`{w}` is not allowed (native code is trusted, not checked by the kernel)")
        elif w in FORBIDDEN_DECLARATIONS:
            add(m.start(), "declarations", f"`{w}` declarations are not allowed")
        elif w in FORBIDDEN_META or w.startswith(("IO.", "Lean.Elab.", "Lean.Meta.", "System.")):
            add(m.start(), "metaprogramming", f"`{w}` (metaprogramming or effectful code) is not allowed")
    if not allow_native:
        for m in NATIVE_CONFIG_RE.finditer(code):
            add(m.start(), "native", "native evaluation (`+native` / `native := ...`) is not allowed")
    for m in HASH_CMD_RE.finditer(code):
        if m.group(1) in FORBIDDEN_HASH_COMMANDS:
            add(m.start(), "metaprogramming", f"`#{m.group(1)}` is not allowed")
    for m in SET_OPTION_RE.finditer(code):
        opt = m.group(1)
        if not ALLOWED_OPTION_RE.match(opt):
            add(m.start(), "options", f"`set_option {opt}` is not allowed (only performance, linter and pretty-printing options)")
    for pos, attr in attribute_names(code):
        if attr not in ALLOWED_ATTRIBUTES:
            add(pos, "metaprogramming", f"attribute `{attr}` is not in the allowlist")
    for m in IMPORT_RE.finditer(code):
        res.imports.append((m.group(1), line_of(m.start())))
    return res


def import_allowed(mod: str, submitted: set[str]) -> bool:
    if mod in submitted:
        return True
    root = mod.split(".")[0]
    return root in ALLOWED_IMPORT_ROOTS


# ---------------------------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------------------------


def clip(s: str, limit: int = MAX_MESSAGE_CHARS) -> str:
    s = s.strip()
    return s if len(s) <= limit else s[:limit] + f"... [{len(s) - limit} more characters]"


class Report:
    def __init__(self) -> None:
        self.checks: list[dict] = []
        self.timings: dict[str, float] = {}
        self.extra: dict = {}
        self.infra_error = False

    def add(self, name: str, ok: bool, message: str) -> bool:
        self.checks.append({"name": name, "ok": bool(ok), "message": clip(message)})
        return ok

    def amend(self, name: str, ok: bool, message: str) -> None:
        for c in self.checks:
            if c["name"] == name:
                c["ok"], c["message"] = bool(ok), clip(message)
                return
        self.add(name, ok, message)

    def skip(self, names: list[str], reason: str) -> None:
        for n in names:
            if not any(c["name"] == n for c in self.checks):
                self.add(n, False, f"not run: {reason}")

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(c["ok"] for c in self.checks)

    @contextlib.contextmanager
    def timed(self, step: str):
        t0 = time.monotonic()
        try:
            yield
        finally:
            self.timings[step] = round(self.timings.get(step, 0.0) + time.monotonic() - t0, 2)


ALL_CHECKS = [
    "frontmatter", "lean-metadata", "pinned-versions", "lean-files", "imports",
    "no-sorry-admit", "no-native-decide", "no-new-axioms-or-opaque", "no-metaprogramming",
    "options", "workspace", "statement-compiles", "proof-compiles", "main-theorem",
    "statement-match", "axioms", "declarations-audit", "kernel-replay",
]

# ---------------------------------------------------------------------------------------------
# Frontmatter
# ---------------------------------------------------------------------------------------------


def read_frontmatter(path: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError as e:  # pragma: no cover
        raise RuntimeError("PyYAML is required: run with `uv run verify.py ...` or `pip install pyyaml`") from e
    text = path.read_text(encoding="utf-8")
    if text.startswith("﻿"):
        text = text[1:]
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(\r?\n|$)", text, re.S)
    if not m:
        raise ValueError("no YAML frontmatter delimited by '---' lines")
    data = yaml.safe_load(m.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    return data


def load_versions() -> dict:
    return json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------------------------
# Toolchain and pinned workspace (trusted; this is the only step that uses the network)
# ---------------------------------------------------------------------------------------------


def toolchain_dir_name(toolchain: str) -> str:
    # elan stores `leanprover/lean4:v4.36.0` as `leanprover--lean4---v4.36.0`
    return toolchain.replace("/", "--").replace(":", "---")


def safe_dir_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


@dataclass
class Workspace:
    root: Path
    toolchain_dir: Path
    lean_path: list[Path]
    mathlib_commit: str

    @property
    def bin(self) -> Path:
        return self.toolchain_dir / "bin"


def run_trusted(cmd: list[str], cwd: Path, env: dict, timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, env=env, timeout=timeout, capture_output=True, text=True)


def prepare_workspace(toolchain: str, mathlib_rev: str, *, elan_home: Path, cache_dir: Path,
                      offline: bool, slim: bool, timeout: float) -> Workspace:
    tc_dir = elan_home / "toolchains" / toolchain_dir_name(toolchain)
    ws = cache_dir / "workspaces" / safe_dir_name(mathlib_rev)
    ready = ws / "verifier-ready.json"
    if ready.is_file() and tc_dir.is_dir():
        info = json.loads(ready.read_text())
        if info.get("toolchain") == toolchain and info.get("mathlib_rev") == mathlib_rev:
            lp = [ws / p for p in info["lean_path_rel"]] + [tc_dir / "lib" / "lean"]
            if (ws / info["mathlib_olean_rel"]).is_file():
                return Workspace(ws, tc_dir, lp, info.get("mathlib_commit", ""))
    if offline:
        raise RuntimeError(
            f"no prepared workspace for {toolchain} / Mathlib {mathlib_rev} in {cache_dir} "
            f"(toolchain dir {'found' if tc_dir.is_dir() else 'missing'}); run once with network "
            "access and --prepare-only")

    base_env = {k: v for k, v in os.environ.items() if k in ("HOME", "USER", "LANG", "TMPDIR", "SSL_CERT_FILE")}
    base_env["ELAN_HOME"] = str(elan_home)
    if not tc_dir.is_dir():
        elan = shutil.which("elan") or str(elan_home / "bin" / "elan")
        if not Path(elan).exists():
            raise RuntimeError("elan is not installed; see verifiers/mathematics/README.md")
        r = run_trusted([elan, "toolchain", "install", toolchain], Path.cwd(),
                        {**base_env, "PATH": os.environ.get("PATH", "")}, timeout)
        if r.returncode != 0 or not tc_dir.is_dir():
            raise RuntimeError(f"could not install toolchain {toolchain}: {clip(r.stderr)}")

    ws.mkdir(parents=True, exist_ok=True)
    env = {**base_env, "PATH": f"{tc_dir / 'bin'}:/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
           "MATHLIB_CACHE_DIR": str(cache_dir / "mathlib-cache")}
    lock_path = ws / ".prepare.lock"
    with open(lock_path, "w") as lock:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        except ImportError:  # pragma: no cover
            pass
        (ws / "lean-toolchain").write_text(toolchain + "\n")
        (ws / "lakefile.toml").write_text(
            'name = "verify_base"\n\n[[require]]\nname = "mathlib"\n'
            'git = "https://github.com/leanprover-community/mathlib4"\n'
            f'rev = "{mathlib_rev}"\n')
        mathlib_pkg = ws / ".lake" / "packages" / "mathlib"
        if not (ws / "lake-manifest.json").is_file() or not mathlib_pkg.is_dir():
            r = run_trusted(["lake", "update"], ws, env, timeout)
            if r.returncode != 0:
                raise RuntimeError(f"`lake update` failed: {clip(r.stdout + r.stderr)}")
        pinned_tc = (mathlib_pkg / "lean-toolchain").read_text().strip()
        if pinned_tc != toolchain:
            raise RuntimeError(f"Mathlib {mathlib_rev} requires toolchain {pinned_tc}, not {toolchain}")
        mathlib_olean = mathlib_pkg / ".lake" / "build" / "lib" / "lean" / "Mathlib.olean"
        if not mathlib_olean.is_file():
            r = run_trusted(["lake", "exe", "cache", "get"], ws, env, timeout)
            if r.returncode != 0 or not mathlib_olean.is_file():
                raise RuntimeError(f"`lake exe cache get` failed: {clip(r.stdout + r.stderr)}")
        r = run_trusted(["lake", "env", "printenv", "LEAN_PATH"], ws, env, 600)
        if r.returncode != 0:
            raise RuntimeError(f"`lake env` failed: {clip(r.stderr)}")
        rel = []
        for p in r.stdout.strip().split(os.pathsep):
            pp = Path(p).resolve()
            with contextlib.suppress(ValueError):
                rel.append(str(pp.relative_to(ws.resolve())))
        manifest = json.loads((ws / "lake-manifest.json").read_text())
        commit = next((p.get("rev", "") for p in manifest.get("packages", []) if p.get("name") == "mathlib"), "")
        if slim:
            for p in (ws / ".lake" / "packages").glob("*/.lake/build/**/*"):
                if p.is_file() and (p.name.endswith((".c", ".c.hash", ".ilean", ".ilean.hash"))):
                    p.unlink()
            shutil.rmtree(cache_dir / "mathlib-cache", ignore_errors=True)
        ready.write_text(json.dumps({
            "toolchain": toolchain, "mathlib_rev": mathlib_rev, "mathlib_commit": commit,
            "lean_path_rel": rel,
            "mathlib_olean_rel": str(mathlib_olean.relative_to(ws)),
            "prepared_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "verifier_version": VERIFIER_VERSION,
        }, indent=2))
    lp = [ws / p for p in rel] + [tc_dir / "lib" / "lean"]
    return Workspace(ws, tc_dir, lp, commit)


# ---------------------------------------------------------------------------------------------
# Running untrusted Lean (elaboration can execute code: sandbox, minimal env, limits)
# ---------------------------------------------------------------------------------------------


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    seconds: float
    timed_out: bool


def detect_sandbox(mode: str) -> str:
    if mode == "none":
        return "none"
    if mode in ("auto", "macos") and sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").exists():
        return "macos"
    if mode in ("auto", "bwrap") and sys.platform.startswith("linux") and shutil.which("bwrap"):
        return "bwrap"
    if mode == "auto":
        return "none"
    raise RuntimeError(f"sandbox '{mode}' is not available on this machine")


def sbpl_quote(p: Path) -> str:
    return '"' + str(p).replace("\\", "\\\\").replace('"', '\\"') + '"'


def sandbox_wrap(cmd: list[str], mode: str, *, writable: Path, readable: list[Path]) -> list[str]:
    if mode == "macos":
        home = Path.home().resolve()
        rules = [
            "(version 1)",
            "(allow default)",
            "(deny network*)",
            "(deny file-write*)",
            f"(allow file-write* (subpath {sbpl_quote(writable)}) (regex #\"^/dev/\"))",
            # nothing from the user's home except the toolchain, the Mathlib cache and the run dir
            f"(deny file-read-data (subpath {sbpl_quote(home)}))",
            "(allow file-read-data " + " ".join(f"(subpath {sbpl_quote(p)})" for p in [writable, *readable]) + ")",
        ]
        return ["/usr/bin/sandbox-exec", "-p", "\n".join(rules), *cmd]
    if mode == "bwrap":
        args = ["bwrap", "--die-with-parent", "--new-session", "--unshare-all",
                "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"]
        for hidden in {"/home", "/root", str(Path.home())}:
            if Path(hidden).is_dir():
                args += ["--tmpfs", hidden]
        for p in readable:
            args += ["--ro-bind", str(p), str(p)]
        args += ["--bind", str(writable), str(writable)]
        return [*args, *cmd]
    return cmd


def run_untrusted(cmd: list[str], *, cwd: Path, lean_path: list[Path], ws: Workspace, sandbox: str,
                  writable: Path, readable: list[Path], timeout: float) -> RunResult:
    env = {
        "PATH": f"{ws.bin}:/usr/bin:/bin",
        "LEAN_PATH": os.pathsep.join(str(p) for p in lean_path),
        "HOME": str(writable),
        "TMPDIR": str(writable),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
    }
    full = sandbox_wrap(cmd, sandbox, writable=writable, readable=readable)

    def limits() -> None:  # runs in the child before exec (POSIX only)
        import resource
        with contextlib.suppress(Exception):
            cpu = int(timeout * 4) + 60  # CPU seconds, several threads
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        with contextlib.suppress(Exception):
            fsize = 2 * 1024 ** 3  # no single output file above 2 GiB
            resource.setrlimit(resource.RLIMIT_FSIZE, (fsize, fsize))
        with contextlib.suppress(Exception):
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    t0 = time.monotonic()
    proc = subprocess.Popen(full, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, errors="replace", start_new_session=True,
                            preexec_fn=limits if os.name == "posix" else None)
    try:
        out, err = proc.communicate(timeout=max(1.0, timeout))
        timed_out = False
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, 9)
        out, err = proc.communicate()
        timed_out = True
    return RunResult(proc.returncode, out or "", err or "", round(time.monotonic() - t0, 2), timed_out)


@dataclass
class LeanMessage:
    severity: str
    text: str
    file: str
    line: int


def parse_lean_json(stdout: str) -> tuple[list[LeanMessage], list[str]]:
    msgs, raw = [], []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            raw.append(line)
            continue
        if not isinstance(obj, dict) or "severity" not in obj:
            raw.append(line)
            continue
        pos = obj.get("pos") or {}
        msgs.append(LeanMessage(obj.get("severity", ""), str(obj.get("data", "")),
                                Path(str(obj.get("fileName", ""))).name, int(pos.get("line", 0) or 0)))
    return msgs, raw


def describe_failure(r: RunResult, msgs: list[LeanMessage], raw: list[str], what: str) -> str:
    if r.timed_out:
        return f"{what}: timed out after {r.seconds:.0f} s"
    errs = [f"{m.file}:{m.line}: {m.text}" for m in msgs if m.severity == "error"]
    extra = raw + ([r.stderr.strip()] if r.stderr.strip() else [])
    detail = "; ".join(errs[:5] + extra[:3]) or f"exit code {r.returncode}"
    if "excessive memory" in detail or "memory_exception" in detail:
        detail = "memory limit exceeded: " + detail
    return f"{what} failed: {detail}"


# ---------------------------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------------------------


def normalize_file_entry(entry: str) -> str:
    """`files` entries are relative to the asset folder <id>/ (schema `asset_path`), so the
    canonical form is `lean/Main.lean`; a bare `Main.lean` is read as `lean/Main.lean`.
    Returns the path relative to <id>/lean/."""
    rel = entry.strip()
    while rel.startswith("./"):
        rel = rel[2:]
    if rel.startswith("lean/"):
        rel = rel[len("lean/"):]
    return rel


def domain_config() -> dict:
    """`verifier_config` of domains/mathematics.yml, when the verifier runs inside the repository."""
    path = HERE.parent.parent / "domains" / "mathematics.yml"
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        cfg = data.get("verifier_config") or {}
        return cfg if isinstance(cfg, dict) else {}
    except Exception:  # noqa: BLE001 (absent or unreadable: defaults apply)
        return {}


def module_name(rel: str) -> str:
    return rel[: -len(".lean")].replace("/", ".")


def topo_order(mods: dict[str, list[str]]) -> list[str]:
    order, state = [], {}

    def visit(m: str, stack: list[str]) -> None:
        if state.get(m) == 2:
            return
        if state.get(m) == 1:
            raise ValueError("import cycle: " + " -> ".join(stack + [m]))
        state[m] = 1
        for d in mods[m]:
            if d in mods:
                visit(d, stack + [m])
        state[m] = 2
        order.append(m)

    for m in sorted(mods):
        visit(m, [])
    return order


AXIOMS_LINE_RE = re.compile(r"^'(?P<name>.+)' depends on axioms: \[(?P<axioms>.*)\]$", re.S)
NO_AXIOMS_RE = re.compile(r"^'(?P<name>.+)' does not depend on any axioms", re.S)


def axiom_allowed(ax: str, allow_native: bool) -> bool:
    return ax in ALLOWED_AXIOMS or (allow_native and "._native." in f".{ax}.")


def verify(finding: Path, opts: argparse.Namespace) -> dict:
    rep = Report()
    t_start = time.monotonic()
    deadline = t_start + opts.total_timeout
    finding = finding.resolve()
    rep.extra["finding"] = str(finding.name)

    def remaining(cap: float) -> float:
        return max(1.0, min(cap, deadline - time.monotonic()))

    def finish() -> dict:
        rep.skip(ALL_CHECKS, "an earlier check failed")
        order = {n: i for i, n in enumerate(ALL_CHECKS)}
        rep.checks.sort(key=lambda c: order.get(c["name"], 99))
        rep.timings["total"] = round(time.monotonic() - t_start, 2)
        return {
            "ok": rep.ok,
            "proved": rep.ok,
            "checks": rep.checks,
            "verifier": "mathematics",
            "verifier_version": VERIFIER_VERSION,
            "infra_error": rep.infra_error,
            **rep.extra,
            "timings": rep.timings,
        }

    # 1. frontmatter and the mathematics.lean block -------------------------------------------
    try:
        fm = read_frontmatter(finding)
    except Exception as e:  # noqa: BLE001
        rep.add("frontmatter", False, f"cannot read frontmatter: {e}")
        return finish()
    fid = str(fm.get("id") or finding.stem)
    rep.extra["id"] = fid
    problems = []
    if fm.get("domain") != "mathematics":
        problems.append(f"domain is {fm.get('domain')!r}, expected 'mathematics'")
    if fid != finding.stem:
        problems.append(f"id {fid!r} does not match the file name {finding.stem!r}")
    math = fm.get("mathematics")
    has_block = isinstance(math, dict) and math.get("lean") is not None
    if not problems and not has_block and not (finding.parent / fid / "lean").exists():
        # A Lean proof is optional: the finding is valid, it just carries no formal proof.
        return {
            "ok": True,
            "proved": False,
            "checks": [{"name": "lean-proof", "ok": True, "severity": "info",
                        "message": "No Lean proof in this entry: nothing to check formally."}],
            "verifier": "mathematics",
            "verifier_version": VERIFIER_VERSION,
            "infra_error": False,
            **rep.extra,
            "timings": {"total": round(time.monotonic() - t_start, 2)},
        }
    if not isinstance(math, dict) or not isinstance(math.get("lean"), dict):
        problems.append("missing `mathematics.lean` block")
    if problems:
        rep.add("frontmatter", False, "; ".join(problems))
        return finish()
    rep.add("frontmatter", True, "domain mathematics with a `mathematics.lean` block")
    lean = math["lean"]
    rep.extra["claimed_statement"] = str(math.get("statement", ""))

    toolchain = str(lean.get("toolchain", "")).strip()
    mathlib_rev = str(lean.get("mathlib_rev", "")).strip()
    files = lean.get("files")
    main = str(lean.get("main_theorem", "")).strip()
    problems = []
    if not TOOLCHAIN_RE.match(toolchain):
        problems.append(f"toolchain {toolchain!r} must look like 'leanprover/lean4:v4.36.0'")
    if not MATHLIB_REV_RE.match(mathlib_rev):
        problems.append(f"mathlib_rev {mathlib_rev!r} must be a release tag (v4.36.0) or a 40-hex commit")
    if not isinstance(files, list) or not files or not all(isinstance(f, str) for f in files):
        problems.append("files must be a non-empty list of paths relative to <id>/lean/")
        files = []
    if len(files) > MAX_FILES:
        problems.append(f"at most {MAX_FILES} files")
    if not DECL_NAME_RE.match(main):
        problems.append(f"main_theorem {main!r} must be a fully qualified Lean name")
    if not math.get("statement"):
        problems.append("mathematics.statement (plain-language statement) is missing")
    rep.extra.update({"toolchain": toolchain, "mathlib_rev": mathlib_rev, "main_theorem": main})
    if problems:
        rep.add("lean-metadata", False, "; ".join(problems))
        return finish()
    rep.add("lean-metadata", True, f"{len(files)} file(s), main theorem {main}")

    versions = load_versions()
    pins = {(v["toolchain"], v["mathlib_rev"]) for v in versions["supported"]}
    if (toolchain, mathlib_rev) in pins:
        rep.add("pinned-versions", True, f"{toolchain} with Mathlib {mathlib_rev} is a supported pin")
    elif opts.allow_unlisted_pins:
        rep.add("pinned-versions", True, f"{toolchain} with Mathlib {mathlib_rev} is not listed in versions.json (accepted by --allow-unlisted-pins)")
    else:
        d = versions["default"]
        rep.add("pinned-versions", False,
                f"{toolchain} / Mathlib {mathlib_rev} is not a supported pin; use {d['toolchain']} with Mathlib {d['mathlib_rev']} "
                "(or ask maintainers to add the pin to verifiers/mathematics/versions.json)")
        return finish()

    # 2. files ---------------------------------------------------------------------------------
    lean_dir = finding.parent / fid / "lean"
    problems = []
    rels: list[str] = []
    if not lean_dir.is_dir() or lean_dir.is_symlink():
        rep.add("lean-files", False, f"directory {fid}/lean/ not found next to the finding")
        return finish()
    lean_root = lean_dir.resolve()
    if not str(lean_root).startswith(str(finding.parent.resolve()) + os.sep) or (finding.parent / fid).is_symlink():
        rep.add("lean-files", False, f"{fid}/lean/ must be a real directory next to the finding (no symlinks)")
        return finish()
    for f in files:
        rel = normalize_file_entry(f)
        p = Path(rel)
        if p.is_absolute() or ".." in p.parts or not rel.endswith(".lean"):
            problems.append(f"{f!r}: must be a relative .lean path inside {fid}/lean/")
            continue
        if rel == "Statement.lean":
            problems.append("Statement.lean is the reference statement: do not list it in `files`")
            continue
        comps = rel[:-5].split("/")
        if not all(MODULE_COMPONENT_RE.match(c) for c in comps):
            problems.append(f"{f!r}: path components must be ASCII identifiers (they become module names)")
            continue
        if comps[0] in RESERVED_MODULE_ROOTS:
            problems.append(f"{f!r}: module root {comps[0]!r} is reserved")
            continue
        full = lean_dir / rel
        if not full.is_file() or full.is_symlink() or not str(full.resolve()).startswith(str(lean_root) + os.sep):
            problems.append(f"{f!r}: not a regular file inside {fid}/lean/")
            continue
        if full.stat().st_size > MAX_FILE_BYTES:
            problems.append(f"{f!r}: larger than 1 MB")
            continue
        rels.append(rel)
    if len(set(rels)) != len(rels):
        problems.append("files are listed twice")
    stmt_file = lean_dir / "Statement.lean"
    if not stmt_file.is_file() or stmt_file.is_symlink():
        problems.append("Statement.lean (reference statement proved by `sorry`) is missing")
    listed = set(rels) | {"Statement.lean"}
    unlisted = sorted(str(p.relative_to(lean_dir)) for p in lean_dir.rglob("*.lean") if str(p.relative_to(lean_dir)) not in listed)
    if unlisted:
        problems.append(f"Lean files not listed in `files`: {', '.join(unlisted[:10])}")
    if problems:
        rep.add("lean-files", False, "; ".join(problems))
        return finish()
    rep.add("lean-files", True, f"Statement.lean + {', '.join(rels)}")

    # 3. source policy -------------------------------------------------------------------------
    allow_native = opts.allow_native_decide or domain_config().get("allow_native_decide") is True
    submitted = {module_name(r): r for r in rels}
    sources = {r: (lean_dir / r).read_text(encoding="utf-8", errors="replace") for r in rels}
    stmt_src = stmt_file.read_text(encoding="utf-8", errors="replace")
    scans = {r: scan_source(r, s, allow_sorry=False, allow_native=allow_native) for r, s in sources.items()}
    stmt_scan = scan_source("Statement.lean", stmt_src, allow_sorry=True, allow_native=allow_native)
    violations = [v for s in scans.values() for v in s.violations] + stmt_scan.violations

    import_problems = []
    deps: dict[str, list[str]] = {}
    for r, s in scans.items():
        deps[module_name(r)] = [m for m, _ in s.imports]
        for m, line in s.imports:
            if not import_allowed(m, set(submitted)):
                import_problems.append(f"{r}:{line}: import {m} (only Mathlib, Std, Batteries and the submitted files)")
            elif m == module_name(r):
                import_problems.append(f"{r}:{line}: imports itself")
    for m, line in stmt_scan.imports:
        if m.split(".")[0] not in ALLOWED_IMPORT_ROOTS:
            import_problems.append(f"Statement.lean:{line}: import {m} (the statement may import only Mathlib, Std and Batteries)")
    try:
        order = topo_order(deps)
    except ValueError as e:
        import_problems.append(str(e))
        order = []
    rep.add("imports", not import_problems,
            "; ".join(import_problems) or "only Mathlib/Std/Batteries and submitted modules are imported")

    def report_category(check: str, cats: set[str], ok_msg: str) -> bool:
        vs = [v for v in violations if v.category in cats]
        return rep.add(check, not vs, "; ".join(v.render() for v in vs[:12]) + (f" (+{len(vs) - 12} more)" if len(vs) > 12 else "") if vs else ok_msg)

    report_category("no-sorry-admit", {"tactics"}, "no `sorry`/`admit` in the proof files")
    report_category("no-native-decide", {"native"},
                    "`native_decide` allowed by configuration" if allow_native else "no `native_decide` or native evaluation")
    report_category("no-new-axioms-or-opaque", {"declarations"}, "no `axiom`, `opaque`, `partial` or `prelude`")
    report_category("no-metaprogramming", {"metaprogramming"},
                    "no `implemented_by`/`extern`/`unsafe`, no elaborators, macros, `#eval` or initializers")
    report_category("options", {"options"}, "no `set_option` outside the allowlist")
    if stmt_scan.sorry_count == 0:
        rep.add("statement-compiles", False, "Statement.lean must state the main theorem with `sorry` as its proof")

    blocking = bool(import_problems) or any(v.category == "metaprogramming" for v in violations)
    if blocking:
        rep.skip(["workspace", "statement-compiles", "proof-compiles", "main-theorem", "statement-match",
                  "axioms", "declarations-audit", "kernel-replay"],
                 "the source policy forbids compiling these files (imports or metaprogramming)")
        return finish()

    # 4. pinned workspace -------------------------------------------------------------------------
    try:
        with rep.timed("workspace"):
            ws = prepare_workspace(toolchain, mathlib_rev, elan_home=opts.elan_home, cache_dir=opts.cache_dir,
                                   offline=opts.offline, slim=opts.slim, timeout=opts.prepare_timeout)
        rep.add("workspace", True, f"Lean {toolchain.split(':')[1]}, Mathlib {mathlib_rev}"
                + (f" ({ws.mathlib_commit[:12]})" if ws.mathlib_commit else "") + f", cache {ws.root}")
        rep.extra["mathlib_commit"] = ws.mathlib_commit
    except Exception as e:  # noqa: BLE001
        rep.infra_error = True
        rep.add("workspace", False, f"could not prepare the pinned Lean/Mathlib workspace: {e}")
        return finish()
    if opts.prepare_only:
        rep.extra["prepare_only"] = True
        return finish()

    try:
        sandbox = detect_sandbox(opts.sandbox)
    except RuntimeError as e:
        rep.infra_error = True
        rep.add("statement-compiles", False, str(e))
        return finish()
    rep.extra["sandbox"] = sandbox

    lean_bin = str(ws.bin / "lean")
    mem = ["-M", str(opts.memory_mb)]
    work_parent = opts.work_dir.resolve() if opts.work_dir else None
    run_dir = Path(tempfile.mkdtemp(prefix="math-verify-", dir=work_parent)).resolve()
    readable = [ws.root.resolve(), ws.toolchain_dir.resolve(), HERE]
    if opts.keep_work_dir:
        rep.extra["work_dir"] = str(run_dir)
    try:
        return _verify_build(rep, finish, remaining, opts, ws, sandbox, lean_bin, mem, run_dir, readable,
                             rels, order, submitted, stmt_src, sources, main, allow_native)
    finally:
        if not opts.keep_work_dir:
            shutil.rmtree(run_dir, ignore_errors=True)


def _verify_build(rep, finish, remaining, opts, ws, sandbox, lean_bin, mem, run_dir, readable,
                  rels, order, submitted, stmt_src, sources, main, allow_native) -> dict:
    base_lp = list(ws.lean_path)
    # a submitted module must not shadow anything on the pinned search path
    roots_on_path: set[str] = set()
    for d in base_lp:
        with contextlib.suppress(OSError):
            for entry in os.listdir(d):
                if entry.endswith(".olean") or (d / entry).is_dir():
                    roots_on_path.add(entry.split(".")[0])
    clash = sorted({m.split(".")[0] for m in order} & roots_on_path)
    if clash:
        rep.amend("lean-files", False, f"submitted module roots {clash} collide with modules of the toolchain or Mathlib")
        rep.skip(["statement-compiles"], "module names collide with the search path")
        return finish()

    def run(cmd, cwd, lean_path, cap):
        return run_untrusted(cmd, cwd=cwd, lean_path=lean_path, ws=ws, sandbox=sandbox, writable=run_dir,
                             readable=readable, timeout=remaining(cap))

    # 5. reference statement, compiled on its own ---------------------------------------------------
    stmt_src_dir, stmt_build = run_dir / "statement" / "src", run_dir / "statement" / "build"
    stmt_src_dir.mkdir(parents=True)
    stmt_build.mkdir(parents=True)
    n_stmt_lines = stmt_src.count("\n") + 1
    (stmt_src_dir / "Statement.lean").write_text(stmt_src + f"\n\n#check {main}\n", encoding="utf-8")
    with rep.timed("statement"):
        r = run([lean_bin, "--json", *mem, "-R", str(stmt_src_dir), "-o", str(stmt_build / "Statement.olean"),
                 str(stmt_src_dir / "Statement.lean")], stmt_src_dir, base_lp + [stmt_build], opts.timeout)
    msgs, raw = parse_lean_json(r.stdout)
    reference_pp = next((m.text for m in msgs if m.severity == "information" and m.line > n_stmt_lines), "")
    if r.returncode != 0 or r.timed_out or any(m.severity == "error" for m in msgs):
        rep.add("statement-compiles", False, describe_failure(r, msgs, raw, "Statement.lean"))
        return finish()
    if not reference_pp:
        rep.add("statement-compiles", False, f"Statement.lean compiles but does not declare {main}")
        return finish()
    if not any(c["name"] == "statement-compiles" for c in rep.checks):
        rep.add("statement-compiles", True, f"reference statement: {reference_pp}")
    rep.extra["reference_statement"] = reference_pp

    # 6. submitted files, in dependency order ------------------------------------------------------
    src_dir, build = run_dir / "proof" / "src", run_dir / "proof" / "build"
    for rel in rels:
        (src_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        (src_dir / rel).write_text(sources[rel], encoding="utf-8")
    build.mkdir(parents=True)
    proof_lp = base_lp + [build]
    sorry_warnings: list[str] = []
    compiled = []
    with rep.timed("proof"):
        for mod in order:
            rel = submitted[mod]
            out = build / (rel[:-5] + ".olean")
            out.parent.mkdir(parents=True, exist_ok=True)
            r = run([lean_bin, "--json", *mem, "-R", str(src_dir), "-o", str(out), str(src_dir / rel)],
                    src_dir, proof_lp, opts.timeout)
            msgs, raw = parse_lean_json(r.stdout)
            sorry_warnings += [f"{m.file}:{m.line}: {m.text}" for m in msgs
                               if m.severity == "warning" and "sorry" in m.text]
            if r.returncode != 0 or r.timed_out or any(m.severity == "error" for m in msgs) or not out.is_file():
                rep.add("proof-compiles", False, describe_failure(r, msgs, raw, rel))
                return finish()
            compiled.append(f"{rel} ({r.seconds:.0f} s)")
    if sorry_warnings:
        rep.add("proof-compiles", False, "compiles with `sorry`: " + "; ".join(sorry_warnings[:5]))
    else:
        rep.add("proof-compiles", True, "compiled without errors or `sorry`: " + ", ".join(compiled))

    # 7. #print axioms and the pretty-printed statement, from a generated probe file -----------------
    probe_dir = run_dir / "probe"
    probe_dir.mkdir()
    probe = "".join(f"import {m}\n" for m in order) + f"\n#print axioms {main}\n#check {main}\n"
    (probe_dir / "VerifierProbe.lean").write_text(probe, encoding="utf-8")
    with rep.timed("print_axioms"):
        r = run([lean_bin, "--json", *mem, str(probe_dir / "VerifierProbe.lean")], probe_dir, proof_lp, opts.timeout)
    msgs, raw = parse_lean_json(r.stdout)
    printed_axioms: list[str] | None = None
    submission_pp = ""
    for m in msgs:
        if m.severity != "information":
            continue
        if (mm := AXIOMS_LINE_RE.match(m.text.strip())):
            printed_axioms = [a.strip() for a in mm.group("axioms").split(",") if a.strip()]
        elif NO_AXIOMS_RE.match(m.text.strip()):
            printed_axioms = []
        elif m.text.strip():
            submission_pp = m.text.strip()
    probe_error = None
    if r.returncode != 0 or r.timed_out or any(m.severity == "error" for m in msgs):
        probe_error = describe_failure(r, msgs, raw, f"#print axioms {main}")

    # 8. trusted audit: statement equality, axioms by term traversal, declaration audit -------------
    audit_cmd = [lean_bin, *mem, "--run", str(AUDIT_PROGRAM), "--main", main, "--statement-module", "Statement",
                 "--proof-modules", ",".join(order),
                 "--allowed", ",".join(ALLOWED_AXIOMS)] + (["--allow-native"] if allow_native else [])
    with rep.timed("audit"):
        r = run(audit_cmd, run_dir, base_lp + [stmt_build, build], opts.timeout)
    audit = None
    for line in reversed(r.stdout.strip().splitlines()):
        with contextlib.suppress(json.JSONDecodeError):
            audit = json.loads(line)
            break
    if audit is None or r.returncode != 0:
        msg = "audit program failed: " + clip((r.stderr or r.stdout or f"exit {r.returncode}"), 600)
        if r.timed_out:
            msg = f"audit program timed out after {r.seconds:.0f} s"
        rep.add("main-theorem", False, msg)
        return finish()

    # main theorem
    if not audit["submission_found"]:
        rep.add("main-theorem", False, f"{main} is not declared by the submitted files")
    elif audit["submission_kind"] != "theorem":
        rep.add("main-theorem", False, f"{main} is a {audit['submission_kind']}, not a theorem")
    elif not audit["submission_module_is_submitted"]:
        rep.add("main-theorem", False, f"{main} comes from {audit['submission_module']}, not from the submitted files")
    else:
        rep.add("main-theorem", True, f"{main} is a theorem declared in {audit['submission_module']}")

    # statement equality
    stmt_problems = []
    if not audit["reference_found"] or audit["reference_module"] != "Statement":
        stmt_problems.append(f"{main} is not declared in Statement.lean")
    if not audit["type_match"]:
        stmt_problems.append(audit["type_mismatch"])
    for p in audit["statement_dependency_problems"]:
        stmt_problems.append(f"definition {p['name']} used by the statement: {p['problem']}")
    for p in audit["statement_problems"]:
        stmt_problems.append(f"Statement.lean declaration {p['name']}: {', '.join(p['problems'])}")
    pp = reference_pp or submission_pp
    rep.extra["statement"] = pp
    if stmt_problems:
        msg = "; ".join(stmt_problems) + f". Reference: {reference_pp}"
        if submission_pp and submission_pp != reference_pp:
            msg += f" | Submitted: {submission_pp}"
        rep.add("statement-match", False, msg)
    else:
        rep.add("statement-match", True, f"elaborated type identical to Statement.lean: {pp}")

    # axioms: `#print axioms` and the independent traversal must agree and stay in the allowed set
    traversed = list(audit["main_axioms"])
    rep.extra["axioms"] = traversed
    bad = [a for a in traversed if not axiom_allowed(a, allow_native)]
    problems = []
    if probe_error:
        problems.append(probe_error)
    elif printed_axioms is None:
        problems.append("no `#print axioms` output")
    else:
        rep.extra["print_axioms"] = printed_axioms
        if sorted(printed_axioms) != sorted(traversed):
            problems.append(f"`#print axioms` reports {printed_axioms} but the proof terms use {traversed}")
        bad += [a for a in printed_axioms if not axiom_allowed(a, allow_native) and a not in bad]
    if bad:
        problems.append(f"depends on non-standard axioms {bad}; allowed: {list(ALLOWED_AXIOMS)}")
    if audit["main_missing_constants"]:
        problems.append(f"unknown constants in the proof: {audit['main_missing_constants'][:5]}")
    rep.add("axioms", not problems, "; ".join(problems) or f"#print axioms {main}: [{', '.join(traversed)}]")

    # every submitted declaration
    sub_problems = [f"{p['name']} ({p['kind']}): {', '.join(p['problems'])}" for p in audit["submission_problems"]]
    rep.add("declarations-audit", not sub_problems,
            "; ".join(sub_problems[:10]) or f"{audit['submission_declarations']} submitted declarations: no axiom, opaque, unsafe or `sorry`")

    # 9. kernel replay of every submitted module (detects environment hacking) ------------------------
    checker = ws.bin / "leanchecker"
    if not checker.exists():
        rep.add("kernel-replay", False, "leanchecker is missing from the toolchain")
    else:
        # One process per module: leanchecker v4.36.0 segfaults (SIGSEGV) when a single call
        # replays several modules in parallel, so modules are replayed one at a time.
        failures = []
        with rep.timed("kernel_replay"):
            for mod in order:
                r = run([str(checker), mod], run_dir, base_lp + [build], opts.timeout)
                if r.returncode != 0 or r.timed_out:
                    why = "timed out" if r.timed_out else clip(r.stderr or r.stdout or f"exit {r.returncode}", 400)
                    failures.append(f"{mod}: {why}")
        rep.add("kernel-replay", not failures,
                "; ".join(failures) or f"leanchecker replayed {len(order)} module(s) through the Lean kernel")
    return finish()


# ---------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------


def default_cache_dir() -> Path:
    env = os.environ.get("MATH_VERIFIER_CACHE")
    if env:
        return Path(env)
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "registry-verifiers" / "mathematics"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify the Lean proof of a mathematics finding.")
    ap.add_argument("finding", type=Path, help="path to findings/mathematics/<id>.md")
    ap.add_argument("--json", action="store_true", help="print the JSON result only")
    ap.add_argument("--offline", action="store_true", help="never use the network (fail if the workspace is not prepared)")
    ap.add_argument("--prepare-only", action="store_true", help="only install the toolchain and the pinned Mathlib cache")
    ap.add_argument("--slim", action="store_true", help="after preparing, delete build files not needed for checking (.c, .ilean) and the download cache")
    ap.add_argument("--allow-native-decide", action="store_true",
                    default=os.environ.get("MATH_VERIFIER_ALLOW_NATIVE_DECIDE") == "1",
                    help="accept native_decide (adds trust in the compiler; off by default)")
    ap.add_argument("--allow-unlisted-pins", action="store_true", help="accept toolchain/Mathlib pins absent from versions.json")
    ap.add_argument("--sandbox", choices=["auto", "macos", "bwrap", "none"], default="auto",
                    help="OS sandbox for untrusted Lean processes (auto: sandbox-exec on macOS, bwrap on Linux if installed)")
    ap.add_argument("--timeout", type=float, default=900, help="wall-clock seconds per Lean process (default 900)")
    ap.add_argument("--total-timeout", type=float, default=1500,
                    help="wall-clock seconds for the whole verification (default 1500, below the domain's 1800 s budget)")
    ap.add_argument("--prepare-timeout", type=float, default=3600, help="seconds for toolchain/Mathlib download")
    ap.add_argument("--memory-mb", type=int, default=8192, help="Lean memory limit in MB (lean -M; default 8192)")
    ap.add_argument("--elan-home", type=Path, default=Path(os.environ.get("ELAN_HOME", str(Path.home() / ".elan"))))
    ap.add_argument("--cache-dir", type=Path, default=default_cache_dir(), help="where pinned workspaces live")
    ap.add_argument("--work-dir", type=Path, default=None, help="parent directory for the temporary build directory")
    ap.add_argument("--keep-work-dir", action="store_true", help="do not delete the temporary build directory")
    opts = ap.parse_args(argv)
    if not opts.finding.is_file():
        print(json.dumps({"ok": False, "proved": False, "checks": [
            {"name": "frontmatter", "ok": False, "message": f"file not found: {opts.finding}"}]}))
        return 2
    opts.elan_home = opts.elan_home.expanduser()
    opts.cache_dir = opts.cache_dir.expanduser()
    result = verify(opts.finding, opts)
    if opts.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{result.get('id', opts.finding.stem)}: {'proof checked' if result['proved'] else 'no checked proof'}")
        for c in result["checks"]:
            print(f"  [{'ok' if c['ok'] else 'FAIL'}] {c['name']}: {c['message']}")
        if result.get("statement"):
            print(f"  statement: {result['statement']}")
        print(f"  timings: {result['timings']}")
    if opts.prepare_only:
        return 0 if all(c["ok"] for c in result["checks"] if c["name"] in ("frontmatter", "lean-metadata", "pinned-versions", "workspace")) else 1
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
