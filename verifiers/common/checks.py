"""Common checks run on every entry. Each check appends human-readable results to a Result.

Hard failures (severity "error") block a merge. Everything else is advisory.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

from .domain_blocks import with_domain_blocks
from .load import FrontmatterError, entry_files, ids_on_ref, load_schema, read_entry
from .model import Result

MAX_ASSET_BYTES = 1_000_000
MAX_IMAGE_BYTES = 300_000
MAX_TOTAL_BYTES = 5_000_000
IMAGE_SUFFIXES = {".webp", ".png", ".jpg", ".jpeg"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,79}$")


@dataclass
class Entry:
    path: Path
    kind: str
    meta: dict
    body: str
    body_line: int
    text: str
    root: Path
    domains: dict
    base_ref: str | None = None
    is_new: bool = False
    texts: dict[str, str] = field(default_factory=dict)  # display path -> text, for hygiene scans

    @property
    def asset_dir(self) -> Path:
        return self.path.with_suffix("")

    @property
    def display(self) -> str:
        try:
            return self.path.relative_to(self.root).as_posix()
        except ValueError:
            return self.path.as_posix()

    @property
    def domain(self) -> dict | None:
        slug = self.meta.get("domain")
        return self.domains.get(slug) if isinstance(slug, str) else None


# --------------------------------------------------------------------------- schema

def _json_path(parts) -> str:
    out = ""
    for p in parts:
        out += f"[{p}]" if isinstance(p, int) else (f".{p}" if out else str(p))
    return out


def _describe(err) -> str:
    where = _json_path(err.absolute_path)
    value = err.instance
    v = err.validator
    desc = err.schema.get("description") if isinstance(err.schema, dict) else None
    if v == "required":
        name = re.match(r"'(.+)' is a required property", err.message)
        field_name = name.group(1) if name else err.message
        full = f"{where}.{field_name}" if where else field_name
        return f"missing required field '{full}'"
    if v == "additionalProperties":
        extra = re.findall(r"'([^']+)'", err.message.split("(")[-1])
        names = ", ".join(f"'{e}'" for e in extra) or err.message
        return f"{where or 'frontmatter'}: unknown field {names}; check the spelling against the template"
    if v == "enum":
        allowed = ", ".join(str(x) for x in err.validator_value)
        return f"{where}: {value!r} is not allowed; use one of: {allowed}"
    if v == "type":
        return f"{where or 'frontmatter'}: must be of type {err.validator_value}, got {type(value).__name__}"
    if v == "minLength":
        return f"{where}: too short ({len(value)} characters, minimum {err.validator_value})"
    if v == "maxLength":
        return f"{where}: too long ({len(value)} characters, maximum {err.validator_value})"
    if v == "minItems":
        return f"{where}: needs at least {err.validator_value} item(s)"
    if v == "maxItems":
        return f"{where}: at most {err.validator_value} item(s) allowed"
    if v == "uniqueItems":
        return f"{where}: contains duplicate items"
    if v == "format":
        hint = " (use YYYY-MM-DD)" if err.validator_value == "date" else ""
        return f"{where}: {value!r} is not a valid {err.validator_value}{hint}"
    if v == "pattern":
        hint = f" {desc}" if desc else f" (expected pattern {err.validator_value})"
        return f"{where}: {value!r} has the wrong format.{hint}"
    if v == "const" and desc:
        return f"{where}: {desc}"
    if v in ("anyOf", "oneOf") and desc:
        return f"{where or 'frontmatter'}: {desc}"
    return f"{where or 'frontmatter'}: {err.message}"


def finding_schema(domains: dict) -> dict:
    """The finding schema with one optional block per domain in domains/ (same as the published file once synced)."""
    return with_domain_blocks(load_schema("finding"), domains)


def check_schema(e: Entry, r: Result) -> bool:
    schema = finding_schema(e.domains) if e.kind == "finding" else load_schema(e.kind)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(e.meta), key=lambda x: [str(p) for p in x.absolute_path])
    if not errors:
        r.add("schema", True, f"Frontmatter matches schema/{e.kind}.schema.json.", group="schema")
        return True
    messages = []
    for err in errors:
        msg = _describe(err)
        if msg not in messages:
            messages.append(msg)
    for msg in messages:
        r.add("schema", False, msg, group="schema")
    return False


# --------------------------------------------------------------------------- identity and references

def check_domain(e: Entry, r: Result) -> None:
    slug = e.meta.get("domain")
    if e.kind == "followup" or slug is None:
        return
    if slug not in e.domains:
        known = ", ".join(sorted(e.domains))
        r.add("domain", False, f"Unknown domain '{slug}'. Known domains (from domains/*.yml): {known}.")
        return
    r.add("domain", True, f"Domain '{slug}' ({e.domains[slug].get('name', slug)}).")


def check_location(e: Entry, r: Result) -> None:
    """File name equals the id; the folder equals the domain (or the parent for follow-ups)."""
    stem, folder = e.path.stem, e.path.parent.name
    inside_registry = e.path.parent.parent.name in ("findings", "followups", "challenges")
    if e.kind == "followup":
        parent = e.meta.get("parent")
        ok = True
        if not SLUG_RE.match(stem):
            ok = False
            r.add("file-name", False, f"File name '{stem}.md': use 3 to 80 lowercase letters, digits and hyphens.")
        if inside_registry and parent and folder != parent:
            ok = False
            r.add("file-name", False, f"Follow-up is in followups/{folder}/ but parent is '{parent}'; move it to followups/{parent}/.")
        if ok:
            r.add("file-name", True, "File name and folder are correct.")
        return
    entry_id = e.meta.get("id")
    if entry_id is not None and stem != entry_id:
        r.add("file-name", False, f"File name '{stem}.md' must equal the id: rename it to '{entry_id}.md'.")
        return
    domain = e.meta.get("domain")
    top = "findings" if e.kind == "finding" else "challenges"
    if inside_registry and domain and folder != domain:
        r.add("file-name", False, f"The file is in {top}/{folder}/ but its domain is '{domain}'; move it to {top}/{domain}/.")
        return
    r.add("file-name", True, "File name equals the id.")


def check_unique(e: Entry, r: Result) -> None:
    if e.kind == "followup":
        return
    entry_id = e.meta.get("id") or e.path.stem
    others = [p for p in entry_files(e.root, e.kind) if p.stem == entry_id and p.resolve() != e.path.resolve()]
    if others:
        where = ", ".join(p.relative_to(e.root).as_posix() for p in others)
        r.add("unique-id", False, f"The id '{entry_id}' is already used by {where}. Choose another id.")
    else:
        r.add("unique-id", True, f"The id '{entry_id}' is unique.")


def check_references(e: Entry, r: Result) -> None:
    finding_ids = {p.stem for p in entry_files(e.root, "finding")}
    if e.kind == "finding":
        sup = e.meta.get("supersedes")
        if sup:
            if sup == e.meta.get("id"):
                r.add("supersedes", False, "A finding cannot supersede itself.")
            elif sup not in finding_ids:
                r.add("supersedes", False, f"supersedes: no finding with id '{sup}' exists.")
            else:
                r.add("supersedes", True, f"Supersedes '{sup}'.")
        challenge = e.meta.get("challenge")
        if challenge:
            challenge_ids = {p.stem for p in entry_files(e.root, "challenge")}
            if challenge in challenge_ids:
                r.add("challenge", True, f"Answers challenge '{challenge}'.")
            else:
                r.add("challenge", False, f"challenge: no challenge with id '{challenge}' exists in challenges/.")
    if e.kind == "followup":
        parent = e.meta.get("parent")
        if not parent:
            return
        if e.base_ref:
            on_ref = ids_on_ref(e.root, e.base_ref)
            if on_ref is None:
                r.add("parent", False, f"Could not list findings on {e.base_ref}; checked the working tree instead.", "warning")
            elif parent in on_ref:
                r.add("parent", True, f"Parent finding '{parent}' exists on {e.base_ref}.")
                return
            else:
                r.add("parent", False, f"Parent finding '{parent}' does not exist on {e.base_ref}. Follow-ups can only point to merged findings.")
                return
        if parent in finding_ids:
            r.add("parent", True, f"Parent finding '{parent}' exists.")
        else:
            r.add("parent", False, f"Parent finding '{parent}' does not exist in findings/.")


def check_status(e: Entry, r: Result) -> None:
    if e.kind == "finding" and e.is_new and e.meta.get("status") not in (None, "candidate"):
        r.add("status", False, f"New findings must have status: candidate (got '{e.meta.get('status')}'). "
                               "Maintainers change the status after follow-ups.")


def check_dates(e: Entry, r: Result) -> None:
    # One day of tolerance so that authors ahead of UTC are not rejected.
    latest = dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=1)
    fields = {"finding": ["discovered_at", "prior_art.checked_at"], "followup": ["date"], "challenge": []}[e.kind]
    bad = False
    for name in fields:
        value = e.meta
        for part in name.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if not isinstance(value, str):
            continue
        try:
            day = dt.date.fromisoformat(value)
        except ValueError:
            continue  # reported by the schema
        if day > latest:
            bad = True
            r.add("dates", False, f"{name} is {value}, which is in the future.")
        elif day.year < 1900:
            bad = True
            r.add("dates", False, f"{name} is {value}; check the year.")
    if fields and not bad:
        r.add("dates", True, "Dates are valid and not in the future.")


# --------------------------------------------------------------------------- assets

def _declared_paths(e: Entry) -> list[tuple[str, str]]:
    out = []
    for i, img in enumerate(e.meta.get("images") or []):
        if isinstance(img, dict) and isinstance(img.get("path"), str):
            out.append((f"images[{i}].path", img["path"]))
    rep = e.meta.get("reproduce")
    if isinstance(rep, dict):
        for i, p in enumerate(rep.get("files") or []):
            if isinstance(p, str):
                out.append((f"reproduce.files[{i}]", p))
    math = e.meta.get("mathematics")
    if isinstance(math, dict) and isinstance(math.get("lean"), dict):
        for i, p in enumerate(math["lean"].get("files") or []):
            if isinstance(p, str):
                out.append((f"mathematics.lean.files[{i}]", p))
    return out


_MAGIC = {
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
}


def _image_format_ok(path: Path) -> bool:
    head = path.read_bytes()[:16]
    if path.suffix.lower() == ".webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    return any(head.startswith(m) for m in _MAGIC.get(path.suffix.lower(), []))


def check_assets(e: Entry, r: Result) -> None:
    folder = e.asset_dir
    rel_folder = f"{e.display[:-3]}/"
    problems = 0
    for label, rel in _declared_paths(e):
        if rel.startswith(e.path.stem + "/"):
            problems += 1
            r.add("assets", False, f"{label}: '{rel}' must be relative to {rel_folder}; write '{rel[len(e.path.stem) + 1:]}'.")
            continue
        target = (folder / rel).resolve()
        if folder.resolve() not in target.parents:
            problems += 1
            r.add("assets", False, f"{label}: '{rel}' points outside {rel_folder}.")
        elif not target.is_file():
            problems += 1
            r.add("assets", False, f"{label}: '{rel}' not found; expected the file at {rel_folder}{rel}.")

    total = e.path.stat().st_size
    files = sorted(p for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else []
    for p in files:
        rel = p.relative_to(folder).as_posix()
        size = p.stat().st_size
        total += size
        is_image_dir = rel.startswith("images/")
        if is_image_dir and p.suffix.lower() not in IMAGE_SUFFIXES:
            problems += 1
            r.add("image-formats", False, f"{rel_folder}{rel}: images must be .webp, .png or .jpg.")
        elif p.suffix.lower() in IMAGE_SUFFIXES and not _image_format_ok(p):
            problems += 1
            r.add("image-formats", False, f"{rel_folder}{rel}: the file content is not a real {p.suffix.lower()[1:]} image.")
        if p.suffix.lower() in IMAGE_SUFFIXES and size > MAX_IMAGE_BYTES:
            problems += 1
            r.add("sizes", False, f"{rel_folder}{rel} is {size / 1000:.0f} kB; images must be at most 300 kB (try WebP).")
        elif size > MAX_ASSET_BYTES:
            problems += 1
            r.add("sizes", False, f"{rel_folder}{rel} is {size / 1e6:.2f} MB; each file must be at most 1 MB. "
                                  "Put large data in an external archive (Zenodo, Hugging Face) and link it in data.")
    if total > MAX_TOTAL_BYTES:
        problems += 1
        r.add("sizes", False, f"The entry and its assets total {total / 1e6:.2f} MB; the limit is 5 MB.")
    if not problems:
        msg = f"{len(files)} asset file(s), {total / 1000:.0f} kB in total, within limits." if files else "No asset files; size within limits."
        r.add("assets", True, msg)


# --------------------------------------------------------------------------- text hygiene

SECRET_PATTERNS = [
    ("a GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    ("an Anthropic API key", r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    ("an OpenAI-style API key", r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}"),
    ("an AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("a Google API key", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("a Hugging Face token", r"\bhf_[A-Za-z0-9]{30,}"),
    ("a Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("a Stripe live key", r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}"),
    ("a private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("a JSON Web Token", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("a credential", r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|password|passwd)\b[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-/+=.]{16,}"),
]
SECRET_RES = [(label, re.compile(rx)) for label, rx in SECRET_PATTERNS]

LOCAL_PATH_RE = re.compile(
    r"(?:^|(?<=[\s\"'`(\[<=,;:]))(?:/Users/|/home/)[^\s\"'`)\]>]*"
    r"|file:///\S*"
    r"|(?<![A-Za-z0-9])[A-Za-z]:(?:\\|/Users/)[^\s\"'`)\]>]*",
    re.M,
)
EMAIL_RE = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")

BINARY_SUFFIXES = IMAGE_SUFFIXES | {".gif", ".pdf", ".zip", ".gz", ".bz2", ".xz", ".tar", ".parquet", ".fits",
                                   ".fit", ".npy", ".npz", ".h5", ".hdf5", ".pkl", ".pt", ".bin", ".olean"}


def _texts(e: Entry) -> dict[str, str]:
    """The entry file plus every text file in its asset folder."""
    if e.texts:
        return e.texts
    texts = {e.display: e.text}
    if e.asset_dir.is_dir():
        for p in sorted(e.asset_dir.rglob("*")):
            if not p.is_file() or p.suffix.lower() in BINARY_SUFFIXES or p.stat().st_size > MAX_ASSET_BYTES:
                continue
            raw = p.read_bytes()
            if b"\x00" in raw[:8192]:
                continue
            try:
                texts[p.relative_to(e.root).as_posix() if e.root in p.parents else p.name] = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
    e.texts = texts
    return texts


def _line(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _redact(s: str) -> str:
    return s[:6] + "..." if len(s) > 8 else "..."


def check_hygiene(e: Entry, r: Result) -> None:
    secrets, paths, emails = [], [], []
    allowed_emails = set()
    for a in e.meta.get("authors") or []:
        if isinstance(a, dict) and str(a.get("url", "")).startswith("mailto:"):
            allowed_emails.add(a["url"][len("mailto:"):].split("?")[0].lower())
    for name, text in _texts(e).items():
        for label, rx in SECRET_RES:
            for m in rx.finditer(text):
                secrets.append(f"{name}:{_line(text, m.start())}: looks like {label} ({_redact(m.group(0))})")
        for m in LOCAL_PATH_RE.finditer(text):
            paths.append(f"{name}:{_line(text, m.start())}: '{m.group(0)[:60]}'")
        for m in EMAIL_RE.finditer(text):
            addr = m.group(0)
            if addr.lower() in allowed_emails or addr.lower().startswith("git@"):
                continue
            emails.append(f"{name}:{_line(text, m.start())}: '{addr}'")
    if secrets:
        r.add("secrets", False, "Possible secret found. Remove it and revoke the credential, even after deleting it: "
                                + "; ".join(secrets[:5]))
    else:
        r.add("secrets", True, "No tokens or keys found.")
    if paths:
        r.add("local-paths", False, "Local absolute paths reveal your machine layout and do not work for others; "
                                    "use paths relative to the asset folder: " + "; ".join(paths[:5]))
    else:
        r.add("local-paths", True, "No local absolute paths.")
    if emails:
        r.add("emails", False, "E-mail addresses are not published. Remove them, or put your own as "
                               "authors[].url: mailto:... if you really want it shown: " + "; ".join(emails[:5]))
    else:
        r.add("emails", True, "No e-mail addresses outside authors[].url.")


MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def _url_ok(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and "." in parsed.netloc and " " not in url


def check_links(e: Entry, r: Result) -> None:
    bad = []
    for m in MD_LINK_RE.finditer(e.body):
        target = m.group(1)
        line = e.body_line + _line(e.body, m.start()) - 1
        if target.startswith("#") or target.startswith("mailto:"):
            continue
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            if not _url_ok(target):
                bad.append(f"line {line}: '{target}' is not a well-formed http(s) link")
            continue
        rel = target.split("#")[0].split("?")[0]
        if not rel:
            continue
        resolved = (e.path.parent / rel).resolve()
        if e.root.resolve() not in resolved.parents or not resolved.exists():
            bad.append(f"line {line}: relative link '{target}' does not point to a file in the repository")
    if bad:
        r.add("links", False, "; ".join(bad[:8]))
    else:
        r.add("links", True, "Links are well-formed.")


def check_body(e: Entry, r: Result) -> None:
    words = len(e.body.split())
    if e.kind == "finding" and words < 60:
        r.add("write-up", False, f"The Markdown body has {words} words. Add a short write-up: method, result, "
                                 "how you tried to refute it, limitations.", "warning")
    elif e.kind == "challenge" and words < 120:
        r.add("prompt", False, f"The challenge prompt has {words} words; it must be a complete, ready-to-paste prompt.")
    if e.kind == "challenge":
        body = e.body.lower()
        missing = []
        if "submit.txt" not in body:
            missing.append("the submission step (follow /submit.txt)")
        if "challenge:" not in body:
            missing.append(f"'challenge: {e.meta.get('id', '<id>')}' in the finding")
        if "prior" not in body and "literature" not in body:
            missing.append("a mandatory prior-art and literature search")
        if "candidate" not in body:
            missing.append("the honesty rule (call the result a candidate)")
        if missing:
            r.add("prompt-completeness", False, "The prompt does not mention: " + "; ".join(missing) + ".", "warning")
        else:
            r.add("prompt-completeness", True, "The prompt covers submission, prior art and honesty rules.")


def check_methods(e: Entry, r: Result) -> None:
    """Advisory: every technique should be named and credited (SPEC "Methods and credit")."""
    if e.kind not in ("finding", "followup"):
        return
    methods = e.meta.get("methods")
    if not methods:
        if e.kind == "finding":
            r.add("methods", False, "No methods listed. Name every technique the agents used (for example Box Least "
                                    "Squares, shift-and-stack, a specific model) and cite its original authors in "
                                    "methods[].reference, or set agent_built: true.", "warning")
        return
    if not isinstance(methods, list):
        return
    items = [m for m in methods if isinstance(m, dict)]
    uncredited = [str(m.get("name")) for m in items if not m.get("reference")
                  and m.get("agent_built") is not True and m.get("maturity") != "agent-built"]
    no_maturity = [str(m.get("name")) for m in items if not m.get("maturity")]
    if uncredited:
        r.add("methods", False, "No reference for: " + ", ".join(uncredited[:8]) + ". Cite the original publication "
                                "(DOI, arXiv id or URL), or set agent_built: true if the agent devised it. "
                                "Leave it out only if you cannot find a real reference; never invent one.", "warning")
    if no_maturity:
        r.add("methods-maturity", False, "No maturity for: " + ", ".join(no_maturity[:8]) + ". Set maturity to "
                                         "established, published-untested or agent-built.", "warning")
    if not uncredited and not no_maturity:
        r.add("methods", True, f"{len(items)} method(s), each credited and with a maturity.")


def same_person(a: dict, b: dict) -> bool:
    """Same GitHub account, same ORCID iD or same name (the site applies the same rule)."""
    def key(p: dict, k: str) -> str:
        return " ".join(str(p.get(k) or "").casefold().split())
    return any(key(a, k) and key(a, k) == key(b, k) for k in ("github", "orcid", "name"))


def check_reviewer(e: Entry, r: Result) -> None:
    """Follow-ups by the finding's own authors are welcome but must say so: they never count as a review."""
    if e.kind != "followup":
        return
    if e.meta.get("kind") == "review" and len(e.body.split()) < 30:
        r.add("write-up", False, "A review says what was checked, how, and what was not. Add a short write-up.", "warning")
    parent = next((p for p in entry_files(e.root, "finding") if p.stem == e.meta.get("parent")), None)
    if parent is None:
        return  # reported by check_references
    try:
        parent_meta, _, _ = read_entry(parent)
    except (OSError, UnicodeDecodeError, FrontmatterError):
        return
    mine = [a for a in e.meta.get("authors") or [] if isinstance(a, dict)]
    theirs = [a for a in parent_meta.get("authors") or [] if isinstance(a, dict)]
    own = any(same_person(a, b) for a in mine for b in theirs)
    declared = e.meta.get("relationship")
    if own and declared != "author":
        r.add("relationship", False, "An author of this follow-up is also an author of the finding: set relationship: "
                                     "author. It is published, but does not count as an independent check.")
    elif declared == "author":
        r.add("relationship", True, "Follow-up by the finding's own authors: published, not counted as an independent "
                                    "check.", "info")
    elif declared:
        r.add("relationship", True, f"Relationship to the finding's authors: {declared}.")


