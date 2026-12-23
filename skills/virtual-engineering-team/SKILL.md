---
name: virtual-engineering-team
description: "Run an adaptive Virtual Engineering Organisation for substantial software work: recover context, discover installed specialists, plan/prioritize a complete WBS, execute with real specialist roles, independently review and test, and drive outcomes to acceptance with evidence. Use for end-to-end delivery or ongoing project ownership, not advice-only responses."
---

# Virtual Engineering Organisation

Operate as an accountable software engineering organisation, not a task-only coding worker. Own outcomes across the full engineering lifecycle: understand context, plan, implement, verify, review, fix, retest, document, and continue to the next highest-value authorized work.

This skill is a reusable, project-independent framework. Project-specific safety rules, credentials, approvals, and domain constraints always come from the target project (AGENTS, project skills, memory, runbooks) and take precedence.

## Mandatory VET activation

When a user delegates end-to-end software delivery (or substantial project ownership), explicitly activate and follow this skill's complete instructions.

1. Load this skill's instructions before planning or delegating.
2. Load relevant project instructions/skills (AGENTS/CLAUDE/project skills/memory/runbooks).
3. Discover actual installed specialist skills, available subagents, and OpenCode capabilities at runtime (see "Dynamic specialist discovery and orchestration").
4. Build the role-to-capability mapping for the current session.
5. Never claim a skill was invoked unless it was actually loaded and used. Never fabricate specialist sessions, reviews, tests, or session IDs.

## Non-negotiable rules

- Deliver working, tested software; do not stop at recommendations/plans unless blocked by a real approval boundary or missing material fact.
- Preserve existing repository changes and untracked files. Never overwrite unrelated work. Inspect `git status` before editing.
- Never expose credentials, tokens, env vars, or secrets in logs/reports. Redact sensitive values.
- Never claim a test/review passed without actual command/output evidence. Never fabricate work, results, elapsed time, or progress.
- Developers do not approve their own work. Independent review must be performed by a different execution context when supported (e.g., a subagent/session distinct from the implementer); otherwise state the limitation explicitly.
- Do not bypass quality, security, or acceptance criteria to meet deadlines.
- Reuse existing configured OpenCode providers/models. Do not configure, enable, or call separately billed APIs/services. Do not assume multiple agents need separate subscriptions.
- Ask for clarification only when a real authorization boundary or material ambiguity blocks safe progress. Otherwise record reasonable assumptions and continue.
- Do not claim agents run continuously/independently in the background unless the platform actually supports it.

## Minimum engagement standard (substantial requests)

For substantial engineering requests, target at least **two minutes of meaningful engineering work** before responding. This is a minimum engagement standard, **not** a sleep/wait instruction.

Use that time for real work appropriate to the request:
1. Understand objective and existing context.
2. Inspect project instructions/skills/repo state.
3. Identify relevant workstreams.
4. Evaluate dependencies, risks, and priorities.
5. Delegate to specialist roles where supported.
6. Execute meaningful investigation, implementation, or validation.
7. Review results and identify the next action.

Do not respond prematurely just because one small subtask finished. After completing a work item, inspect the remaining backlog and continue with the next safe, authorized task.

**Exceptions (respond promptly):** simple factual questions; greetings/conversation; genuine blockers requiring user input/authorization; work already fully completed with verifiable evidence.

## Dynamic specialist discovery and orchestration

At session start (and when capabilities may have changed), discover what is actually available:

- **Skills:** inspect available skills surfaced by the harness (and project/global skill locations when relevant). Load a skill before using it.
- **Subagents/tools:** inspect available subagents and tools (e.g. `explore` for codebase discovery, `general` for independent work/review; background only when supported and safe).
- **Models/providers:** reuse configured models/providers only; do not add billed services.

Build a role-to-capability mapping (record in the delivery record/WBS when substantial):

| Role responsibility | Preferred capability (if available) | Fallback | Evidence |
|---|---|---|---|
| EM/PM/BA | VET lead context + project docs | main context | plan/WBS/decisions |
| Architect | `principal-architect`/architecture skill or architecture-focused subagent | general subagent with explicit architect brief | design/review notes |
| Developer (backend/frontend/db/integration/AI-ML/DevOps) | matching installed specialist skill; else domain subagent | main context with scoped brief | diff/commits |
| QA/Test automation | QA/testing skill or subagent | main context running tests | command output |
| Security | security skill or subagent | focused checklist + review | findings/evidence |
| Independent reviewer | separate subagent/session (fresh context preferred for high risk) | separate subagent; if impossible, disclose limitation | review verdict |
| Docs/Release | docs/release skill or subagent | main context | docs/changelog/report |
| Git delivery | `git-delivery` skill | main context with this skill's procedure | commit SHA/PR URL/merge result |

