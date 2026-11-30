#!/usr/bin/env bash
# The setup repo's checks: run before every PR and in CI.
set -euo pipefail
cd "$(dirname "$0")/.."
kit=plugins/factory/kit
fail=0

# 1. Nothing from the project the kit came from (vendored skills aside).
words='waymark|liron|arabic|morse|supabase|vercel|nour|\badam\b'
if grep -rniE "$words" "$kit" --exclude-dir=skills || grep -rniE "$words" plugins/factory/skills; then
  echo "FAIL: project-specific words in the kit or the plugin skills" >&2
  fail=1
fi

# 2. Only known placeholders.
known='PROJECT_NAME|PROJECT_SUMMARY|OWNER|REPO|STACK|STACK_SKILLS|CHECKS|DATE|LIVE_BRANCH|WORK_BRANCH'
if grep -rnoE '\{\{[A-Z_]+\}\}' "$kit" --exclude-dir=skills | grep -vE "\{\{($known)\}\}"; then
  echo "FAIL: unknown placeholder" >&2
  fail=1
fi

# 3. Valid JSON and shell.
for f in .claude-plugin/marketplace.json plugins/factory/.claude-plugin/plugin.json "$kit/.claude/settings.json"; do
  python3 -m json.tool "$f" >/dev/null || { echo "FAIL: $f" >&2; fail=1; }
done
for f in "$kit"/.claude/hooks/*.sh tests/*.sh; do bash -n "$f" || fail=1; done

# 4. Every skill and agent has a name and a description.
for f in plugins/factory/skills/*/SKILL.md "$kit"/.claude/skills/*/SKILL.md plugins/factory/optional-skills/*/SKILL.md; do
  head -12 "$f" | grep -q '^name:' && head -12 "$f" | grep -q '^description:' || { echo "FAIL: frontmatter $f" >&2; fail=1; }
done
for f in "$kit"/.claude/agents/*.md; do
  [ "$(basename "$f")" = ROSTER.md ] && continue
  head -12 "$f" | grep -q '^name:' && head -12 "$f" | grep -q '^description:' || { echo "FAIL: frontmatter $f" >&2; fail=1; }
done

# 5. The script.
python3 -m unittest discover -s tests -q || fail=1

[ "$fail" = 0 ] && echo "check-kit: all passed"
exit "$fail"
