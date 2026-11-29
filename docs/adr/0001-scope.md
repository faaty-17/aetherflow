# ADR-001: Scope of v0.1

Status: Accepted
Date: 2026-11-29

## Context

AetherFlow helps AI developers make a Python repository production-ready.
It is a solo project with a zero budget and about 10 hours of work per week.

## Decision

v0.1 is a local-first CLI for Python projects only. It provides:

- `analyze`: static analysis, a versioned JSON project profile and a Markdown report
- `generate`: Dockerfile, .dockerignore and GitHub Actions workflow
- `validate`: static checks of the generated files

Supported project types: serving apps (FastAPI, Flask, Streamlit, Gradio) and
training or script projects with a clear entrypoint.

## Principles

- No code from the analyzed repository is executed or imported.
- No paid API and no mandatory external service.
- File writes show a diff and ask for confirmation. No silent overwrite.
- When uncertain, the report says so instead of guessing.

## Non-goals for v0.1

Web UI, database, backend API, Kubernetes, drift detection, LLMOps, AgentOps,
monitoring, cloud deployment, other languages, build verification,
Docker Compose, MLflow integration.

## Success criteria

- Correct project profile on at least 8 of 10 benchmark repositories
- Docker build succeeds on the first try for at least 70 percent of repositories
  of the two supported types
- Generated workflows pass actionlint
- Benchmark results are published, including failures

## Stop rule

At the end of week 2, if the analyzer and Dockerfile generator do not produce a
successful build on 3 of 5 benchmark repositories, reduce the scope to analyze
and report only. No new features until then.
