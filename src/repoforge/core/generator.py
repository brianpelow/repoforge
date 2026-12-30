"""Repository generator. Every scaffold must install, lint and pass its test as written."""

from __future__ import annotations

import subprocess
from datetime import date
from importlib.resources import files

from repoforge.core.config import ScaffoldConfig
from repoforge.core.templates import TEMPLATES

CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1"
SETUP_UV = "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2"

MAIN = {
    "python-service": '''"""HTTP service."""

from fastapi import FastAPI

app = FastAPI(title="{name}")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check."""
    return {{"status": "ok"}}
''',
    "mcp-server": '''"""MCP server."""

from fastmcp import FastMCP

mcp: FastMCP = FastMCP("{name}")


def health() -> dict[str, str]:
    """Report that the server is up."""
    return {{"status": "ok"}}


mcp.tool(health)


def run() -> None:
    """Serve over stdio."""
    mcp.run()
''',
    "cli-tool": '''"""Command-line entry point."""

import typer

app = typer.Typer(name="{name}")


def health() -> dict[str, str]:
    """Return the tool's status."""
    return {{"status": "ok"}}


@app.command()
def status() -> None:
    """Print the tool's status."""
    typer.echo(health()["status"])
''',
    "python-library": '''"""Library entry point."""


def health() -> dict[str, str]:
    """Return the library's status."""
    return {{"status": "ok"}}
''',
}
SCRIPTS = {"mcp-server": "main:run", "cli-tool": "main:app"}


def _apache_license() -> str:
    """Return the canonical Apache-2.0 text, byte-identical to upstream."""
    return (files("repoforge.data") / "apache-2.0.txt").read_text(encoding="utf-8")


