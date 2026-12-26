#!/usr/bin/env python3
"""Derives plan, tasks, analyze and implement from Spec Kit 1.5.1 (MIT).
Usage: build.py <project created with `specify init --integration cursor-agent`> <plugin folder>"""
import re, sys, pathlib
up, kit = map(pathlib.Path, sys.argv[1:3])

def brand(s):
    s = re.sub(r"__SPECKIT_COMMAND_(\w+)__", lambda m: "/project-" + m[1].lower().replace("specify", "spec"), s)
    for a, b in [("speckit-specify", "project-spec"), ("speckit.specify", "project-spec"), ("speckit-", "project-"),
                 ("speckit.", "project-"), (".specify", ".project-kit"), ("Spec Kit", "Project Kit"), ("spec-kit", "project-kit")]:
        s = s.replace(a, b)
    return s

def drop(s, title):  # drop a section up to the next heading of the same level, ignoring code blocks
    out, skip, fence, level = [], False, False, len(title) - len(title.lstrip("#"))
    for line in s.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence and (m := re.match(r"(#+) ", line)) and (len(m[1]) <= level or not skip):
            skip = line.startswith(title)
        if not skip:
            out.append(line)
    return "\n".join(out)

RULES = """## Project rules (these override the rest)

- Read `.project-kit/project-config.yml` and `.project-kit/memory/constitution.md`.
- Write to the user and produce all artifacts in English.
- Do not move to the next phase on your own.
"""
EXTRA = {
 "plan": ("Technical design of the feature", "- Always fill in the impact section on data, infrastructure, security and dependencies.\n- Draw diagrams with the draw.io MCP.\n- If data or infrastructure change, draft the Confluence page named in the configuration.\n"),
 "tasks": ("Task breakdown", "- Phase headings as `## Phase N: title` and tasks as `- [ ] T001 description`: `project.py` reads them.\n- Include tasks for tests and for updating the Confluence documentation.\n- When done, suggest `/project-analyze`, then `/project-push`.\n"),
 "analyze": ("Consistency between spec, plan and tasks", "- Read-only. Flag as CRITICAL every constitution violation and every requirement without a task.\n"),
 "implement": ("Task implementation", "- Start only if `jira-mapping.json` exists; otherwise ask for `/project-push`.\n- Task branches and commits carry the Jira key.\n- Ask for approval before touching schema, IAM, security, infrastructure, secrets, dependencies, extensive refactoring or a PROD release.\n- When done, suggest `/project-sync` and `/project-check`.\n"),
}
for name, (desc, extra) in EXTRA.items():
    s = (up / f".cursor/skills/speckit-{name}/SKILL.md").read_text()
    body = s.split("---", 2)[2]
    for t in ("## Pre-Execution Checks", "## Mandatory Post-Execution Hooks", "### 9. Check for extension hooks"):
        body = drop(body, t)
    body = "\n".join(l for l in body.split("\n") if not re.search(r"(?i)extension hooks?|hooks\.(before|after)_", l))
    d = kit / f"skills/project-{name}"; d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(f'---\nname: "project-{name}"\ndescription: "{desc}"\n---\n\n' + RULES + extra + brand(body))
for f in [*(kit / "skills/project-init/assets/scripts/bash").glob("*.sh"), *(kit / "skills/project-init/assets/templates").glob("*.md")]:
    f.write_text(brand(f.read_text()))
