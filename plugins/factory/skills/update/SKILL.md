---
name: update
description: Bring a project set up from the factory kit up to the kit's latest version, showing each change first and never overwriting the project's own files. Use when the user asks to update the factory kit, the agents or the workflow from Adamzvulun/setup, or runs /factory:update.
---

# Update a project's factory kit

Work from the kit's latest version: with the plugin, run `/plugin marketplace update adamzvulun` first and use `${CLAUDE_PLUGIN_ROOT}`; without it, shallow-clone `https://github.com/Adamzvulun/setup` into the scratchpad and use `<clone>/plugins/factory`. The project must have `.claude/factory.json`; if it doesn't, use `/factory:setup`.

1. **See what changed** (the output shows the kit's version and the one the project is on): `python3 <root>/scripts/factory.py status <root>/kit <project>`. Each kit-owned file is:
   - `upstream`: only the kit changed. Safe to take.
   - `new`: the kit added it. Safe to take.
   - `local`: only the project changed it. Leave it.
   - `both`: both changed it. Show both diffs and propose a merge; never take the kit's version blind.
   - `removed`: the kit dropped it. Ask before deleting.
2. **Show the user** the list and the diffs that matter (`diff <path> <(python3 <root>/scripts/factory.py show <root>/kit <project> <path>)`). Group them: safe, needs a merge, deletions.
3. **Apply** what they accept: `python3 <root>/scripts/factory.py apply <root>/kit <project> <path> …`. For a `both` file, write the merged version yourself, then record it with `apply --merged <path>`, which writes nothing.
4. **Project-owned files** (CLAUDE.md, settings.json, BACKLOG, `improve/`, `docs/process/`, workflows) are never written by the script. Compare the kit's CLAUDE.md, everything above "Project facts", with the project's, and propose the differences as a diff the user approves. Do the same for `settings.json` hooks, but leave out graphify's when `.claude/factory.json` has `"graphify": false`.
5. **Check** as setup does (no placeholders left, `bash -n` hooks, `jq` on the JSON, the session-start hook prints its line), commit on a branch as `chore: update the factory kit to <version>`, and open a PR.

Changes to agents, hooks, settings or the self-improvement rules are the kind the kit's CLAUDE.md says need the owner's OK: an update PR is that request, so list them plainly in its body.
