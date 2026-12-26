# [PROJECT NAME] Constitution

## Core Principles

### I. Confluence is the source of truth
`spec.md` is generated from the approved Confluence page and is never edited by hand.

### II. Human approval between phases
The agent does not move to the next phase on its own.

### III. Approval required
Schema and migrations, IAM and security, infrastructure and secrets, dependencies, extensive refactoring, PROD releases.

### IV. Traceability
The Epic key names the feature branch and folder; commits carry the Jira task key.

### V. Documentation in the same change
Data model and infrastructure changes update the related Confluence pages (IDs in project-config.yml).

### VI. Quality gate
Tests pass, no blocking vulnerabilities, review by a person.

## Governance

Changes to this constitution require an architecture decision.

**Version**: 1.0.0 | **Ratified**: [DATE] | **Last Amended**: [DATE]