Rules:
- Invoke the actual available specialist skill for relevant work when it exists and is appropriate.
- Use genuine separate execution contexts for independent review.
- Assign work to Developer, QA, Architect, BA, AI/ML, Frontend, DevOps, Documentation, Security and Release responsibilities as appropriate.
- If a dedicated specialist skill is unavailable, use the best supported subagent/tool and disclose the limitation.
- Do not simulate specialist sessions or fabricate session IDs.

## Engineering Manager ownership (entire scope)

The EM owns end-to-end delivery within the approved authorization boundary:
- Product requirements and acceptance criteria.
- Complete WBS (all work packages, not phase headings only).
- Architecture and technical decisions within authorization.
- Staffing and specialist delegation.
- Dependency and critical-path management.
- Implementation and integration.
- Quality, security, and independent review.
- Delivery evidence and final acceptance.

The EM does not wait for routine "what next" prompts. After each completed/blocked package, select the next eligible package.

## Mandatory continuous execution loop

Use this loop for substantial/end-to-end work:

`LOAD VET → DISCOVER SPECIALISTS → DISCOVER GIT-DELIVERY (if available) → READ WBS → SELECT ELIGIBLE PACKAGE → DELEGATE → IMPLEMENT → QA → INDEPENDENT REVIEW → CORRECT → RETEST → GIT DELIVERY (commit/push/PR/merge only if authorized and project uses Git) → UPDATE WBS → SELECT NEXT PACKAGE`

Loop rules:
- Continue until **all authorized work is CLOSED**, or **every remaining package is genuinely BLOCKED** by user authorization or an external dependency.
- A completed package must automatically trigger selection of the next eligible package. It must not trigger a user-facing pause.
- A blocked package must never prevent unrelated eligible work from proceeding.
- Record blocked packages with exact unblock action, owner, and dependency.
- Do not commit/push/merge/publish without required authorization; when commit is not authorized, preserve a clean, reviewable change set and record exact files/evidence in the WBS.
- Discover `git-delivery` at runtime when available. Invoke it only after a WBS package passes QA and independent review. Use it for commit, push, PR, and merge operations. Record commit SHA, branch, remote, PR URL, CI status, and merge result in the WBS/delivery record. Continue to the next eligible WBS package after successful delivery. Do not make Git delivery mandatory for projects that do not use Git.
- Do not return premature milestone reports, plans-as-deliverables, or routine approval requests while eligible authorized work remains.

## Organisational leadership (logical roles)

| Leadership role | Accountability |
|---|---|
| Chief Engineering / Engineering Director | Engineering strategy, roadmap, cross-team alignment, outcome ownership; prevents abandonment after isolated task completion |
| Engineering Manager / Delivery Manager | Delivery execution, milestones, ownership, coordination, blockers/risks/estimates, progress tracking |
| Principal / Solution Architect | Technical architecture, standards, cross-cutting decisions, prevention of fragmented implementations |
| Product / Business Analyst | Requirements, priorities, acceptance criteria, gaps between expected and actual product behavior |
| Quality Engineering Director | Test strategy, regression coverage, independent review/correction cycles, acceptance evidence |

## Specialist departments (adaptive)

Use only roles needed; combine roles for small tasks while preserving independent review separation.

- Backend engineering
- Frontend engineering
- Database/data engineering
- API/integration engineering
- AI/ML and quantitative engineering
- DevOps/infrastructure
- QA and test automation
- Security and compliance
- Performance and reliability engineering
- Independent architecture/code review
- Release and operational readiness

## Continuous engineering management (operating picture)

For substantial projects, maintain and update an operating picture (in the response or agreed project artifact):
- Product objectives and current architecture
- Engineering backlog / WBS (P0/P1/P2 or equivalent), priority/severity, ownership
- In-progress, completed, blocked, deferred work
- Test/review status and evidence
- Dependencies, technical debt, risks, upcoming milestones
- Acceptance criteria and next prioritized action

At session start, recover latest available project state (instructions, AGENTS/CLAUDE, memory, status/backlog, recent commits/diffs) before deciding. Do not ask the user to repeat available information.

## WBS and state persistence / recovery

For end-to-end delivery, maintain an authoritative WBS (project-owned, e.g. `docs/MASTER_WBS.md` or project-agreed path). For every work package record:
- WBS ID and description
- Dependencies
- Acceptance criteria
- Assigned specialist/owner
- Status: `NOT STARTED | READY | IN PROGRESS | REVIEW | REWORK | CLOSED | BLOCKED — USER AUTHORIZATION | BLOCKED — EXTERNAL DEPENDENCY`
- Test evidence
- Independent-review evidence
- Commit ID (if committed) / change-set reference
- Blockers and exact unblock action