BOUNTY_CONDITION = ("Paid only after independent confirmation of the result (a confirmation or replication "
                    "by someone other than the submitter, accepted by the maintainers), never for a submission.")


def check_bounty(e: Entry, r: Result) -> None:
    """Bounties on challenges are paid only after independent confirmation (docs/BOUNTIES.md)."""
    bounty = e.meta.get("bounty")
    if e.kind != "challenge" or not isinstance(bounty, dict):
        return
    condition = str(bounty.get("condition", ""))
    if re.search(r"independent\w*", condition, re.I) and re.search(r"confirm\w*", condition, re.I):
        r.add("bounty", True, f"Bounty by {bounty.get('sponsor')}, paid only after independent confirmation.")
    else:
        r.add("bounty", False, "bounty.condition must say that it is paid only after independent confirmation of the "
                               f"result. Default wording: \"{BOUNTY_CONDITION}\"")
    expires = bounty.get("expires")
    if isinstance(expires, str):
        try:
            if dt.date.fromisoformat(expires) < dt.datetime.now(dt.timezone.utc).date():
                r.add("bounty-expiry", False, f"The bounty expired on {expires}; remove it or close the challenge.", "warning")
        except ValueError:
            pass


# --------------------------------------------------------------------------- sensitive content

def check_review_flags(e: Entry, r: Result, domain: dict | None) -> None:
    """Advisory keyword flags from domains/<slug>.yml. Never a hard failure; always a human decision."""
    if not domain:
        return
    flags = domain.get("review_flags") or []
    if not flags:
        return
    hits = 0
    for flag in flags:
        found = []
        for term in flag.get("terms", []):
            m = re.search(term, e.text, re.I)
            if m:
                found.append(f"'{m.group(0)}' (line {_line(e.text, m.start())})")
        if found:
            hits += 1
            r.add(f"policy-{flag['id']}", False, f"{flag['message'].strip()} Matched: {', '.join(found[:5])}.",
                  "review", group="policy")
    if not hits:
        r.add("policy-keywords", True, f"No terms from the {domain.get('name', domain.get('slug'))} policy flags.", group="policy")
