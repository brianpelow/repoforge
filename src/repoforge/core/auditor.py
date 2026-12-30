"""Repo auditor -- checks a repo against regulated-industry standards."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TypedDict


class CheckResult(TypedDict):
    """One audit check outcome."""

    name: str
    passed: bool
    detail: str

SECRET_PATTERNS = [
    r"""(?i)(api[_-]?key|secret|password|token)\w*["']?\s*[=:]\s*["'][^"'\s${}]{8,}["']""",
    r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})",
    r"\bsk-[A-Za-z0-9_-]{32,}",
    r"\bAKIA[0-9A-Z]{16}\b",
]


class RepoAuditor:
    """Audits a local repository against engineering standards."""

    def __init__(self, path: Path, industry: str = "fintech") -> None:
        self.path = path.resolve()
        self.industry = industry

    def run(self) -> list[CheckResult]:
        return [
            self._check_file("LICENSE", "LICENSE present"),
            self._check_license_content("LICENSE is a real license"),
            self._check_file("CONTRIBUTING.md", "CONTRIBUTING.md present"),
            self._check_file("CHANGELOG.md", "CHANGELOG.md present"),
            self._check_file("README.md", "README.md present"),
            self._check_ci("CI workflow present"),
            self._check_lockfile("Dependency lock file present"),
            self._check_secrets("No hardcoded secrets detected"),
            self._check_file(".github/CODEOWNERS", "CODEOWNERS defined"),
            self._check_file(".gitignore", ".gitignore present"),
            self._check_file("docs/adr", "ADR directory present"),
        ]

    def _check_file(self, relative: str, name: str) -> CheckResult:
        exists = (self.path / relative).exists()
        return {"name": name, "passed": exists, "detail": "" if exists else f"Missing: {relative}"}

    def _check_license_content(self, name: str) -> CheckResult:
        """A LICENSE file that is not a license text grants nothing.

        Presence is not a grant. A pointer to a URL or a short summary
        leaves recipients without the terms, and automated detection
        reports the project as unlicensed. Apache-2.0 section 4(a)
        requires that recipients receive a copy of the License.
        """
        path = self.path / "LICENSE"
        if not path.exists():
            return {"name": name, "passed": False,
                    "detail": "Missing: LICENSE"}
        text = path.read_text(encoding="utf-8", errors="replace")
        markers = (
            "TERMS AND CONDITIONS FOR USE",
            "Permission is hereby granted, free of charge",
            "Redistribution and use in source and binary forms",
        )
        passed = len(text) >= 1000 and any(m in text for m in markers)
        detail = "" if passed else (
            f"{len(text)} chars, no operative license text "
            "(pointer or summary, not a license)"
        )
        return {"name": name, "passed": passed, "detail": detail}

    def _check_ci(self, name: str) -> CheckResult:
        workflows_path = self.path / ".github" / "workflows"
        workflows = list(workflows_path.glob("*.y*ml")) if workflows_path.exists() else []
        passed = len(workflows) > 0
        detail = f"{len(workflows)} workflow(s)" if passed else "No workflows found"
        return {"name": name, "passed": passed, "detail": detail}

    def _check_lockfile(self, name: str) -> CheckResult:
        candidates = ["uv.lock", "poetry.lock", "package-lock.json", "yarn.lock", "Pipfile.lock"]
        found = next((c for c in candidates if (self.path / c).exists()), None)
        return {"name": name, "passed": found is not None, "detail": found or "No lock file found"}

    def _check_secrets(self, name: str) -> CheckResult:
        violations: list[str] = []
        skip = {".git", ".venv", "node_modules", "__pycache__"}
        for f in sorted(self.path.rglob("*")):
            if skip.intersection(f.relative_to(self.path).parts):
                continue
            scanned = {".py", ".ts", ".js", ".env", ".yml", ".yaml", ".toml"}
            if f.is_file() and (f.name.startswith(".env") or f.suffix in scanned):
                try:
                    text = f.read_text(errors="ignore")
                    for pattern in SECRET_PATTERNS:
                        if re.search(pattern, text):
                            violations.append(f.relative_to(self.path).as_posix())
                            break
                except Exception:
                    pass
        passed = len(violations) == 0
        detail = f"Flagged: {', '.join(violations[:3])}" if violations else "Clean"
        return {"name": name, "passed": passed, "detail": detail}
