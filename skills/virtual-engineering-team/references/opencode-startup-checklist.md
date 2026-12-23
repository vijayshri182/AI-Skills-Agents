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


## Zero-READY recovery (required)

If controller `next` returns no selected work:

1. Do not stop or report project completion yet.
2. Audit all WBS statuses, dependencies, active sessions, concurrency/path conflicts, missing owners/criteria, and open defects.
3. Inspect the approved project goal, architecture, defect ledger, test/operational evidence, technical debt, security/reliability gaps, and deferred decisions for justified untracked work.
4. Add only traceable, requirement-sized work; define acceptance criteria, dependencies, priority, owner, and owned paths.
5. Classify waits/blockers precisely and continue unrelated safe work.
6. Refresh and rerun the controller. Persist either the next eligible task or evidence that no justified safe work can proceed.

See `autonomous-backlog-discovery.md`. A zero-item selection is not a background-runner failure and is not proof of completion.
