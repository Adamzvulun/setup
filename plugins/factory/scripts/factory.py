#!/usr/bin/env python3
"""Copies the factory kit into a project and keeps it current. Standard library only.

  factory.py install KIT TARGET --set KEY=VALUE ... [--check CMD ...] [--skills a,b] [--no-graphify]
  factory.py status  KIT TARGET     what changed in the kit and in the project since setup
  factory.py show    KIT TARGET PATH   the kit's version of a file, placeholders filled (for diffs)
  factory.py apply   KIT TARGET PATH ... [--merged]   take the kit's version of these files
                                                     (--merged: you merged them by hand; just record it)

The skills in ../skills/ drive it; docs/SPEC.md says which files the kit owns.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

STATE = ".claude/factory.json"
KIT_OWNED = (
    ".claude/agents/",
    ".claude/commands/",
    ".claude/hooks/",
    ".claude/references/",
    ".claude/skills/",
    "docs/decisions/0000-template.md",
    ".github/ISSUE_TEMPLATE/",
    ".github/pull_request_template.md",
)
REQUIRED = ("PROJECT_NAME", "PROJECT_SUMMARY", "OWNER", "REPO", "STACK")
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")


def kit_owned(rel: str) -> bool:
    return any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in KIT_OWNED)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def kit_files(kit: Path):
    return sorted(p.relative_to(kit).as_posix() for p in kit.rglob("*") if p.is_file())


def render(path: Path, values: dict) -> bytes:
    """The kit file with its placeholders filled. Binary files pass through."""
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    # Unknown names are left alone: vendored skills may hold their own {{...}} text.
    return PLACEHOLDER.sub(lambda m: values.get(m.group(1), m.group(0)), text).encode("utf-8")


def kit_commit(kit: Path) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(kit), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def load_state(target: Path) -> dict:
    path = target / STATE
    if not path.exists():
        sys.exit(f"{path} is missing: this project wasn't set up from the kit (run install)")
    return json.loads(path.read_text())


def save_state(target: Path, state: dict) -> None:
    (target / STATE).write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def write(target: Path, rel: str, data: bytes, kit_path: Path) -> None:
    out = target / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    shutil.copymode(kit_path, out)


def install(args) -> None:
    kit, target = Path(args.kit).resolve(), Path(args.target).resolve()
    if (target / STATE).exists():
        sys.exit(f"{target / STATE} exists: this project already has the kit (use status and apply)")
    if bad := [kv for kv in args.set if "=" not in kv]:
        sys.exit(f"--set takes KEY=VALUE, not {bad[0]!r}")
    values = dict(kv.split("=", 1) for kv in args.set)
    if missing := [k for k in REQUIRED if not values.get(k)]:
        sys.exit(f"missing --set {', '.join(missing)}")
    if not args.check:
        sys.exit("give at least one --check: the project's full local checks")
    values["CHECKS"] = "\n".join(f"  - `{c}`" for c in args.check)
    chosen = sorted(filter(None, args.skills.split(",")))
    values["STACK_SKILLS"] = ", ".join(f"`{s}`" for s in chosen) or "none"
    values.setdefault("DATE", date.today().isoformat())

    sources = {rel: kit / rel for rel in kit_files(kit)}
    optional = kit.parent / "optional-skills"
    for name in filter(None, args.skills.split(",")):
        skill = optional / name
        if not skill.is_dir():
            sys.exit(f"no optional skill {name!r}: choose from {', '.join(sorted(p.name for p in optional.iterdir()))}")
        for p in skill.rglob("*"):
            if p.is_file():
                sources[f".claude/skills/{name}/{p.relative_to(skill).as_posix()}"] = p

    clashes = [rel for rel in sources if (target / rel).exists()]
    if clashes and not args.keep_existing:
        sys.exit("these files already exist; move them or pass --keep-existing:\n  " + "\n  ".join(clashes))

    hashes = {}
    for rel, src in sources.items():
        if (target / rel).exists():
            continue
        data = render(src, values)
        write(target, rel, data, src)
        if kit_owned(rel):
            hashes[rel] = sha(data)
    if args.no_graphify and ".claude/settings.json" in sources and ".claude/settings.json" not in clashes:
        drop_graphify_hooks(target / ".claude/settings.json")
    ignore = target / ".gitignore"
    lines = ignore.read_text().splitlines() if ignore.exists() else []
    if "graphify-out/" not in lines:
        # The session-start hook's log and the code graph: rebuilt each session, never committed.
        ignore.write_text("\n".join([*lines, "graphify-out/"]) + "\n")
    save_state(
        target,
        {
            "source": "https://github.com/Adamzvulun/setup",
            "commit": kit_commit(kit),
            "version": kit_version(kit),
            "graphify": not args.no_graphify,
            "skills": sorted(filter(None, args.skills.split(","))),
            "values": values,
            "files": hashes,
        },
    )
    print(f"installed {len(sources) - len(clashes)} files; kept {len(clashes)} existing")


def drop_graphify_hooks(settings: Path) -> None:
    """Without graphify its binary is never installed, so its hooks would fail on every call."""
    config = json.loads(settings.read_text())
    for event, entries in list(config.get("hooks", {}).items()):
        for entry in entries:
            entry["hooks"] = [h for h in entry["hooks"] if not h.get("command", "").startswith("graphify ")]
        config["hooks"][event] = [e for e in entries if e["hooks"]]
    settings.write_text(json.dumps(config, indent=2) + "\n")


def kit_version(kit: Path) -> str:
    manifest = kit.parent / ".claude-plugin" / "plugin.json"
    return json.loads(manifest.read_text()).get("version", "unknown") if manifest.exists() else "unknown"


def kit_sources(kit: Path, state: dict) -> dict:
    sources = {rel: kit / rel for rel in kit_files(kit) if kit_owned(rel)}
    optional = kit.parent / "optional-skills"
    for name in state.get("skills", []):
        for p in (optional / name).rglob("*"):
            if p.is_file():
                sources[f".claude/skills/{name}/{p.relative_to(optional / name).as_posix()}"] = p
    return sources


def changes(kit: Path, target: Path, state: dict) -> dict:
    """Each kit-owned file's state: new, upstream (only the kit changed), local (only the project
    changed), both, removed (gone from the kit), or same."""
    sources, recorded, out = kit_sources(kit, state), state["files"], {}
    for rel in sorted(set(sources) | set(recorded)):
        here = target / rel
        mine = sha(here.read_bytes()) if here.exists() else None
        theirs = sha(render(sources[rel], state["values"])) if rel in sources else None
        was = recorded.get(rel)
        if theirs is None:
            out[rel] = "removed"
        elif was is None:
            out[rel] = "new" if mine is None else ("same" if mine == theirs else "both")
        elif mine == theirs:
            out[rel] = "same"
        elif mine == was:
            out[rel] = "upstream"
        elif theirs == was:
            out[rel] = "local"
        else:
            out[rel] = "both"
    return out


def status(args) -> None:
    kit, target = Path(args.kit).resolve(), Path(args.target).resolve()
    state = load_state(target)
    found = {rel: s for rel, s in changes(kit, target, state).items() if s != "same"}
    print(
        json.dumps(
            {
                "kit": {"version": kit_version(kit), "commit": kit_commit(kit)},
                "installed": {"version": state.get("version", "unknown"), "commit": state["commit"]},
                "files": found,
            },
            indent=2,
        )
    )


def apply(args) -> None:
    kit, target = Path(args.kit).resolve(), Path(args.target).resolve()
    state = load_state(target)
    sources = kit_sources(kit, state)
    for rel in args.paths:
        parts = Path(rel).parts
        if Path(rel).is_absolute() or ".." in parts or not kit_owned(rel):
            sys.exit(f"{rel} isn't a kit-owned path; the project owns it")
        if rel not in sources and rel not in state["files"]:
            sys.exit(f"{rel} isn't in the kit and wasn't installed from it")
    for rel in args.paths:
        if rel in sources:
            data = render(sources[rel], state["values"])
            if not args.merged:
                write(target, rel, data, sources[rel])
            # Recording the kit's version means only later kit changes show as upstream.
            state["files"][rel] = sha(data)
        else:
            if not args.merged:
                (target / rel).unlink(missing_ok=True)
            state["files"].pop(rel, None)
    # The project is on the kit's version only once nothing from it is left to take.
    if all(s in ("same", "local") for s in changes(kit, target, state).values()):
        state["commit"], state["version"] = kit_commit(kit), kit_version(kit)
    save_state(target, state)
    print(f"applied {len(args.paths)} files")


def show(args) -> None:
    kit, target = Path(args.kit).resolve(), Path(args.target).resolve()
    state = load_state(target)
    sources = kit_sources(kit, state)
    if args.path not in sources:
        sys.exit(f"{args.path} isn't a kit-owned file in this kit")
    sys.stdout.buffer.write(render(sources[args.path], state["values"]))


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("install")
    p.add_argument("kit")
    p.add_argument("target")
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--check", action="append", default=[], metavar="CMD")
    p.add_argument("--skills", default="", help="optional skills, comma-separated")
    p.add_argument("--no-graphify", action="store_true")
    p.add_argument("--keep-existing", action="store_true", help="leave files the project already has")
    p.set_defaults(run=install)
    for name, run in (("status", status), ("apply", apply), ("show", show)):
        p = sub.add_parser(name)
        p.add_argument("kit")
        p.add_argument("target")
        if name == "show":
            p.add_argument("path")
        if name == "apply":
            p.add_argument("paths", nargs="+")
            p.add_argument("--merged", action="store_true", help="you merged these by hand: record them, write nothing")
        p.set_defaults(run=run)
    args = parser.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main()
