# AI-Skills-Agents

Central source of truth for reusable OpenCode skills, agent workflows, and shared instructions.

This repository holds reusable skills that can be consumed by multiple project repositories (for example F&O, AI Career Agent, and future projects). Project-specific safety rules, secrets, memory, and application code stay in their respective project repositories.

## Repository structure

```text
AI-Skills-Agents/
  README.md
  ARCHITECTURE_SKILLS_DISCOVERY.md
  GIT_COMMIT_PUSH_GUIDE.md
  skills/
    <skill-id>/
      SKILL.md                 # required: OpenCode-compatible skill definition
      references/              # optional: templates/examples
      scripts/                 # optional: helper scripts
```

Current skills:
- `skills/principal-architect/` — reusable Principal Architect + autonomous engineering workflow (review/decide/execute/validate/handoff) with project-overlay guidance.
- `skills/resume-tailor/` — format-preserving DOCX resume tailoring workflow.
- `skills/virtual-engineering-team/` — adaptive Virtual Engineering Organisation workflow for outcome-owned delivery (context recovery, planning, specialist execution, independent review, QA, correction, retest, acceptance, continuity).
- `skills/git-delivery/` — reusable safe Git delivery workflow (repository discovery, safe staging, secret exclusion, commits, push/upstream tracking, PR creation/update, checks, safe merge, verification, recovery).

## Skill format (OpenCode-compatible)

Each skill lives in `skills/<skill-id>/` and must include `SKILL.md` with YAML frontmatter:

```md
---
name: <skill-id>
description: <when to use this skill>
---

# <Skill title>
...
```

Use the directory name as the skill id. Keep skills self-contained; put optional templates under `references/` and deterministic helpers under `scripts/`.

## Install / consume in a project

OpenCode discovers project-local skills from `.opencode/skills/<skill-id>/SKILL.md`.

### Option A — copy (simple)

```powershell
# from the target project repo
New-Item -ItemType Directory -Force -Path .opencode/skills/principal-architect | Out-Null
Copy-Item <path-to-AI-Skills-Agents>\skills\principal-architect\SKILL.md .opencode/skills/principal-architect\SKILL.md -Force
# copy references/ if needed
```

### Option B — vendor a pinned snapshot (recommended for reproducibility)

Copy the skill into the project and record the source commit SHA in the project handoff/memory (or commit message) so updates are auditable.

```powershell
cd C:\Vijay_GitHub\AI-Skills-Agents
git rev-parse HEAD
```

### Option C — Git submodule (centralized updates)

Use a submodule when you want explicit version pinning and controlled updates. Mount/copy the needed `skills/<skill-id>/` into the project's `.opencode/skills/<skill-id>/` as part of project setup.

## Using a skill

1. Start a new OpenCode session in the target project.
2. Ask OpenCode to use the skill by name, e.g. `Use the principal-architect skill...`
3. Provide the task/context. For `principal-architect`, the skill will assess evidence, decide the next task, and produce a copy-ready next-session handoff.

## Customizing for a project (required for safety)

Keep reusable workflow in this central repo. Keep project-specific policies in the target project.

- Do not add project secrets, credentials, `.env` values, DPAPI material, or private memory to this repo.
- Do not turn project-specific safety rules (e.g., trading live-order gates, deployment/runbook constraints) into universal central policy.
- Add a small project-local overlay skill/instructions for project-specific invariants and authorization defaults. See `skills/principal-architect/references/project-overlay-template.md`.

Example (F&O project): keep F&O PAPER-only/live-gating/DPAPI/runner-scheduler boundaries in the F&O repo's project skill/instructions; consume the central `principal-architect` workflow for review/decision/handoff behavior.

## Contribution

1. Create a branch or work on `main` only when explicitly authorized.
2. Add/update a skill under `skills/<skill-id>/`.
3. Keep changes scoped: skill definition + references/scripts + README/docs as needed.
4. Validate:
   - `SKILL.md` has `name` and `description` frontmatter.
   - Paths/examples are correct.
   - No secrets, credentials, or project-private data.
5. Commit with a clear message and include only intended files.

## Versioning

- Git commit SHAs are the source of truth for skill versions.
- Consumers should pin the copied/vendored skill to a central-repo commit SHA.
- Update by copying a newer reviewed commit and recording the new SHA.
- Breaking behavior changes should be called out in the commit message and README skill notes.

## Safety

- Treat shared skills as workflow guidance, not authorization to bypass project controls.
- Project-specific safeguards take precedence over shared skills.
- Require explicit human authorization for destructive or externally consequential actions.