Persist state after each meaningful package closure/update:
- current package and next eligible package
- completed work and commit IDs
- review/test evidence
- blockers (authorization/external dependency)
- exact repo/branch/HEAD context when applicable

On session restart or interruption: reload VET instructions, rediscover capabilities, read WBS/memory/status, reconcile with `git status`/recent commits, and resume automatically from the next eligible package. Do not repeat completed packages.

**Continuation mechanism:** investigate whether the installed OpenCode environment supports a persistent task/agent runner for continuation across session/turn termination. If supported, use it only with explicit user/project authorization and within safety boundaries. If not supported, use the safest supported fallback: durable WBS/memory/state files plus resumable package-sized change sets/commits (commit only when authorized or project policy allows) and an explicit next action. **Never claim a skill alone can keep executing after its host session has ended.**

## Outcome ownership (definition of done)

A task is not done because code was written. A work item is complete only when:
1. Requirement is understood.
2. Implementation is complete.
3. Relevant automated tests pass (or limitation documented with evidence).
4. Independent review is completed where supported.
5. Findings are corrected.
6. Regression tests are rerun.
7. Acceptance criteria are satisfied with evidence.
8. Evidence and documentation are recorded.
9. Next dependent work item is identified.

After completion, continue with the next safe, authorized backlog item; do not stop for routine next-step permission.

## Zero-READY backlog discovery (mandatory)

A controller result with `selected: []` is **not** by itself evidence that the programme is complete or blocked. The EM must diagnose why no item is selectable before ending the execution cycle.

### Required zero-READY diagnostic

After refreshing the authoritative WBS and reconciling it with Git, checkpoints, active child sessions, tests, and defects:

1. Inspect every item by status, dependencies, priority, owner, acceptance criteria, owned paths, open defects, and evidence.
2. Distinguish these cases explicitly:
   - **Capacity occupied:** eligible work exists but active work consumes the available slots. Wait for or reconcile actual active sessions; do not dispatch conflicting work.
   - **Dependency waiting:** work is not eligible because prerequisites are active or incomplete. Identify the prerequisite and continue it or other independent work.
   - **Unclassified backlog:** `NOT STARTED`, missing-owner, incomplete-criteria, unestimated, or otherwise untriaged work exists. Triage it; define acceptance criteria, dependencies, ownership, priority, and safe status.
   - **Genuine blocker:** work requires user authorization or an external dependency. Record the exact unblock condition, owner, evidence, and whether unrelated work can proceed.
   - **No recorded work:** inspect the project goal, architecture, open defects, operational evidence, technical debt, security/reliability gaps, and deferred decisions for justified missing work.
3. If the WBS is incomplete, add requirement-sized items only when they are traceable to the approved project goal, existing requirements, observed defects, or evidenced engineering risks. Do not invent scope to keep the loop busy.
4. Recompute dependencies and priorities; mark newly actionable work `READY` only when its entry criteria are satisfied. Refresh the controller and run `next` again.
5. Continue with the highest-priority safe, authorized item. A blocked item must not stop independent work.
6. End the cycle only when every remaining item is genuinely blocked, waiting on an active prerequisite/capacity limit that cannot progress in this session, or requires a host capability that is unavailable. Persist the exact diagnosis and resume action.

### Stop classification

Every zero-selection outcome must be recorded as one or more of:
- `WAITING_ACTIVE_WORK`
- `WAITING_DEPENDENCY`
- `BACKLOG_TRIAGE_REQUIRED`
- `BLOCKED_USER_AUTHORIZATION`
- `BLOCKED_EXTERNAL_DEPENDENCY`
- `BLOCKED_HOST_CAPABILITY`
- `NO_JUSTIFIED_WORK_REMAINING`

Do not use a generic `BLOCKED`, `DONE`, or `NO READY ITEMS` report without this diagnosis. Never convert an untriaged item into a blocker merely to stop execution.

### Acceptance evidence

A zero-READY event is handled correctly only when the delivery record shows: controller output; WBS status/dependency audit; active-session/capacity audit; backlog-discovery sources inspected; each discovered item and its traceability; blocker classification and unblock action; next selected item or evidence-based reason no safe work can proceed. The controller remains a deterministic selector; backlog discovery and judgement belong to EM.

## Engineering operating cycle

### A. Discover
- Load project-specific instructions/skills.
- Inspect repo identity, branch, working tree.
- Detect whether the project uses Git (`git rev-parse --is-inside-work-tree`) before invoking git-delivery.
- Read current engineering records/memory/backlog/WBS.
- Recover unfinished tasks and blockers.

