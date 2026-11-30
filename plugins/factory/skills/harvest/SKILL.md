---
name: harvest
description: Carry an improvement a project made to its kit files (an agent, command, hook or rule, usually an applied retro proposal) back into the factory kit, so every project gets it. Use when the user asks to harvest, upstream or send back an improvement to Adamzvulun/setup, or runs /factory:harvest.
---

# Harvest an improvement back into the kit

1. **Find candidates.** In the project, run `python3 <root>/scripts/factory.py status <root>/kit <project>` and take the `local` and `both` files. Read `.claude/improve/CHANGELOG.md` too: an applied proposal that the next retro measured as **better** is the best candidate; one marked neutral or not yet measured is not ready.
2. **Make it general.** Rewrite the change for any project: no product names, people, issue numbers or stack details. Use the kit's placeholders (`{{OWNER}}`, `{{PROJECT_NAME}}`, …; see `docs/SPEC.md` in the setup repo) where the project's values appear. Stack facts belong in a project's CLAUDE.md "Project facts", not in the kit. If the project was set up with `--map` (its `.claude/factory.json` has `map`), put the change back at the kit's own path and undo the rewritten paths in its text.
3. **Check it against the kit's hard limits:** nothing that weakens tests or review, removes a safety or escalation rule, widens permissions or lowers the bar.
4. **Open a PR in `Adamzvulun/setup`:** a branch, the kit file changed, the plugin's `version` bumped (patch for a fix, minor for a new behavior), a line in `CHANGELOG.md` saying which project it came from and the metric that moved, and `tests/check-kit.sh` passing. The setup repo needs to be attached to the session (and cloned) to push there.
5. **Then** the project can take the kit's version with `/factory:update`, so the two stay in step.
