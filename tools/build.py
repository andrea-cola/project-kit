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
LIVE_JIRA = """
## Live Jira updates (these override the rest)

Jira must show who is working on what at every moment. Update it at each step below, not at the end and not in batches. These updates need no confirmation. If Jira cannot be read or written, stop: do not work on a task that others cannot see.

Names come from `jira.status` and `jira.date_fields`; if `to_do` is missing, use "To Do". If the start field is empty, use the one named "Start date". The user is the account returned by `atlassianUserInfo`. Get the keys with `python3 .project-kit/scripts/project.py plan <feature>`. Use `editJiraIssue` for assignee and dates, `transitionJiraIssue` for status. "Today" is the output of `date +%F`.

**Before the first file change of a task, claim it:**

1. Read the task and its Story again from Jira (`getJiraIssue`), even if you read them earlier.
2. If the task is assigned to someone else, or is already Done or In Progress with no assignee, do not touch it. Say who has it or what is wrong, and propose the next task that is free and whose dependencies are done. Take over a colleague's task only if the user explicitly asks for that task.
3. Assign the task to the user, move it to `status.in_progress` and set the start date to today if it is empty.
4. Read the task again. If the assignee is no longer the user, a colleague claimed it at the same time: stop and go back to step 2.
5. Story: if it has no assignee, assign it to the user. If it belongs to someone else, leave the assignee and say so. Move it to `status.in_progress` if it is not already, and set the start date if it is empty.
6. Epic: move it to `status.in_progress` if it is not already, and set the start date if it is empty. Do not change its assignee.

Claim only the task you are starting, never a whole phase. Claim parallel tasks [P] one by one, as each one starts. If the task is already assigned to the user and In Progress, resume it.

**As soon as a task is finished:**

1. Tests pass, the task is ticked `[X]` in `tasks.md`, and the work is committed with the Jira key.
2. Move the task to `status.done`, set the end date to today if it is empty, and add a comment (`addOrEditJiraIssueComment`): what was done, commits, tests, deviations.
3. If all Sub-tasks of the Story are Done in Jira, move the Story to `status.done` and set its end date, if empty, to the latest end date of its Sub-tasks.
4. If all Stories of the Epic are Done, say so: a person closes the Epic.
5. Only then claim the next task.

**If a task stops before it is finished:**

- Blocked, failed or waiting for approval: leave it In Progress and assigned, and add a comment with the reason.
- The user gives it up: remove the assignee, move it back to `status.to_do` and add a comment with what is already done.

If a date field already holds another date, keep it. If Jira rejects a date, report the message and carry on. If Jira rejects an assignment or a status change, stop and report the message. If an automation has already made a change, do not repeat it.
"""
EXTRA = {
 "plan": ("Technical design of the feature", "- Always fill in the impact section on data, infrastructure, security and dependencies.\n- Draw diagrams with the draw.io MCP.\n- If data or infrastructure change, draft the Confluence page named in the configuration.\n"),
 "tasks": ("Task breakdown", "- Phase headings as `## Phase N: title` and tasks as `- [ ] T001 description`: `project.py` reads them.\n- Include tasks for tests and for updating the Confluence documentation.\n- When done, suggest `/project-analyze`, then `/project-push`.\n"),
 "analyze": ("Consistency between spec, plan and tasks", "- Read-only. Flag as CRITICAL every constitution violation and every requirement without a task.\n"),
 "implement": ("Implement the tasks, claiming and updating them in Jira as you work", "- Start only if `jira-mapping.json` exists; otherwise ask for `/project-push`.\n- Task branches and commits carry the Jira key.\n- Ask for approval before touching schema, IAM, security, infrastructure, secrets, dependencies, extensive refactoring or a PROD release.\n- When done, suggest `/project-check`.\n" + LIVE_JIRA),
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
