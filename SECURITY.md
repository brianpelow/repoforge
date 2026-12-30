# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/repoforge/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

Writes a new repository to disk and, when asked, creates it on GitHub through your own `gh` login. It never reads or stores that credential. `OPENROUTER_API_KEY` is optional. When it is set, prompt text built from the inputs is sent to OpenRouter, a third party.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
