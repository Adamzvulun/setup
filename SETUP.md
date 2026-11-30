# Set up a project from this repo

For Claude, in a session where the `factory` plugin isn't installed (Claude Code on the web, for example). The user asked to set their project up from `Adamzvulun/setup`.

1. Shallow-clone this repo into your scratchpad: `git clone --depth 1 https://github.com/Adamzvulun/setup <scratchpad>/setup`. It's public. If the session's network or git proxy refuses the clone, ask the user to attach `Adamzvulun/setup` to the session (or allow github.com), then clone again.
2. Follow [`plugins/factory/skills/setup/SKILL.md`](plugins/factory/skills/setup/SKILL.md) step by step, with `<scratchpad>/setup/plugins/factory` as the plugin root wherever it says `${CLAUDE_PLUGIN_ROOT}`.

To update a project later, follow [`skills/update/SKILL.md`](plugins/factory/skills/update/SKILL.md) the same way; to send an improvement back, [`skills/harvest/SKILL.md`](plugins/factory/skills/harvest/SKILL.md).
