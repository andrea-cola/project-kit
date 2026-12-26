#!/usr/bin/env python3
"""Copy the Project Kit scripts, templates and configuration into a project.

Usage: init.py [project folder]
"""
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"


def init(folder: str) -> bool:
    """Install the project files. Returns True if an existing configuration was kept."""
    project = Path(folder).resolve()
    if not project.is_dir():
        sys.exit(f"Folder not found: {project}")
    dest = project / ".project-kit"
    for name in ("scripts", "templates"):
        shutil.copytree(ASSETS / name, dest / name, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for script in (dest / "scripts/bash").glob("*.sh"):
        script.chmod(0o755)
    (dest / "memory").mkdir(exist_ok=True)
    config = dest / "project-config.yml"
    kept = config.exists()
    if not kept:
        shutil.copy2(ASSETS / "project-config.yml", config)
    print("Existing project-config.yml kept." if kept else f"Created {config}")
    return kept


if __name__ == "__main__":
    init(sys.argv[1] if len(sys.argv) > 1 else ".")
