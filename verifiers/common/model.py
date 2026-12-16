"""Result types shared by the checker, the domain verifiers and the reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

# Severity only matters when a check did not pass:
#   error   -> hard failure, the entry cannot be merged
#   warning -> advisory, shown to the author and the maintainers
#   review  -> advisory, but a maintainer must look before merging (sensitive content)
#   info    -> neutral information
SEVERITIES = ("error", "warning", "review", "info")


@dataclass
class Check:
    name: str
    ok: bool
    message: str
    severity: str = "error"
    group: str = "common"

    @property
    def is_failure(self) -> bool:
        return not self.ok and self.severity == "error"

    @property
    def is_warning(self) -> bool:
        return not self.ok and self.severity == "warning"

    @property
    def needs_review(self) -> bool:
        return not self.ok and self.severity == "review"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Result:
    path: str
    kind: str  # finding | followup | challenge
    id: str | None = None
    domain: str | None = None
    checks: list[Check] = field(default_factory=list)
    proved: bool = False  # a domain verifier checked a formal proof of the claim (Lean)

    def add(self, name: str, ok: bool, message: str, severity: str = "error", group: str = "common") -> Check:
        check = Check(name, ok, message, severity, group)
        self.checks.append(check)
        return check

    @property
    def ok(self) -> bool:
        return not any(c.is_failure for c in self.checks)

    @property
    def failures(self) -> list[Check]:
        return [c for c in self.checks if c.is_failure]

    @property
    def warnings(self) -> list[Check]:
        return [c for c in self.checks if c.is_warning]

    @property
    def review_flags(self) -> list[Check]:
        return [c for c in self.checks if c.needs_review]

    @property
    def needs_review(self) -> bool:
        return bool(self.review_flags)

    def to_dict(self) -> dict:
        return {
            "path": self.path,
            "kind": self.kind,
            "id": self.id,
            "domain": self.domain,
            "ok": self.ok,
            "proved": self.proved,
            "needs_review": self.needs_review,
            "checks": [c.to_dict() for c in self.checks],
        }
