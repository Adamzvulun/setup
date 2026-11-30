# 0001 — Docs in git, work tracked in GitHub

- **Status:** Accepted
- **Date:** {{DATE}}

## Context
{{PROJECT_NAME}} is built like a real team's project: product, software, documentation and work management. It starts from the factory kit, which adopts one way of working.

## Options considered
1. A separate tracker and wiki (Jira and Confluence, Notion). Heavier, and the docs would live away from the code history.
2. **Markdown in the repo + GitHub Issues, labels and PRs.** Docs are versioned alongside the code, and Claude can read and update all of it.

## Decision
Option 2, adopted from the kit. The process is described in `docs/process/WORKFLOW.md`.

## Consequences
- Everything is reviewable in PRs.
- We need discipline to keep docs current. The Definition of Done includes "docs updated".
