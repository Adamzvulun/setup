# CLAUDE.md: the setup repo

This repo holds the **factory kit**, a Claude Code project setup copied into other projects, and the `factory` plugin that installs and updates it. Read [`README.md`](README.md), [`docs/SPEC.md`](docs/SPEC.md) and [ADR 0001](docs/decisions/0001-plugin-and-copied-kit.md) first.

- **Owner:** Adam has the final say. Changes that alter how projects behave (agents, hooks, settings, the self-improvement rules or their hard limits) need his OK, as in the kit's own CLAUDE.md.
- **Keep the kit general:** no product, person, issue number or stack detail in `plugins/factory/kit/`; use the placeholders in SPEC. Stack facts belong in a project's "Project facts".
- **Vendored skills** stay as their authors wrote them, with their licenses beside them.
- **Every change:** run `bash tests/check-kit.sh`, bump the plugin `version` (semantic versioning), add a CHANGELOG line, and open a PR into `main`.
- American English; short sentences; ponytail's rules apply (the smallest complete change).