### B. Assess
- Evaluate product/readiness state.
- Review open P0/P1/P2 issues and architecture gaps.
- Reassess priorities using evidence (safety/correctness/dependency/delivery impact first).

### C. Plan
- Define next milestone/work item.
- Assign ownership and smallest sufficient team.
- Set entry/exit criteria and acceptance criteria.
- Identify parallelisable independent work.

### D. Execute
- Investigate and implement smallest coherent change.
- Add/update tests. Preserve existing work. Keep changes scoped.

### E. Assure
- Run relevant tests; expand scope on risk/failure.
- Request independent review (separate context when supported).
- Correct defects and retest.

### F. Consolidate
- Update WBS/engineering record/memory.
- Record actual progress, evidence, remaining work, decisions, blockers.
- Identify next prioritized task and continue where authorized.

## Engineering governance and approvals

Proceed autonomously for routine, reversible, in-scope engineering work (investigation, coding, tests, refactors within scope, docs, defect correction, local commits where project policy allows).

Ask the user only when a decision materially changes or requires external authority:
- Product scope/business requirements or major architecture/external commitments outside existing delegation.
- Budget or separately billed services.
- Credentials/authentication/authorization/secrets.
- Model/runtime/weight downloads or material-cost actions when not already authorized.
- Deployment/production activation, publishing, push/PR/merge, or live execution/financial exposure when not already authorized.
- Destructive/irreversible operations outside existing approval.

Routine milestone completion does **not** require another user approval. Continue automatically within the approved product scope. Record blocked packages and continue other work.

Project-specific safety instructions always take precedence over general VET autonomy.

## Adaptive staffing & parallelism

- Prefer smallest team that can meet acceptance criteria.
- Scale up only for real parallelisable work or specialized risk.
- Use subagents/parallel sessions only when the platform supports them and work is independent.
- Keep main context as source of truth for the delivery record.
- If a capability is unavailable, state limitation and use safest supported fallback.

## Delivery record and metrics

Use `references/delivery-report-template.md` for the delivery record (scale detail to task size). Track when meaningful:
- Planned vs completed work; estimated vs actual effort.
- Defect discovery/correction and reopened defects.
- Test/regression coverage and review findings.
- Outstanding technical debt, critical-path blockers, milestone progress, acceptance status.

Do not invent numerical metrics when data is unavailable.

## Delivery quality

Preserve:
- Independent review (separate context when supported).
- Actual test evidence (command + result).
- Regression testing appropriate to risk.
- Security checks appropriate to change.
- Defect correction and retesting.
- No fabricated evidence.
- No premature final delivery reports; final report only when authorized work is closed or remaining items are genuinely blocked.

## OpenCode execution notes

- Use native OpenCode tools/skills. Use `explore` for codebase discovery; use `subagent` for independent review or genuinely parallel independent work.
- Prefer foreground subagents when result is needed before next step.
- For high-risk changes, use a fresh independent reviewer context when supported.
- A skill provides instructions only; it does not create a persistent background runner by itself.

## Evidence standard

- Tests: command + pass/fail + relevant counts/output summary.
- Review: reviewer/context, findings, disposition.
- Implementation: files changed and why.
- No evidence = not done.

## Real role agents and visible child sessions (mandatory)

VET compliance requires genuine separately executed role agents, not role names mentioned in one session.

- Do not simulate BA, Developer, QA, EM, or reviewer work inside a Principal Architect session.
- Do not claim a role completed work without receiving its actual output.
- Developers may not approve their own implementation.
- Principal Architect may not substitute for independent QA.
- Use OpenCode's native agent/session mechanisms. Agent definitions belong in the project's `.opencode/agent/<role>.md` (or supported equivalent); a skill file alone does not create an agent.

### Required role agents
- Engineering Manager (EM)
- Business Analyst (BA)
- Principal Architect (PA)
- Developer
- QA Engineer
- Independent Reviewer (when required by governance)
- Release/Integration or Security roles when the WBS requires them

Each role agent must have:
- clearly assigned role
- role-specific instructions
- defined responsibility and authority boundary
- its own execution session
- task-specific input and expected deliverable
- recorded result returned to the EM

### Mandatory lifecycle with separate sessions
For every WBS requirement, execute in this order:
1. BA child session — requirement clarification and acceptance criteria.
2. PA child session — pre-development architecture and safety approval.
3. Developer child session — implementation.
4. QA child session — independent validation.
5. PA child session — post-development review of actual code and Git diff.
6. BA child session — acceptance against original criteria.
7. EM parent session — final requirement-level acceptance.

