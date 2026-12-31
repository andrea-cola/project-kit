# Project Kit

Spec-driven development for Cursor: specifications are approved in Confluence, tracked in Jira and implemented with `/project-*` commands.

> **Status:** 0.8.0, early. Installation and the task parser have been tested locally. The plugin has not yet been imported into Cursor, and the commands have not been run against Confluence and Jira.

## How it works

1. Draft a specification page in Confluence. A person approves it.
2. Generate `spec.md`, the plan and the tasks from the approved page.
3. Push the tasks to Jira, then implement them. Each task is assigned to whoever starts it and Jira is updated at every step, so colleagues see what is taken. Check for drift at the end.

Every phase waits for a person. The agent never writes the approval line.

## Installation

Requirements: Cursor, the Atlassian MCP server (Confluence and Jira), the draw.io MCP server, `git`, `bash` and `python3`. The plugin does not configure the MCP servers.

Use **one** of the two methods, to avoid duplicate commands.

### Cursor team marketplace (organisations)

1. In the Cursor dashboard, under Plugins, an admin imports this repository as a team marketplace.
2. The admin sets `project-kit` to Default Off, Default On or Required.
3. In each repository, run `/project-init` once. Run it again after a plugin update to refresh the scripts and templates.

### uvx (single project)

With [uv](https://docs.astral.sh/uv/), from your project folder:

```bash
uvx --from git+https://github.com/andrea-cola/project-kit project-kit init
```

Then run `/project-init` in Cursor. To update, add `--refresh` after `uvx` and run it again. An existing `project-config.yml` is never overwritten.

### Configure

`/project-init` fills in `.project-kit/project-config.yml`; you can also edit it by hand:

| Setting | Meaning |
| --- | --- |
| `atlassian.cloud_id` | Your Atlassian site |
| `confluence.space_key` | Space for specifications |
| `confluence.constitution_page_ids` | Pages with the project principles |
| `confluence.specs_parent_page_id` | Parent of new specification pages |
| `confluence.approved_line` | Line that marks a page as approved (`Status: Approved`) |
| `confluence.data_model_page_id` | Data model page |
| `confluence.infrastructure_page_id` | Infrastructure page |
| `watched_paths` | Files whose changes require a documentation update |
| `jira.project_key` | Jira project (required) |

Then approve the constitution page, run `/project-constitution`, and commit `.project-kit/` (plus `.cursor/` if you used uvx).

## Migrating from Spec Kit

Run `/project-init`, then `/project-migrate`, on a branch. The first run publishes the constitution and the chosen specifications to Confluence as drafts. After approval, run it again: it creates or reuses the Epic, copies plan and tasks, and creates or links the Jira issues. Old files are not modified or deleted, and every write is previewed.

## Commands and Spec Kit mapping

Listed in the order of a normal feature. Compared with [Spec Kit](https://github.com/github/spec-kit) 1.5.1.

| Command | What it does | Spec Kit equivalent | Difference |
| --- | --- | --- | --- |
| `/project-init` | Sets up files, configuration and Confluence pages | `specify init` (CLI) | Runs inside Cursor |
| `/project-migrate` | Moves a Spec Kit project over, updating Confluence and Jira | None | New |
| `/project-constitution` | Merges the approved principle pages | `constitution` | Source is Confluence, not the repository |
| `/project-draft` | Creates or updates a specification page | None | New |
| `/project-spec` | Generates `spec.md` from an approved page and links the Epic | `specify` | Starts from an approved page, not a prompt |
| `/project-clarify` | Asks up to 5 questions | `clarify` | Answers go back to Confluence for re-approval |
| `/project-plan` | Designs the solution and states its impact | `plan` | Adds data, infrastructure, security and dependency impact |
| `/project-tasks` | Breaks the plan into phases and tasks | `tasks` | Adds test and documentation tasks |
| `/project-analyze` | Checks spec, plan and tasks, read-only | `analyze` | Project rules on top |
| `/project-push` | Creates Jira Stories and Subtasks, without duplicates | None | New |
| `/project-implement` | Claims each task in Jira, implements it with approval gates and closes it when tested and committed | `implement` | Requires the Jira mapping; updates assignee, status and dates in real time |
| `/project-check` | Finds drift between Confluence, repository and Jira | None | New |
| Not included | Compares code with spec and plan | `converge` | |
| Not included | Builds quality checklists | `checklist` | |

Upgrading from 0.7.0: `/project-sync` no longer exists, `/project-implement` does its work. Run `/project-init` again to refresh the scripts.

Jira mapping: feature = Epic, phase = Story, task = Subtask.

## Repository layout

```
.cursor-plugin/   Marketplace manifest
plugin/           The Cursor plugin: rules and skills (project-init carries scripts and templates)
src/              uvx installer
tools/            build.py: regenerates the parts derived from Spec Kit
```

## How to contribute

Contributions are welcome through fork and pull request; you do not need to be a collaborator. Read [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Parts derive from Spec Kit (MIT), see [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).
