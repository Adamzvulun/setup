"""Tests for plugins/factory/scripts/factory.py: install, status, apply and show, on a copy of the
real kit in a temp folder. Run: python3 -m unittest discover tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import importlib.util

ROOT = Path(__file__).resolve().parents[1] / "plugins" / "factory"
spec = importlib.util.spec_from_file_location("factory", ROOT / "scripts" / "factory.py")
factory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(factory)

VALUES = [
    "PROJECT_NAME=Lantern",
    "PROJECT_SUMMARY=a reading tracker",
    "OWNER=Sam",
    "REPO=sam/lantern",
    "STACK=Python, Django",
]
AGENT = ".claude/agents/builder.md"


def run(*argv) -> str:
    """The script as a user runs it; a failure raises SystemExit, as the script does."""
    done = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "factory.py"), *map(str, argv)], capture_output=True, text=True
    )
    if done.returncode:
        raise SystemExit(done.stderr)
    return done.stdout


class FactoryTest(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        # A copy, so a test can change "the kit" without touching the real one.
        shutil.copytree(ROOT / "kit", tmp / "plugin" / "kit")
        shutil.copytree(ROOT / "optional-skills", tmp / "plugin" / "optional-skills")
        self.kit, self.project = tmp / "plugin" / "kit", tmp / "project"
        self.project.mkdir()

    def install(self, *extra):
        sets = [x for v in VALUES for x in ("--set", v)]
        return run("install", self.kit, self.project, *sets, "--check", "pytest", "--check", "ruff check .", *extra)

    def status(self):
        return json.loads(run("status", self.kit, self.project))["files"]

    def test_install_fills_every_placeholder_and_records_state(self):
        self.install("--skills", "typescript-pro", "--no-graphify")
        claude = (self.project / ".claude/CLAUDE.md").read_text()
        self.assertIn("Lantern: a reading tracker", claude)
        self.assertIn("  - `pytest`\n  - `ruff check .`", claude)
        self.assertIn("`typescript-pro`", claude)
        for path in self.project.rglob("*"):
            if path.is_file() and ".claude/skills/" not in path.as_posix():
                self.assertNotRegex(path.read_text(errors="ignore"), factory.PLACEHOLDER, path)
        state = json.loads((self.project / factory.STATE).read_text())
        self.assertFalse(state["graphify"])
        self.assertIn(AGENT, state["files"])
        self.assertIn(".claude/skills/typescript-pro/SKILL.md", state["files"])
        self.assertNotIn(".claude/CLAUDE.md", state["files"])  # project-owned
        self.assertEqual((self.project / ".gitignore").read_text(), "graphify-out/\n")
        self.assertTrue(((self.project / ".claude/hooks/session-start.sh").stat().st_mode & 0o111))

    def test_install_ignores_the_graph_folder_once(self):
        (self.project / ".gitignore").write_text("node_modules/\ngraphify-out/\n")
        self.install()
        self.assertEqual((self.project / ".gitignore").read_text(), "node_modules/\ngraphify-out/\n")

    def test_install_refuses_to_overwrite_and_needs_values(self):
        (self.project / ".claude").mkdir()
        (self.project / ".claude/CLAUDE.md").write_text("mine")
        with self.assertRaises(SystemExit):
            self.install()
        self.install("--keep-existing")
        self.assertEqual((self.project / ".claude/CLAUDE.md").read_text(), "mine")
        with self.assertRaises(SystemExit):
            self.install()  # already installed
        with self.assertRaises(SystemExit):
            run("install", self.kit, self.project / "x", "--check", "pytest")

    def test_status_tells_kit_changes_from_project_changes(self):
        self.install()
        self.assertEqual(self.status(), {})
        (self.kit / AGENT).write_text((self.kit / AGENT).read_text() + "\nKit change for {{OWNER}}.\n")
        (self.project / ".claude/agents/scout.md").write_text("project change")
        (self.kit / ".claude/commands/new.md").write_text("new command")
        self.assertEqual(
            self.status(),
            {AGENT: "upstream", ".claude/agents/scout.md": "local", ".claude/commands/new.md": "new"},
        )
        self.assertTrue(run("show", self.kit, self.project, AGENT).endswith("Kit change for Sam.\n"))

        run("apply", self.kit, self.project, AGENT, ".claude/commands/new.md")
        self.assertIn("Kit change for Sam.", (self.project / AGENT).read_text())
        self.assertEqual(self.status(), {".claude/agents/scout.md": "local"})

        # Both changed: merged by hand, then recorded without being overwritten.
        (self.kit / ".claude/agents/scout.md").write_text("kit change")
        self.assertEqual(self.status(), {".claude/agents/scout.md": "both"})
        (self.project / ".claude/agents/scout.md").write_text("merged")
        run("apply", self.kit, self.project, ".claude/agents/scout.md", "--merged")
        self.assertEqual((self.project / ".claude/agents/scout.md").read_text(), "merged")
        self.assertEqual(self.status(), {".claude/agents/scout.md": "local"})

        (self.kit / ".claude/commands/new.md").unlink()
        self.assertEqual(self.status()[".claude/commands/new.md"], "removed")

    def test_apply_refuses_paths_outside_the_kit(self):
        self.install()
        (self.project / ".claude/agents/my-own.md").write_text("mine")
        outside = self.project.parent / "outside.txt"
        outside.write_text("keep")
        for path in (
            ".claude/CLAUDE.md",  # project-owned
            ".claude/agents/../../outside.txt",  # traversal
            ".claude/hooks/../settings.json",
            ".claude/agents/my-own.md",  # under a kit folder, but never from the kit
            str(self.project / AGENT),  # absolute
        ):
            with self.assertRaises(SystemExit, msg=path):
                run("apply", self.kit, self.project, path)
        self.assertEqual(outside.read_text(), "keep")
        self.assertTrue((self.project / ".claude/settings.json").exists())
        self.assertEqual((self.project / ".claude/agents/my-own.md").read_text(), "mine")

    def test_apply_of_a_removed_file_deletes_it_unless_merged(self):
        self.install()
        (self.kit / ".claude/commands/task.md").unlink()
        (self.kit / ".claude/commands/plan.md").unlink()
        run("apply", self.kit, self.project, ".claude/commands/plan.md", "--merged")
        self.assertTrue((self.project / ".claude/commands/plan.md").exists())
        run("apply", self.kit, self.project, ".claude/commands/task.md")
        self.assertFalse((self.project / ".claude/commands/task.md").exists())
        self.assertEqual(self.status(), {})

    def test_the_project_is_on_the_kit_version_only_when_nothing_is_left(self):
        self.install()
        manifest = self.kit.parent / ".claude-plugin" / "plugin.json"
        manifest.parent.mkdir()
        manifest.write_text('{"name": "factory", "version": "9.0.0"}')
        (self.kit / ".claude/commands/a.md").write_text("a")
        (self.kit / ".claude/commands/b.md").write_text("b")
        run("apply", self.kit, self.project, ".claude/commands/a.md")
        state = json.loads((self.project / factory.STATE).read_text())
        self.assertEqual(state["version"], "unknown")
        run("apply", self.kit, self.project, ".claude/commands/b.md")
        state = json.loads((self.project / factory.STATE).read_text())
        self.assertEqual(state["version"], "9.0.0")

    def test_no_graphify_drops_its_hooks_and_keeps_the_rest(self):
        self.install("--no-graphify")
        settings = (self.project / ".claude/settings.json").read_text()
        self.assertNotIn("graphify hook-guard", settings)
        self.assertIn("agent-guard.sh", settings)
        self.assertIn("session-start.sh", settings)

    def test_map_puts_kit_files_where_the_project_keeps_them(self):
        self.install("--map", "docs/decisions=docs/adr", "--set", "WORK_BRANCH=develop")
        self.assertTrue((self.project / "docs/adr/0000-template.md").exists())
        self.assertFalse((self.project / "docs/decisions").exists())
        workflow = (self.project / "docs/process/WORKFLOW.md").read_text()
        self.assertIn("docs/adr/", workflow)
        self.assertNotIn("docs/decisions/", workflow)
        self.assertIn("`develop`", workflow)
        self.assertIn("`main`", (self.project / ".claude/commands/away.md").read_text())
        # Still tracked as kit-owned, under its new path, and updates follow it there.
        self.assertEqual(self.status(), {})
        template = self.kit / "docs/decisions/0000-template.md"
        template.write_text(template.read_text() + "\nKit change.\n")
        self.assertEqual(self.status(), {"docs/adr/0000-template.md": "upstream"})
        run("apply", self.kit, self.project, "docs/adr/0000-template.md")
        self.assertIn("Kit change.", (self.project / "docs/adr/0000-template.md").read_text())
        with self.assertRaises(SystemExit):
            run("apply", self.kit, self.project, "docs/decisions/0000-template.md")

    def test_map_refuses_paths_outside_the_project(self):
        for bad in ("docs/decisions=../adr", "docs/decisions", "=docs/adr", "docs/decisions=/tmp/adr"):
            with self.assertRaises(SystemExit, msg=bad):
                self.install("--map", bad)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_map_rewrites_only_the_mapped_path(self):
        (self.kit / "docs/process/NOTES.md").write_text(
            "docs/decisions/x.md, `docs/decisions`, (docs/decisions), \"docs/decisions\".\n"
            "docs/decisions-old/x.md, foo/docs/decisions/x.md, docs/decisions.md\n"
        )
        self.install("--map", "docs/decisions=docs/adr", "--map", "docs/research=docs/adr-research")
        self.assertEqual(
            (self.project / "docs/process/NOTES.md").read_text(),
            "docs/adr/x.md, `docs/adr`, (docs/adr), \"docs/adr\".\n"
            "docs/decisions-old/x.md, foo/docs/decisions/x.md, docs/decisions.md\n",
        )

    def test_map_input_is_checked(self):
        for bad in (
            [".claude/hooks=tools/hooks"],  # Claude Code only looks in .claude/
            [".github/ISSUE_TEMPLATE=templates"],
            ["docs/decision=docs/adr"],  # matches no kit file
            ["docs=documents", "docs/decisions=adr"],  # overlap
            ["docs/decisions=docs/x", "docs/research=docs/x"],  # one destination
        ):
            with self.assertRaises(SystemExit, msg=bad):
                self.install(*[x for m in bad for x in ("--map", m)])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_one_branch_means_away_merges_nothing(self):
        self.install("--set", "LIVE_BRANCH=main", "--set", "WORK_BRANCH=main")
        away = (self.project / ".claude/commands/away.md").read_text()
        self.assertIn("merge into `main`, release, tag or deploy production. With a single branch", away)
        self.assertIn("that means merge nothing at all", away)
        self.assertIn('branches: ["main", "main"]', (self.project / ".github/workflows/ci.yml").read_text())
        with self.assertRaises(SystemExit):
            run("install", self.kit, self.project / "other", *[x for v in VALUES for x in ("--set", v)],
                "--set", "LIVE_BRANCH=", "--check", "pytest")

    def test_a_project_set_up_before_the_branch_settings_updates_cleanly(self):
        self.install()
        path = self.project / factory.STATE
        state = json.loads(path.read_text())
        for key in ("LIVE_BRANCH", "WORK_BRANCH"):
            del state["values"][key]
        del state["map"]
        path.write_text(json.dumps(state))
        self.assertEqual(self.status(), {})
        self.assertNotIn("{{", run("show", self.kit, self.project, ".claude/commands/away.md"))

    def test_bad_input_writes_nothing(self):
        with self.assertRaises(SystemExit):
            self.install("--skills", "no-such-skill")
        with self.assertRaises(SystemExit):
            run("install", self.kit, self.project, "--set", "PROJECT_NAME", "--check", "pytest")
        self.assertEqual(list(self.project.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
