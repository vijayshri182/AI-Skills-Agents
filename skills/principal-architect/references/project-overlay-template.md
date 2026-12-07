# Project Overlay Template (Principal Architect)

Use this as a project-local overlay when consuming the central `principal-architect` skill. Keep project-specific safety/authorization rules in the target project; do not add them as universal rules in the central skill.

## Suggested project-local file
`.opencode/skills/principal-architect-project/SKILL.md` (or project-named variant)

## Template

```md
---
name: principal-architect-project
description: Project-specific Principal Architect overlay for <PROJECT>. Use with the central principal-architect workflow; applies <PROJECT> safety boundaries and delivery constraints.
---

# Principal Architect Overlay — <PROJECT>

Use the central `principal-architect` workflow. Apply the following project-specific invariants and authorization rules.

## Project safety boundaries (project-specific)
- <PAPER/LIVE or environment boundary>
- <Secrets/credentials policy>
- <Deployment/runner/scheduler/production constraints>
- <Data integrity / approvals / external-action gates>
- <Repo separation rules>

## Project context sources
- Instructions: <AGENTS.md / CLAUDE.md / other>
- Memory/handoff: <path>
- CI/verification commands: <commands>
- Protected paths/components: <paths>

## Project authorization defaults
- Investigation/validation: <authorized by default? conditions>
- Implementation: <authorized by default? conditions>
- Commit: <requires explicit authorization?>
- Push/deploy/operational actions: <requires explicit authorization?>
```

## Rules
- Project-specific safeguards take precedence over generic workflow convenience.
- Do not copy secrets, credentials, or project memory into the central repository.
- Keep the overlay small: only project invariants, context locations, and authorization defaults.