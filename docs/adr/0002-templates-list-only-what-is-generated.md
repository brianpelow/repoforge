# ADR 0002: Templates list only what is generated

**Status:** Accepted
**Date:** 2026-12-30

## Context

The registry advertised seven templates with Dockerfiles, Next.js apps, DuckDB pipelines and Backstage plugins. The generator ignored the template and wrote the same handful of governance files each time. It wrote no `pyproject.toml`, so the CI workflow it generated failed on the first push. It also wrote a nightly workflow that ran a script that did not exist. The template tests checked that the registry had the right keys, which it did.

This is the failure in ADR 0001 again: a test confirmed that a claim was present, not that it was true.

## Decision

1. Remove the four templates that were never implemented.
2. Generate a real package, test and `pyproject.toml` for the rest, plus a new `python-library` template.
3. Test each template by generating it and running its own lint and test.
4. Create GitHub repositories as private, under an owner the user names.

## Consequences

Fewer templates, all of which work. A new template needs an entry in `TEMPLATES`, a source file in `MAIN`, and a passing generation test.