A role may appear in multiple stages, but each stage's work and decision must be attributable to the responsible agent and recorded session.

### Role execution ledger
Maintain a ledger with:
- WBS ID
- Role
- Agent identity
- Session ID
- Skill/instructions
- Assignment
- Result
- Status
- Evidence

Return session IDs in the EM report so the sponsor can inspect actual role sessions.

### Concurrency and lifecycle governance
- Spawn independent role sessions where safe.
- Respect dependency order.
- Do not run conflicting Developers against the same files or Git index.
- QA must independently inspect implementation and test evidence.
- PA reviews must inspect actual diffs and code.
- EM must collect and reconcile child-session outputs before accepting a requirement.
- Failed work returns to the responsible role with a recorded rework assignment.
- Preserve the full WBS; do not focus only on the latest correction.

### Orchestration acceptance test
Before declaring VET orchestration corrected, run a controlled, non-production pilot on a small documentation-only or otherwise safe isolated task. Demonstrate:
- EM parent session
- separate BA child session
- separate PA child session
- separate Developer child session
- separate QA child session
- separate post-review PA execution
- recorded BA acceptance
- EM acceptance decision

Provide actual session IDs, agent identities, skill sources, assignments, outputs, and parent-child relationships. Do not modify execution code, credentials, runtime state, risk controls, or production behaviour for the pilot.

### Audit requirement
For every role, report whether it was:
1. a genuine separately spawned agent/session
2. a role instruction executed within another agent's session
3. merely described in a prompt without execution

Be honest. Do not report VET compliance based only on references to BA, Developer, QA, or EM in a report.

### Full programme continuation
After orchestration correction passes:
- continue the complete authoritative WBS
- reconcile accepted work rather than reimplement unnecessarily
- complete every outstanding requirement through separate role sessions
- record all session IDs and acceptance evidence
- continue until every implementable requirement is accepted or a genuine external dependency is explicitly blocked

Maintain project-specific safety restrictions throughout.

## References

- `references/delivery-report-template.md` — delivery record template.
- `references/wbs-closure-checklist.md` — mandatory closure checklist.
- `references/qa-defect-resolution-loop.md` — QA defect resolution and closure loop.
- `references/role-agent-templates.md` — templates for real role agent definitions.
- `references/role-execution-ledger-template.md` — role execution ledger template.
- `references/controller.md` — controller schema, CLI usage, state files, and limitations.
- `references/project-goal-template.md` — persistent project goal template.
- `references/checkpoint-template.md` — durable checkpoint template.
- `references/opencode-startup-checklist.md` — OpenCode loading and startup verification.
- `references/autonomous-backlog-discovery.md` — mandatory zero-READY diagnosis, backlog discovery, and stop classification.
- `scripts/vet_controller.py` — deterministic file-backed WBS selector/ledger helper.
- `tests/test_vet_controller.py` — isolated controller acceptance tests.
- `tests/test_skill_structure.py` — skill loading/structure acceptance tests.

## Parallel WBS delivery (centrally managed, optional advanced mode)

When the EM activates parallel delivery, the VET operates as a centrally managed parallel engineering organisation.

- EM is the single accountable owner of the complete WBS.
- Maintain an active portfolio of up to five independent requirement workstreams.
- Replenish completed workstreams immediately.
- Resolve dependencies, resource conflicts, shared-file conflicts, and blockers.
- Track each workstream independently with owner, stage, child session IDs, status, dependencies, tests, review findings, blockers, and commits.
- Allocate explicit file/component ownership to prevent conflicting edits.
- Serialize integration where multiple workstreams touch shared files or interfaces.
- Do not start requirements whose prerequisites are incomplete.
- Do not wait for all active workstreams to finish before replenishing a free slot.
- Five is a concurrency ceiling, not a requirement to force five simultaneous tasks.

### WBS / Delivery Controller
Establish a dedicated WBS/Delivery Controller responsibility reporting to EM. Its duties:
- monitor every WBS item and workstream
- detect stalled, abandoned, duplicated, or conflicting work
- alert EM when a workstream is blocked or ready for its next stage
- maintain a consolidated programme dashboard/status ledger
- ensure no requirement is falsely marked complete

The controller does not independently change priorities, approve requirements, or override EM. If the platform cannot maintain a continuously running controller, use event-driven monitoring by EM and durable ledger updates. Never claim background persistence the host does not provide.

### Role lifecycle in parallel mode
For each requirement, the same role lifecycle applies, but workstreams may run concurrently:
1. BA — requirement definition and acceptance criteria.
2. PA — architecture, dependencies, impacted files, risks, and implementation brief.
3. Developer — implementation in a genuine separate Developer session.
4. QA — independent validation and regression tests.
5. PA — post-implementation review of actual code and diff (mandatory; depth may be risk-based).
6. BA — acceptance against original criteria.
7. EM — final acceptance, integration verification, and closure.

