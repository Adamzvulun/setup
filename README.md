# setup

A Claude Code project setup you can drop into any project, so you don't build it again by hand:

- **An agent team** (scout, builder, tester, reviewer, architect, researcher, scribe, retro, cleanup, agent-architect) run by Claude as orchestrator, with a review gate nothing skips.
- **Work management on GitHub and in Markdown:** discovery docs, ADRs, epics and issues, a backlog, STATUS and HANDOFF for the next session, retros.
- **Workflows:** `/task`, `/plan`, `/brainstorm` (options before building), `/review`, `/status`, `/away` (work the backlog alone, within hard limits), `/common-ground`, `/cleanup`.
- **A self-improving loop:** every task is logged; `/retro` proposes changes; `/improve` applies them under the owner's control; `/scoreboard` shows whether they helped.
- **Ponytail** (the smallest complete change) and **graphify** (a code graph rebuilt each session).

It comes from the Waymark project, where it was built and used; see [`docs/SPEC.md`](docs/SPEC.md) for what's in the kit and how it's kept general.

## Set up a project

**In Claude Code on your computer** (once per machine):

```
/plugin marketplace add Adamzvulun/setup
/plugin install factory@adamzvulun
```

Then, in the project: `/factory:setup`.

**In Claude Code on the web** (no plugins there): tell Claude

> Set this project up from Adamzvulun/setup.

Claude clones this repo and follows [`SETUP.md`](SETUP.md). The result is the same: the kit is copied into the project, so it works in every session, local or cloud, with nothing else installed.

Setup asks for the project's name, its owner (whose word is final), the stack and its checks, then copies the kit, fills it in and opens a PR.

**A project with work already in it** works too. Setup first surveys it (its docs, branches, existing Claude Code setup and open work) and shows a plan before copying anything: which of its docs the kit uses in place (say, an `adr/` folder as the decisions folder), the branches it really uses, how a clash with its own agents or settings is settled, and a backlog and status filled from its open issues and TODOs. It never overwrites a file the project has. Afterwards, by hand:

- create a `dev` branch and make it the default on GitHub;
- for ponytail in web sessions, enable the `ponytail` plugin on your claude.ai account (its skills are copied into the project too).

## Keep projects current

- `/factory:update` (or "update the factory kit from Adamzvulun/setup") shows what changed in the kit since the project was set up, takes the safe changes after showing you, and never overwrites the project's own files (its CLAUDE.md, backlog, logs and docs).
- `/factory:harvest` takes an improvement a project proved, usually a retro proposal measured as better, and opens a PR here, so every project gets it.

## Working on this repo

`bash tests/check-kit.sh` runs every check (CI runs it too). Bump the version in `plugins/factory/.claude-plugin/plugin.json` and add a line to [`CHANGELOG.md`](CHANGELOG.md) with each change.

## Licenses

MIT ([`LICENSE`](LICENSE)). The vendored skills keep their own licenses, beside them in `plugins/factory/kit/.claude/skills/`: [ponytail](https://github.com/DietrichGebert/ponytail) (MIT), [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills) (MIT), [anthropics/skills](https://github.com/anthropics/skills) (Apache 2.0) and graphify (Apache 2.0).

## Known limits

- The read-only agents (reviewer, cleanup) may run `npx vitest run` to check tests; for another test runner, edit the allowlist in `.claude/hooks/write-only-under.sh` in the project.
- The graphify version is pinned in `.claude/hooks/session-start.sh`; update it there.
