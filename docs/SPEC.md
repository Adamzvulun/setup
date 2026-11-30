# The kit: spec

The kit is a Claude Code project setup: an agent team, GitHub-based work management, docs as code, ponytail, the code graph (graphify) and a self-improving loop. It comes from the Waymark project (`Adamzvulun/Liron`), where it was built and proved out, with everything specific to Waymark removed.

## Layout

```
.claude-plugin/marketplace.json     the marketplace (one plugin: factory)
plugins/factory/
  .claude-plugin/plugin.json
  skills/setup|update|harvest/      /factory:setup, /factory:update, /factory:harvest
  kit/                              copied into a project, path for path
  optional-skills/                  stack skills; setup copies the ones that fit the stack
SETUP.md                            what a cloud session follows ("set this project up from Adamzvulun/setup")
tests/check-kit.sh                  the repo's own checks
```

## Placeholders

Files in `kit/` use these. `/factory:setup` fills them in, and no placeholder is left in a project after setup.

| Placeholder | Meaning | Example |
|---|---|---|
| `{{PROJECT_NAME}}` | the product's name | Waymark |
| `{{PROJECT_SUMMARY}}` | one sentence on what it is | a personal, game-like learning hub |
| `{{OWNER}}` | the person with the final say (product owner, and usually the user) | Adam |
| `{{REPO}}` | `owner/name` on GitHub | Adamzvulun/Liron |
| `{{STACK}}` | the stack, one line | TypeScript, React, Vite, Supabase, Vercel |
| `{{CHECKS}}` | the full local checks, as a Markdown list of commands | `npx tsc -b`, `npx eslint .`, … |
| `{{DATE}}` | the setup date, YYYY-MM-DD | 2026-11-30 |
| `{{LIVE_BRANCH}}` | the branch that is live (default `main`) | main |
| `{{WORK_BRANCH}}` | the branch PRs go into (default `dev`; the live branch if there's only one) | dev |

An existing project can also keep a kit folder where it already keeps that kind of file: `--map docs/decisions=docs/adr` installs there, rewrites the kit's links to it, and updates follow it.

## Rules for turning Liron's files into kit files

1. **Keep the method; drop the product.** Agents, commands, hooks, rules, limits and the workflow stay. Remove what's specific to Waymark: Arabic, Morse, Supabase, Vercel, React, Nour, the city, issue and PR numbers, HANDOFF numbers, ADR numbers above 0001, and dated quotes. A rule kept from a dated quote ("(Adam, 2026-11-22)") keeps its text but loses the attribution.
2. **Name nobody.** "Adam" becomes `{{OWNER}}`. The repo is public.
3. **Stack facts go to one place:** the "Project facts" section of `kit/.claude/CLAUDE.md`. An agent that needs the checks says "the full local checks (CLAUDE.md, Project facts)", not a list of tools.
4. **Logs and trackers start empty:** BACKLOG, `improve/LOG.md`, `PROPOSALS.md`, `CHANGELOG.md`, STATUS, HANDOFF, PLAN and ROADMAP keep their headings, table headers and a one-line description of how to use them, with no entries.
5. **Change no behavior.** The hard limits, the review gate, the write guards and the escalation rules come through word for word, apart from the replacements above. Don't add features. The one addition Adam asked for: `/brainstorm`, options before building (2026-11-30).
6. **American English;** keep the house style (short sentences, lists).
7. **Vendored skills are untouched,** and their licenses stay beside them.

## Who owns which file (for /factory:update)

- **Kit-owned:** `.claude/agents/`, `.claude/commands/`, `.claude/hooks/`, `.claude/references/`, `.claude/skills/` (kit skills), `docs/decisions/0000-template.md`, `.github/ISSUE_TEMPLATE/`, `.github/pull_request_template.md`. Update replaces these, after showing a diff, unless the project changed them since setup (the checksums in `.claude/factory.json`). Then it asks.
- **Project-owned:** everything else, including `.claude/CLAUDE.md`, `settings.json`, BACKLOG, `improve/`, `docs/process/`, `.github/workflows/`. Update never overwrites these. It may propose a change to the kit-owned parts of CLAUDE.md (everything above "Project facts") as a diff.

`.claude/factory.json` records the kit source, its commit and a sha256 per kit-owned file.
