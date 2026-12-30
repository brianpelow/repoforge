# repoforge

> AI-assisted repo scaffolding CLI for regulated industries engineering teams.

![CI](https://github.com/brianpelow/repoforge/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)

## Overview

`repoforge` is a command-line tool that scaffolds Python repositories with the
governance files and CI already in place. Purpose-built for engineering teams in regulated financial services,
fintech, and manufacturing where every new service needs consistent CI/CD,
compliance artifacts, security hygiene, and documentation from day one.

Every scaffold installs, lints and passes its test as generated. The test suite
proves that for each template.

## Quick start

```bash
pip install git+https://github.com/brianpelow/repoforge

repoforge scaffold new payments-gateway --template python-service --owner your-org
repoforge audit run ./my-service --industry fintech
repoforge templates list
```

## Commands

| Command | Description |
|---------|-------------|
| `repoforge scaffold new` | Create a new repo from a template |
| `repoforge templates list` | Show all templates |
| `repoforge templates show <name>` | Inspect a template |
| `repoforge audit run` | Audit a repo against regulated-industry standards |

## Templates

| Template | Language | Description |
|----------|----------|-------------|
| `python-service` | Python | FastAPI service with a health endpoint |
| `mcp-server` | Python | Model Context Protocol server built on FastMCP |
| `cli-tool` | Python | Typer command-line tool |
| `python-library` | Python | Typed library with no runtime dependencies |

Earlier versions also listed `typescript-app`, `data-pipeline`, `backstage-plugin` and `github-action`. They were removed because the generator never wrote those files; see [ADR 0002](docs/adr/0002-templates-list-only-what-is-generated.md).

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENROUTER_API_KEY` | Lets a model write the README. Without it you get a template | No |

## Industry context

Designed for teams under regulatory frameworks including PCI-DSS, SOX, FFIEC,
IEC 62443, SOC 2, and ISO 27001.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache 2.0 — see [LICENSE](LICENSE).