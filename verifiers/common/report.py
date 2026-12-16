"""Plain-text and Markdown rendering of check results."""

from __future__ import annotations

from .model import Check, Result

LABELS = {"error": "FAIL", "warning": "WARN", "review": "FLAG", "info": "INFO"}
GROUP_TITLES = {"schema": "Schema", "common": "Common checks", "policy": "Policy flags",
                "domain": "Domain verifier", "advisory": "Advisory"}


def label(c: Check) -> str:
    if c.ok:
        return "INFO" if c.severity == "info" else "PASS"
    return LABELS.get(c.severity, "FAIL")


def scope_line(r: Result) -> str:
    """What passing means: CI checks the file, people check the science."""
    if r.kind != "finding" or not r.ok:
        return ""
    if r.proved:
        return "Formal proof: checked by the domain verifier. People still review what the statement means."
    return "These checks cover the file, not the science: the finding starts as 'not reviewed' until someone checks it."


def summary_line(r: Result) -> str:
    bits = [f"{len(r.failures)} hard failure(s)" if r.failures else "no hard failures"]
    if r.warnings:
        bits.append(f"{len(r.warnings)} warning(s)")
    if r.review_flags:
        bits.append(f"{len(r.review_flags)} flag(s) for human review")
    return ("FAILED" if not r.ok else "OK") + ": " + ", ".join(bits)


def to_text(r: Result, verbose: bool = True) -> str:
    head = f"NAME check: {r.path}\n{r.kind}"
    if r.domain:
        head += f" in domain '{r.domain}'"
    lines = [head, ""]
    width = max((len(c.name) for c in r.checks), default=10)
    for group, title in GROUP_TITLES.items():
        items = [c for c in r.checks if c.group == group and (verbose or not c.ok)]
        if not items:
            continue
        lines.append(title)
        for c in items:
            lines.append(f"  {label(c)}  {c.name.ljust(width)}  {c.message}")
        lines.append("")
    lines.append(f"Result: {summary_line(r)}")
    if scope_line(r):
        lines.append(scope_line(r))
    if r.needs_review:
        lines.append("A maintainer must review the flagged content before this entry can be merged.")
    return "\n".join(lines)


def to_markdown(r: Result) -> str:
    """Compact Markdown block used in the pull-request summary comment."""
    status = "Failed" if not r.ok else "Passed"
    out = [f"#### `{r.path}`", "",
           f"**{status}** ({summary_line(r).split(': ', 1)[1]}). {r.kind.capitalize()}. {scope_line(r)}".rstrip()]
    notable = [c for c in r.checks if not c.ok]
    if notable:
        out.append("")
        out.append("| | check | message |")
        out.append("|---|---|---|")
        for c in notable:
            msg = c.message.replace("|", "\\|").replace("\n", " ")
            out.append(f"| {label(c)} | {c.name} | {msg[:900]} |")
    return "\n".join(out)
