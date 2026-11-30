# 0001. A plugin that copies the kit into each project

- **Status:** Accepted
- **Date:** 2026-11-30

## Context

Adam wants the setup built for Waymark (agents, commands, hooks, skills, docs and GitHub templates, ponytail, graphify, the self-improving loop) to be reusable in any new Claude Code project, without setting it up by hand. He works mostly in Claude Code on the web.

Facts, from the Claude Code docs (2026-11-30): a plugin can ship agents, commands, skills and hooks, and one repo can be a marketplace holding the plugin. But cloud sessions don't add the marketplaces a repo lists in its settings; a plugin reaches them only if it's enabled on the user's claude.ai account. Files in a repo's `.claude/` always ship with the clone. Plugins have no built-in way to copy files into a project.

## Options

1. **A plugin only.** Agents, commands and skills live in the plugin. Updates are one command. But it isn't there in cloud sessions unless enabled per account, project files (CLAUDE.md, BACKLOG, docs) still need copying, and plugin names are namespaced (`/factory:away`), so every prompt that names a command changes.
2. **A template repo** ("Use this template" on GitHub). Simple, but only for new repos, with no updates and no way to send improvements back.
3. **A plugin that copies a kit into the project**, plus instructions a cloud session can follow without the plugin. The project owns its copy, so it works everywhere; the plugin's skills set it up, update it and harvest improvements back.

## Decision

Option 3. `plugins/factory/kit/` is copied path for path; `scripts/factory.py` fills placeholders and records a checksum per kit-owned file in `.claude/factory.json`, so an update can tell kit changes from project changes. The repo is public (Adam, 2026-11-30), so a cloud session can clone it with no access set up. Graphify is on by default.

## Consequences

- Every project works the same in local and cloud sessions, with nothing installed but the files.
- Projects drift from the kit until updated; `/factory:update` shows the drift and never overwrites project-owned files.
- Improvements flow back only when someone runs `/factory:harvest`; the retro is the natural moment.
- The kit must stay free of any one project's details; `tests/check-kit.sh` checks for Waymark's.
