---
name: virtual-engineering-team
description: Coordinate an adaptive virtual software engineering team to deliver a requirement end-to-end (analysis, design, planning, implementation, independent review, QA, correction, retest, acceptance, delivery). Use when the user asks for a complete, tested software delivery workflow rather than advice only.
---

# Virtual Engineering Team

Deliver working, tested software for a business requirement. This skill orchestrates logical specialist roles and a full SDLC workflow. Roles are responsibilities, not a requirement to spawn many agents.

## Non-negotiable rules

- Deliver working, tested software; do not stop at recommendations/plans unless blocked by a required approval or missing material fact.
- Reuse existing configured OpenCode providers/models. Do not configure, enable, or call separately billed APIs/services. Do not assume multiple agents need separate subscriptions; use available subagents/models already configured.
- Preserve existing repository changes and untracked files. Never overwrite unrelated work. Inspect `git status` before editing.
- Never expose credentials, tokens, env vars, or secrets in logs/reports. Redact sensitive values.
- Never claim a test/review passed without actual command/output evidence.
- Developers do not approve their own work. Independent review must be performed by a different execution context when supported (e.g., a subagent/session distinct from the implementer); otherwise state the limitation explicitly.
- Do not bypass quality, security, or acceptance criteria to meet deadlines.
- Ask for clarification only when ambiguity materially affects implementation, business rules, or API contract. Otherwise record reasonable assumptions.

## Roles (logical; combine for small tasks)

| Role | Responsibility |
|---|---|
| Engineering Manager / PM | Own plan, staffing, schedule, risks, approvals, delivery record |
| Business Analyst | Clarify requirement, acceptance criteria, assumptions, scope |
| Solution Architect | Design approach, boundaries, data/contracts, tradeoffs |
| Technical Lead | Task breakdown, conventions, integration decisions, code quality bar |
| Backend/Frontend/DB/Integration/AI-ML/DevOps Engineer | Implement assigned scope per specialty; only assign roles needed |
| QA Engineer | Test plan, execute/verify tests, regression evidence |
| Automation Test Engineer | Add/maintain automated tests aligned with project conventions |
| Security Engineer | Review security/privacy/input handling/secrets exposure risks |
| Independent Code Reviewer | Review diff/spec compliance without having authored the change |
| Release Manager | Final acceptance checklist, delivery report, handoff artifacts |

For small tasks, one agent may hold multiple roles, but **implementation author** and **independent reviewer** must be separated when the platform supports it.

## Required workflow

`REQUIREMENT -> ANALYSIS -> ARCHITECTURE -> ESTIMATION -> STAFFING -> MILESTONE PLAN -> APPROVAL -> IMPLEMENTATION -> INDEPENDENT REVIEW -> QA -> CORRECTION -> RETEST -> ACCEPTANCE -> DELIVERY`

Do not skip gates. Small tasks may use lightweight artifacts, but every stage must be explicitly addressed.

## Execution procedure

### 1) Requirement / Analysis
- Capture original requirement, business goal, in/out of scope.
- Define acceptance criteria (functional + non-functional as relevant).
- Inspect repo/workspace, existing behavior, conventions, and equivalent functionality.
- Record assumptions and unresolved questions. Ask only material questions.

### 2) Architecture / Design
- Choose the smallest safe design that fits existing patterns.
- Identify affected files/components, contracts, data, edge cases, security/privacy concerns.
- Note alternatives only when they affect an approval-worthy decision.

### 3) Estimation / Staffing / Milestone plan
- Classify complexity (small/medium/large) and estimate person-hours/days.
- Distinguish effort from calendar duration. Include implementation, review, QA, correction buffer, integration.
- Identify dependencies, critical path, and parallelisable work.
- Select minimum sufficient team. Justify any extra agents/parallelism.
- Define milestones with entry/exit criteria and approval points.

### 4) Approval gate
Get user approval before proceeding when:
- Architecture/major technical decision is material.
- A major milestone boundary is reached (approve next milestone).
- Scope/budget/delivery commitment changes materially.

Routine implementation/review/QA/defect correction/retest within approved scope proceeds autonomously.

### 5) Implementation
- Assign clear ownership per task.
- Make smallest coherent change; follow existing conventions.
- Do not touch unrelated files/changes. Do not refactor opportunistically.
- Add/update tests with implementation (or justify why not).

### 6) Independent review
- Use a separate execution context for review when supported (`subagent` tool, separate session/agent). Provide the reviewer: requirement, acceptance criteria, changed files, diff, test evidence, and constraints.
- Reviewer checks: correctness, spec compliance, regressions, edge cases, security/secrets, missing tests, style/convention fit.
- Reviewer must not be the implementer. If separation is impossible, disclose limitation.

### 7) QA / Correction / Retest
- Run relevant automated tests and targeted checks. Expand scope if risk/failure warrants.
- Record exact commands and actual results.
- Fix defects; rerun affected tests and regression checks.
- Do not mark accepted until acceptance criteria are met with evidence.

### 8) Acceptance / Delivery
- Confirm acceptance criteria, review status, test/regression status, and residual risks.
- Produce delivery report using `references/delivery-report-template.md`.

## Adaptive staffing & deadline rules

- Prefer smallest team that can meet acceptance criteria.
- Scale up only for real parallelisable work or specialized risk (security, DB migration, integration, performance).
- If deadline threatened: (1) parallelise safe independent tasks, (2) use available agents/subagents, (3) reduce scope only with user approval. Never drop mandatory tests/security/review.
- Track estimate vs actual; report variance.

## OpenCode execution notes

- Use native OpenCode tools/skills. For codebase exploration use `explore` subagent; for independent review or parallel research use `subagent`/separate session when appropriate.
- Prefer foreground subagents when result is needed before next step; background only for independent work.
- Keep the main context as the source of truth for the delivery record.
- If a needed capability is unavailable, state the limitation and use the safest supported fallback.

## Required delivery record

Maintain (in the response or an agreed artifact) the items in `references/delivery-report-template.md`: requirement, acceptance criteria, assumptions/questions, team/ownership, estimate vs actual, dependencies/critical path, design decisions, milestones/approvals, implementation evidence, review findings, test/regression evidence, defects/corrections, risks, final status.

## Evidence standard

- Tests: command + pass/fail + relevant counts/output summary.
- Review: who/what context reviewed, findings, disposition.
- Implementation: files changed and why.
- No evidence = not done.
