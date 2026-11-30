---
name: setup
description: Set up this project with the factory kit (agent team, GitHub work management, docs as code, ponytail, the code graph, the self-improving loop). Use when the user asks to set up a project from the factory, from Adamzvulun/setup, or runs /factory:setup.
---

# Set up a project from the factory kit

The kit is the folder `kit/` beside this skill's `skills/` folder: `${CLAUDE_PLUGIN_ROOT}/kit` when this runs as the plugin. In a session without the plugin (Claude Code on the web), shallow-clone `https://github.com/Adamzvulun/setup` into the scratchpad and use `<clone>/plugins/factory` as the plugin root. `scripts/factory.py` (Python 3, standard library) does the copying; you do the asking and the checking.

## 1. Look before you ask
- The target is the current project's git root. If `.claude/factory.json` exists, stop: the project already has the kit, so use `/factory:update`.
- Read what's there: the README, the package or build files (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, …), CI, and any `.claude/` or `docs/`. From them, work out the stack and the commands that type-check, lint, format-check and test. Those are the project's full local checks.
- List the kit files the project already has (compare `find <root>/kit -type f` with the project's paths). Install refuses to overwrite them; with `--keep-existing` it keeps them and you merge by hand. Say which.

## 2. Ask once, in one question round
Ask only what you couldn't find, with your best guess as the first, recommended option:
1. The project's name, and one sentence on what it is.
2. The owner: whose word is final on product and design (usually the user; ask for the name they want in the docs, since a public repo shows it).
3. The stack (one line) and the full local checks (the commands, in order).
4. Stack skills from `optional-skills/` (`typescript-pro`, `javascript-pro`, `react-expert`, `fullstack-guardian`, `game-developer`): preselect the ones the stack uses.
5. The code graph (graphify): on by default. It installs a pinned Python tool at session start.

## 3. Install
```
python3 <root>/scripts/factory.py install <root>/kit <project> \
  --set PROJECT_NAME=… --set PROJECT_SUMMARY=… --set OWNER=… --set REPO=owner/name --set STACK=… \
  --check "<cmd>" --check "<cmd>" … [--skills a,b] [--no-graphify] [--keep-existing]
```
It copies the kit, fills the placeholders, and writes `.claude/factory.json` (the kit's commit, the values and a checksum per kit-owned file, for updates). Then, by hand:
- **`.github/workflows/ci.yml`:** replace the failing "Project checks" step with the stack's setup (e.g. `actions/setup-node` pinned to a release) and the same checks.
- **Files you kept** (`--keep-existing`): merge what the kit adds into them yourself and show the result. Above all `.claude/settings.json`: without the kit's hooks, the read-only agents run unguarded. And the project's old CLAUDE.md goes into the kit's "Project facts" section.

## 4. Check
- `grep -rnE '\{\{(PROJECT_NAME|PROJECT_SUMMARY|OWNER|REPO|STACK|STACK_SKILLS|CHECKS|DATE)\}\}' .claude docs .github` prints nothing.
- `bash -n .claude/hooks/*.sh`, and `jq . .claude/settings.json .claude/factory.json` (`jq` must be installed: the agent guard needs it).
- `.claude/settings.json` registers both `agent-guard.sh` and `session-start.sh` (`grep -c 'agent-guard.sh\|session-start.sh'` is at least 2).
- Run `.claude/hooks/session-start.sh` once: it prints the status line.
- Run the full local checks once and say which pass.

## 5. Hand over
- Commit on a new branch (`chore: set up the factory kit`), push, and open a PR into the default branch. On an empty repo, commit to `main` instead.
- Tell the user, briefly, what to do by hand, since these are settings Claude can't change:
  - make a `dev` branch and set it as the default branch on GitHub (Settings, Branches), so PRs go to staging first;
  - for ponytail in Claude Code on the web: enable the `ponytail` plugin on their claude.ai account (the kit also vendors its skills, so the rules apply either way);
  - optional: create the labels WORKFLOW.md lists (`type:*`, `prio:*`, `track:*`); offer to create them with `gh api`.
- Suggest the first steps: `/common-ground` to surface assumptions, then `/brainstorm` or `/plan` for the first feature.