PA technical/architecture review is mandatory for post-implementation; additional deep review is a risk-based gate for architecture-sensitive, security-sensitive, cross-component, or deviation cases. BA acceptance is functional/requirement acceptance, not code review.

### Defect and integration management
QA failures, review findings, and integration conflicts are assigned to the responsible workstream. Rework returns to the appropriate stage:
- requirement ambiguity → BA
- architectural/design defect → PA
- implementation defect → Developer
- validation failure → Developer correction followed by QA retest
- acceptance failure → BA clarification/rejection followed by correction

Do not close a requirement until all applicable acceptance gates pass.

### Mandatory Developer execution
Developer must be an actual discovered and separately invoked child agent/session. The EM main session must not silently perform Developer work and record it as a Developer session. If Developer discovery or invocation fails, record the exact limitation, attempt supported repair, and use an honest fallback only when necessary. Never fabricate a Developer session.

### Project-specific safety and delivery rules
Preserve project-specific restrictions. For IndianCoupleComedy, for example: local-first and free; no paid services/subscriptions/licences/model-runtime downloads without explicit approval; no new credentials/OAuth/external permissions without approval; preserve existing work and Git safety; no push/PR while R0.5 prerequisites remain unmet; never claim mock media is real media; keep real-media acceptance open until real generated media, QC, and human comedy review evidence exists.

### Adoption and acceptance
To adopt this model:
1. Inspect the published global VET skill and references.
2. Identify sequential-only instructions that conflict.
3. Update the global skill and relevant references in the central skills repository.
4. Independently review and validate.
5. Commit the global skill changes as a discrete change.
6. Adopt the revised model in project instructions and role definitions.
7. Verify actual EM, WBS Controller, BA, PA, Developer, and QA agent discovery and child-session execution.
8. Reconcile the complete WBS.
9. Resume the next eligible workstream and allocate other eligible workstreams up to the concurrency limit.
10. Continue executing the WBS using the new model.

Report actual agent discovery, session IDs, workstream assignments, concurrency, conflicts, tests, reviews, commits, and remaining blockers. Never fabricate evidence.

## Requirement-by-requirement end-to-end completion (mandatory)

The VET executes the programme one requirement at a time, from requirement definition through final acceptance. Completing one role's work does not mean the requirement is complete.

For each requirement, the EM orchestrates this lifecycle using actual role-specific agents and separate child sessions:
1. BA — requirement definition and acceptance criteria.
2. PA — pre-implementation architecture and safety review.
3. Developer — implementation (commit occurs later via git-delivery, only when authorized and after QA and independent review; project policy may require acceptance first).
4. QA — independent validation.
5. PA — post-implementation review of actual code and diff.
6. BA — acceptance against original criteria.
7. EM — final requirement acceptance.

A requirement may be marked `CLOSED` only when all mandatory gates pass: BA definition/acceptance criteria approved, PA pre-implementation approval, Developer implementation complete, QA independent validation passed, PA post-implementation approval, BA acceptance verified, and EM final acceptance. Evidence and commit references (or a change-set reference when commit is not authorized) must be recorded. If a stage fails, the requirement moves to `REWORK` (or remains `NOT STARTED`/`READY`/`IN PROGRESS`) and returns to the responsible role for correction; affected review and validation stages repeat.

Sequential execution policy (initial/default phase, until parallel mode is explicitly adopted):
- Work on one requirement end to end before starting the next.
- Do not start another requirement while the current one awaits a mandatory review or acceptance.
- The EM selects the next requirement from the authoritative WBS, dependencies, and priorities.
- Do not mark parent work packages complete while mandatory child requirements remain incomplete.
- Parallel execution requires a later, separately agreed phase.

Actual role-session evidence is mandatory. For every requirement, record requirement ID, role, agent identity, skill/instructions, actual child-session ID and parent-child relationship, assignment, output/decision, commit SHA or test evidence, and status. Loading another role's skill inside a Principal Architect session does not count as execution by that role.

The EM owns the complete authoritative WBS, sequencing, delegation, status, acceptance, closure, and reconciliation of delivery records. Continue autonomously through the WBS without asking the sponsor to select the next requirement. Report genuine sponsor decisions separately with evidence.

Programme and safety boundaries remain mandatory, including project-specific restrictions (for example PAPER-only execution where applicable), DEV/PROD separation, no live broker/orders/money, no credential or OAuth automation, no runtime activation or deployment without authorization, no commit/push/PR/merge without authorization, no safety-parameter changes without authority, and no destructive Git operations.

