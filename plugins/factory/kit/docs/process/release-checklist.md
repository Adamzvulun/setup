# Release checklist

A walk on the **dev site**, before the release PR goes into `{{LIVE_BRANCH}}`. Copy this file to `releases/vX.Y.Z-checklist.md` for each release (or tick it in the release PR). Tick each line, or write what went wrong under it. Claude fixes what you find, with tests, before the release.

Do the walk on a phone first. Then repeat the lines marked 🖥 on a desktop browser.

## 1. Before the walk
- [ ] The full local checks pass ({{PROJECT_NAME}}'s list is in `.claude/CLAUDE.md`, Project facts).
- [ ] CI is green on the release PR, and the job logs show no skipped checks.
- [ ] Migrations, keys and settings the release needs are in place on the live environment.

## 2. A new user (15 minutes)
- [ ] 🖥 **Sign up or start.** Good: you know what {{PROJECT_NAME}} is and what to do first.
- [ ] **Follow the first path without help.** Good: you always know what to do next.
- [ ] **On the phone.** Good: nothing is cut off, and every control can be tapped.

## 3. What this release changed
- [ ] One line per change in the release notes, each with a "Good:" result.

## 4. Last line
- [ ] **Anything that annoyed you, and any moment you didn't know what to do.** Write them here, however small:

&nbsp;

## After the release (Claude's lines, for {{OWNER}} to run)
- [ ] Tag `{{LIVE_BRANCH}}` with the version.
- [ ] Open the live site and check the first screen, sign-in and one core action.
