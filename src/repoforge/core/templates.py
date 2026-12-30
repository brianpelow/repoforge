"""Template registry. `includes` lists files the generator really writes."""

from __future__ import annotations

from typing import TypedDict


class Template(TypedDict):
    """Metadata for a scaffold template."""

    language: str
    description: str
    industries: list[str]
    dependencies: list[str]
    includes: list[str]


COMMON = [
    "pyproject.toml with ruff, mypy and pytest settings",
    "Package under src/ and a passing test",
    "CI workflow: read-only token, actions pinned to commits",
    "Dependabot for actions and Python packages",
    "LICENSE (full Apache-2.0 text), NOTICE, SECURITY, CONTRIBUTING, CHANGELOG, CODEOWNERS",
    "docs/adr with a first record",
]

TEMPLATES: dict[str, Template] = {
    "python-service": {
        "language": "Python",
        "description": "FastAPI service with a health endpoint",
        "industries": ["fintech", "manufacturing", "regulated"],
        "dependencies": ["fastapi>=0.115", "uvicorn>=0.34"],
        "includes": ["FastAPI app with /health", *COMMON],
    },
    "mcp-server": {
        "language": "Python",
        "description": "Model Context Protocol server built on FastMCP",
        "industries": ["fintech", "manufacturing", "regulated", "platform"],
        "dependencies": ["fastmcp>=4.0,<5"],
        "includes": ["FastMCP server with one typed tool", *COMMON],
    },
    "cli-tool": {
        "language": "Python",
        "description": "Typer command-line tool",
        "industries": ["fintech", "manufacturing", "platform", "devtools"],
        "dependencies": ["typer>=0.15", "rich>=13.9"],
        "includes": ["Typer app and console script", *COMMON],
    },
    "python-library": {
        "language": "Python",
        "description": "Typed library with no runtime dependencies",
        "industries": ["fintech", "manufacturing", "data", "platform"],
        "dependencies": [],
        "includes": ["Typed package (py.typed)", *COMMON],
    },
}
