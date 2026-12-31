"""Installer for Project Kit: copies the plugin content into a project."""
import argparse
import runpy
import shutil
import sys
from importlib.metadata import version
from pathlib import Path

REMOVED_SKILLS = ("project-sync",)  # commands of earlier versions, deleted on update


def plugin_dir() -> Path:
    packaged = Path(__file__).parent / "plugin"
    return packaged if packaged.is_dir() else Path(__file__).parents[2] / "plugin"


def init(folder: str) -> None:
    target = Path(folder).resolve()
    if not target.is_dir():
        sys.exit(f"Folder not found: {target}")
    plugin = plugin_dir()
    for name in REMOVED_SKILLS:
        shutil.rmtree(target / ".cursor/skills" / name, ignore_errors=True)
    shutil.copytree(plugin / "skills", target / ".cursor/skills", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    rules = target / ".cursor/rules"
    rules.mkdir(parents=True, exist_ok=True)
    shutil.copy2(plugin / "rules/project.mdc", rules)
    runpy.run_path(str(plugin / "skills/project-init/init.py"))["init"](str(target))
    print(f"Project Kit {version('project-kit')} installed in {target}")
    print("Next: run /project-init in Cursor.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="project-kit", description="Install Project Kit into a project.")
    parser.add_argument("--version", action="version", version=version("project-kit"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="install or update the kit").add_argument("folder", nargs="?", default=".")
    init(parser.parse_args().folder)
