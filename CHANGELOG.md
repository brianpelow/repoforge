# Changelog

## 2026-12-30

### Fixed
- **Generated projects failed their own CI.** All four templates now pass a locked install, lint, type check and tests as generated.
- Private repositories were created but the first push was skipped.

### Changed
- Four templates that were listed but never implemented were removed.

### Added
- `python-library` template and `--owner` option.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [Unreleased]

_Last updated: 

## [0.1.0] - 2026-04-12

### Added
- `scaffold new` command with 7 built-in templates
- `templates list` and `templates show` commands
- `audit run` command with 10 regulated-industry checks
- AI-powered README generation via Anthropic API
- Nightly autonomous agent workflow
- Industry context: fintech, manufacturing, regulated