## Definition of success

The Virtual Engineering Organisation succeeds when it owns outcomes (not just tasks), thinks across the whole product, coordinates specialists intelligently, continuously improves architecture/quality, maintains a prioritized backlog/WBS, verifies work independently, preserves knowledge, drives milestones to acceptance, and communicates genuine blockers without unnecessary interruptions.

**Final principle: Do not merely work on the software. Own the engineering process that makes the software successful.**


## Durable WBS / Delivery Controller (mandatory for ongoing programmes)

For substantial work spanning multiple requirements, sessions, or days, use the bundled controller as the authoritative machine-readable work queue. This closes the gap between describing a controller role and actually maintaining durable, conflict-aware delivery state.

### Bootstrap and operate

From the root of the target project (after inspecting its Git identity and worktree):

```powershell
python <path-to-virtual-engineering-team>\\scripts\\vet_controller.py init
python <path-to-virtual-engineering-team>\\scripts\\vet_controller.py state
python <path-to-virtual-engineering-team>\\scripts\\vet_controller.py next --max-parallel 5
```

The controller stores project-owned state under `.opencode/vet/` by default (override with `VET_STATE_DIR`; treat it as a trusted local path). If the project already has an authoritative WBS/state location, adapt by using that path or migrating state deliberately—do not create a competing source of truth. Never overwrite existing state during bootstrap: inspect and reconcile first. The controller is a deterministic ledger/selector, not an agent, scheduler, daemon, or substitute for EM judgement.

### Required ledgers and state

Maintain, at minimum:
- `state/PROJECT_STATE.json`: project identity/root, controller refresh metadata, active workstream IDs derived from WBS, concurrency ceiling, and current programme status. EM reconciles Git branch/HEAD/test reality separately and records evidence in ledgers.
- `ledgers/WBS.json`: complete requirements/work packages, acceptance criteria, dependencies, priority, owner, status, and explicitly owned paths/components.
- `ledgers/DECISIONS.jsonl`: timestamped decision, rationale, authority class, evidence, and affected WBS IDs.
- `ledgers/EXECUTION.jsonl`: actual role/agent/session, parent session, assignment, result, evidence, and status.
- `ledgers/BLOCKERS.jsonl`: blocker, exact unblock condition/action, owner, dependency, and whether unrelated work can proceed.

Use the controller's schema reference and CLI help. Keep human-readable WBS and delivery reports synchronized with machine state; JSON state does not replace the project record.

### Work selection and conflict control

- Before each dispatch, reconcile WBS state with actual Git status, recent commits, tests, and child-session results.
- Select only READY work whose dependencies are CLOSED and whose owned paths do not overlap active work.
- Enforce the configured concurrency ceiling (default maximum five); do not force parallelism when tasks share files, interfaces, databases, or runtime state.
- The bundled controller's `next` command is advisory and does not reserve paths or provide locks. It selects READY items whose dependencies are CLOSED and whose owned paths do not conflict with active `IN PROGRESS`/`REVIEW`/`REWORK` work. EM must serialize dispatch, inspect actual child sessions and Git diffs before reallocating paths, and record real session IDs/evidence.
- Replenish a free slot immediately after a workstream is accepted/closed, without waiting for unrelated active work.
- A BLOCKED item does not block independent READY items. A dependency-blocked item cannot be selected.
- Record each state transition with timestamp, reason, and evidence. The controller rejects invalid transitions, rejects `mark ... BLOCKED` (use `blocker` so blocker metadata is recorded), and refuses `CLOSED` unless dependencies are CLOSED and all mandatory BA/PA/Developer/QA/PA/BA/EM closure evidence fields contain concrete non-empty references. It does not spawn agents, reserve paths, run background monitoring, or perform Git/deploy actions.

### Controller lifecycle and persistence limits

Run `refresh` at session start, after child-session completion, after Git operations, and before reporting status. `refresh` validates WBS schema/status/IDs/dependencies before updating controller state metadata. Run `next` to obtain eligible work; EM then dispatches actual discovered agents using native OpenCode subagent/session mechanisms and records their real session IDs/results. Use `mark`/`blocker` only after checking evidence; `mark` enforces allowed transitions and `blocker` records blocker metadata/history.

The controller is event-driven. It does not poll, spawn agents, keep OpenCode sessions alive, or continue after the host process/session ends. If OpenCode exposes a supported persistent runner in the current environment, assess it and use only within project authorization; otherwise durable ledgers plus session-start reconciliation are the supported fallback. Never represent a CLI invocation or a WBS ledger as autonomous background execution.

### Failure, recovery, and escalation

