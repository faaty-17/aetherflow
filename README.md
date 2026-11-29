# AetherFlow

[![CI](https://github.com/faaty-17/aetherflow/actions/workflows/ci.yml/badge.svg)](https://github.com/faaty-17/aetherflow/actions/workflows/ci.yml)

Analyze a Python AI repository and generate verified DevOps configuration (Dockerfile, CI).

**Status: early development (v0.0.1). Not usable yet.**

## Why

Many developers can build ML and LLM applications, but containerizing them and
setting up CI takes DevOps experience and time. AetherFlow aims to automate this
for Python AI projects, without asking you to change your code.

## Planned for v0.1

- `analyze`: static analysis of a repository, producing a project profile and a report
- `generate`: Dockerfile, .dockerignore and a GitHub Actions workflow
- `validate`: static checks of the generated files

## Principles

- Never executes code from the analyzed repository
- Free and open-source tools only, no paid API
- Shows a preview and asks for confirmation before writing files
- Reports uncertainty instead of guessing

## Not in v0.1

Web UI, database, Kubernetes, drift detection, LLMOps, AgentOps, monitoring,
cloud deployment. See docs/adr/0001-scope.md for the full scope.

## Development

Requires Python 3.11 or newer.

    pip install -e ".[dev]"
    ruff check .
    pytest

## License

MIT
