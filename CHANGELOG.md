# Changelog

The plugin's version is in `plugins/factory/.claude-plugin/plugin.json` ([semantic versioning](https://semver.org/)): bump it with every change to the kit or the skills.

## 0.2.0 (2026-11-30)

- Existing projects: setup surveys the project and shows a plan first; `--map OLD=NEW` keeps a kit folder where the project already has one; the live and work branches are settings (`LIVE_BRANCH`, `WORK_BRANCH`); the backlog and status start from the project's open work.

## 0.1.0 (2026-11-30)

- First version, taken from the Waymark project's setup: 10 agents, 11 commands (with the new `/brainstorm`), hooks, 21 vendored skills and 5 optional stack skills, docs and GitHub templates.
- `/factory:setup`, `/factory:update` and `/factory:harvest`, with `scripts/factory.py` doing the copying and the change tracking.