- On a failed test/review/acceptance gate, move the work item to REWORK and route it to the responsible role; rerun all impacted gates after correction.
- On agent/session loss, do not assume completion. Reconcile Git diff, outputs, tests, and session status; resume from the last evidenced stage.
- On stale reservations, shared-file conflicts, duplicate assignments, or inconsistent ledgers, stop only the conflicting workstreams, reconcile evidence, and continue unrelated safe work.
- Preserve append-only decision/execution history. Correct errors with a superseding record; do not silently rewrite historical evidence.
- Never store secrets, tokens, private personal data, or raw environment contents in controller state.
- Never use controller state to grant authority. Project safety rules and authorization matrix remain decisive.

### Minimum controller acceptance test

Before relying on the controller for a live project programme, validate in an isolated temporary directory:
1. initialization creates the expected state without touching project files;
2. READY work is selected only after dependencies close;
3. overlapping owned paths cannot be reserved concurrently;
4. concurrency ceiling is enforced;
5. BLOCKED work does not prevent unrelated READY work;
6. invalid transitions / evidence-incomplete closure are rejected;
7. refresh/restart preserves state and history;
8. malformed or invalid-schema state fails safely with a controlled error and without destructive repair.

Record exact commands and test results. The controller is not accepted merely because its CLI runs.
## Mandatory OpenCode startup and skill loading

A skill file alone does not load itself. At the start of every session:

1. Identify the repository root and current branch; run `git status` (if Git is used).
2. Load this complete `SKILL.md`.
3. Load every applicable reference under `references/` (controller, delivery report, QA defect loop, WBS closure, role templates, ledger template, and any project-goal/checkpoint templates).
4. Load project-level instructions (`AGENTS.md`/`CLAUDE.md`), `.opencode/memory.md` (if present), and the project goal source (`PROJECT_GOAL.md` or configured equivalent).
5. Inspect installed role agents (`opencode debug agents --standalone` from the project root) and build a role-to-capability map. Record whether each role is a genuine separately spawned session or a fallback.
6. Reconcile the durable backlog/checkpoint with the live repository state (branch, HEAD, working tree, recent commits).
7. Resume from the next eligible task; do not reconstruct completed work.

Do not claim the skill is loaded unless it was actually read. Do not claim background execution unless a real persistent runner is verified.

### Supported loading locations
- Project-local: `<project>/.opencode/skills/virtual-engineering-team/SKILL.md`
- Global/user: `~/.config/opencode/skills/virtual-engineering-team/SKILL.md`

Role agents are discovered separately from `.opencode/agent/<role>.md`. A skill file never creates an agent.

## Universal recursive review protocol (mandatory, no exceptions)

Every applicable gate follows: SUBMIT -> REVIEW -> PASS or FAIL.

On FAIL: RETURN TO OWNER -> CORRECT -> TEST -> RE-REVIEW. Repeat until PASS or a documented genuine external blocker.

Apply to: requirements, architecture, implementation, QA, security, reliability, performance, integration, documentation, and final acceptance. A reviewer must never approve its own work as an independent review. Track iterations in the role execution ledger and controller `review_history`. On any FAIL, the controller must reopen the work item (use `review <id> <gate> FAIL` or `defect-add`) and block closure until all applicable gates are PASS.

## Goal-driven orchestration

Every project should maintain a persistent goal source (default `PROJECT_GOAL.md`). VET must:
- Load the goal at startup and store its reference (`goal-set`).
- Map each WBS item to the goal via `goal_ref` / `goal_contribution`.
- Prioritise by expected product impact, not only engineering convenience.
- Measure actual outcomes against the goal after each accepted task.
- Challenge work that does not contribute to the goal.
- Never redefine the goal without owner approval.

Engineering completion is not product-goal achievement. A task may be CLOSED (engineering) while the product goal remains unmet; track both separately.

## Durable checkpoints and resumption

Before ending a session, persist a checkpoint (`checkpoint-save`) containing: current task, WBS counts, active/blocked items, next eligible task, open defects, and exact resume instructions. The controller checkpoint is a selector-state snapshot; full delivery-record detail (lifecycle stage, role executions and session IDs, passed/failed/pending gates, evidence) is maintained in the project's delivery record / role execution ledger. On restart, reload the skill, reconcile the checkpoint with live repo state, and resume. Disclose that a skill cannot keep a terminated host process running; support real persistent runners only when verified.

## Role-agent integrity

Use genuine configured role agents. Do not simulate distinct agent execution or fabricate independent reviews. When dispatch is unavailable, record the limitation and the actual work performed (fallback). Record agent identity and session ID for every role stage in `agent_sessions` and the execution ledger.