class RepoGenerator:
    """Generates a repository from a template."""

    def __init__(self, config: ScaffoldConfig) -> None:
        if config.template not in TEMPLATES:
            raise ValueError(f"Unknown template: {config.template}. Use: {', '.join(TEMPLATES)}")
        if config.repo_path.exists() and any(config.repo_path.iterdir()):
            raise ValueError(f"{config.repo_path} already exists and is not empty")
        self.config = config
        self.path = config.repo_path
        self.template = TEMPLATES[config.template]

    def _write(self, relative: str, text: str) -> None:
        target = self.path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")

    def create_structure(self) -> None:
        """Create the folder, the git repository, the package and its test."""
        c = self.config
        self.path.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.path, check=True)
        self._write(f"src/{c.package}/__init__.py", f'"""{c.name}."""\n')
        self._write(f"src/{c.package}/py.typed", "")
        self._write(f"src/{c.package}/main.py", MAIN[c.template].format(name=c.name))
        self._write(
            "tests/test_main.py",
            f'"""Smoke test."""\n\nfrom {c.package}.main import health\n\n\n'
            'def test_health() -> None:\n    assert health() == {"status": "ok"}\n',
        )

    def write_configs(self) -> None:
        """Write project metadata and governance files."""
        c, today = self.config, date.today().isoformat()
        self._write("pyproject.toml", self._pyproject())
        self._write(
            ".gitignore",
            "__pycache__/\n*.pyc\n.venv/\n.env\n.env.*\n!.env.example\n*.egg-info/\ndist/\n"
            ".pytest_cache/\n.ruff_cache/\n.mypy_cache/\n.coverage\n",
        )
        self._write("LICENSE", _apache_license())
        self._write("NOTICE", self._notice())
        self._write(
            "CONTRIBUTING.md",
            "# Contributing\n\n```bash\nuv sync --all-extras\nuv run ruff check .\n"
            "uv run pytest\n```\n\nOpen a pull request against `main`. CI must pass.\n",
        )
        self._write(
            "SECURITY.md",
            "# Security Policy\n\nReport vulnerabilities through a [private advisory]"
            f"(https://github.com/{c.owner}/{c.name}/security/advisories/new), "
            "not a public issue.\n",
        )
        self._write(
            "CHANGELOG.md",
            f"# Changelog\n\n## [Unreleased]\n\n## [0.1.0] - {today}\n\n### Added\n\n"
            "- Initial scaffold\n",
        )
        self._write(".github/CODEOWNERS", f"* @{c.owner}\n")
        self._write(
            ".github/pull_request_template.md",
            "## Summary\n\n## Checklist\n\n- [ ] Tests added\n- [ ] CHANGELOG updated\n",
        )
        self._write(
            "docs/adr/0001-record-architecture-decisions.md",
            f"# ADR 0001: Record architecture decisions\n\n**Status:** Accepted\n**Date:** {today}"
            "\n\n## Decision\n\nRecord significant decisions in this folder.\n",
        )

    def write_workflows(self) -> None:
        """Write CI and Dependabot settings."""
        self._write(".github/workflows/ci.yml", self._python_ci())
        self._write(
            ".github/dependabot.yml",
            "version: 2\nupdates:\n"
            + "".join(
                f"  - package-ecosystem: {eco}\n    directory: /\n    schedule:\n"
                "      interval: monthly\n"
                for eco in ("github-actions", "uv")
            )
            # The build backend has a minimum version, not a pin.
            + "    ignore:\n      - dependency-name: hatchling\n",
        )

    def write_readme(self, content: str | None = None) -> None:
        """Write the README, from the given text or a minimal template."""
        c = self.config
        self._write(
            "README.md",
            content
            or f"# {c.name}\n\n{c.description}\n\n## Quick start\n\n```bash\nuv sync --all-extras"
            "\nuv run pytest\n```\n",
        )

    def lock(self) -> bool:
        """Create uv.lock so CI can install with --locked. False if uv is unavailable."""
        try:
            done = subprocess.run(["uv", "lock", "-q"], cwd=self.path, check=False)
        except FileNotFoundError:
            return False
        return done.returncode == 0

    def push_to_github(self) -> None:
        """Commit everything and create a private GitHub repository."""
        c = self.config
        subprocess.run(["git", "add", "-A"], cwd=self.path, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "chore: scaffold"], cwd=self.path, check=True)
        subprocess.run(
            ["gh", "repo", "create", f"{c.owner}/{c.name}", "--private"]
            + ["--description", c.description, "--source", str(self.path), "--push"],
            check=True,
        )

    def _pyproject(self) -> str:
        c = self.config
        deps = "".join(f'    "{d}",\n' for d in self.template["dependencies"])
        script = SCRIPTS.get(c.template)
        scripts = f'[project.scripts]\n{c.name} = "{c.package}.{script}"\n\n' if script else ""
        description = c.description.replace("\\", "\\\\").replace('"', '\\"')
        return f"""[build-system]
requires = ["hatchling>=1.27"]
build-backend = "hatchling.build"

[project]
name = "{c.name}"
version = "0.1.0"
description = "{description}"
readme = "README.md"
license = "Apache-2.0"
license-files = ["LICENSE", "NOTICE"]
requires-python = ">=3.12"
dependencies = [
{deps}]

{scripts}[project.optional-dependencies]
dev = ["pytest>=8.3", "ruff>=0.9", "mypy>=1.14"]

[tool.hatch.build.targets.wheel]
packages = ["src/{c.package}"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]

[tool.mypy]
strict = true
packages = ["{c.package}"]

[tool.pytest.ini_options]
testpaths = ["tests"]
"""

    def _notice(self) -> str:
        c = self.config
        return (
            f"{c.name}\nCopyright {date.today().year} {c.owner}\n\n"
            "Licensed under the Apache License, Version 2.0 (see LICENSE).\n"
        )

    def _python_ci(self) -> str:
        return f"""name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: {CHECKOUT}
      - uses: {SETUP_UV}
        with:
          python-version: "3.12"
      - run: uv sync --locked --all-extras
      - run: uv run ruff check .
      - run: uv run mypy
      - run: uv run pytest
"""
