# OpenCode startup checklist (VET)

1. Identify repository root and branch; run `git status` if Git is used.
2. Load complete `SKILL.md` and all applicable references.
3. Load project instructions (`AGENTS.md`/`CLAUDE.md`), `.opencode/memory.md`, and the goal source (`PROJECT_GOAL.md` or configured equivalent).
4. Verify role agents: `opencode debug agents --standalone` from the project root. Confirm BA, PA, Developer, QA, EM, Independent Reviewer (and WBS controller if used).
5. Reconcile backlog/checkpoint with live repo state.
6. Resume from the next eligible task.

### Registration
- Project-local skill: `<project>/.opencode/skills/virtual-engineering-team/SKILL.md`
- Global skill: `~/.config/opencode/skills/virtual-engineering-team/SKILL.md`
- Role agents: `<project>/.opencode/agent/<role>.md`

A skill file alone does not create an agent, and mentioning the skill name does not load it. Verify loading by reading the file and running the controller tests.
