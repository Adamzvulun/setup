# The plan

How to use this file: it is the work order. Whoever builds next works through it top to bottom and ticks tasks off here. Each task is also a GitHub issue (its number is beside its title).

## How to work this plan

1. **Order.** Take the phases in turn, and inside a phase the tasks in the order listed.
2. **Gates.** A 🚧 gate is a point where only {{OWNER}} can act. Do everything up to it, write the question where the task says, and keep working on the next task that doesn't depend on it.
3. **Definition of done for every task:** its "Done when" list is true; tests cover the new behavior; the full local checks pass (CLAUDE.md, Project facts); docs are updated in the same PR; the PR is merged into `{{WORK_BRANCH}}` (with a single branch, where that is `{{LIVE_BRANCH}}`: the PR is open for {{OWNER}}); the task's box is ticked here and its issue is closed.
4. **If a task turns out wrong or impossible,** don't drop it quietly. Write what you found under the task and on its issue, and propose the change.
5. **Keep the place.** After every merged PR, tick the task here.

## Phase 1 — (name)

### ☐ 1.1 (#N) · (task title)
- **Done when:** (testable list)
