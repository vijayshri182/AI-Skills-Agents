# VET Controller

This is a deterministic, standard-library-only WBS selector and decision-ledger helper. It is not an agent, scheduler, daemon, or background worker.

## Install/use

Run from the target project root after inspecting existing `.opencode/vet` state and project instructions. Set `VET_STATE_DIR` to `.opencode/vet`, then run `python <skill-root>/scripts/vet_controller.py init`. If state exists, init refuses to overwrite it. Reconcile manually before adoption. Populate `.opencode/vet/ledgers/WBS.json`, then run `refresh`, `state`, and `next --max-parallel 5`.

`next` is advisory and does not reserve paths or spawn agents. It reports a conflict-free, dependency-satisfied selection based on current WBS state. EM must serialize dispatch, inspect active child sessions and Git diffs, and record real assignments/evidence. Active work statuses (`IN PROGRESS`, `REVIEW`, `REWORK`) occupy capacity and owned paths for selection.

Do not mark work `CLOSED` until all seven evidence fields are populated in `closure_evidence` with concrete, non-empty references: `ba_definition`, `pa_pre_review`, `developer_result`, `qa_result`, `pa_post_review`, `ba_acceptance`, `em_acceptance`. Closure also requires dependencies to be `CLOSED` and a valid transition into `CLOSED` (for example `REVIEW -> CLOSED`). Use `blocker` for blocked work; `mark ... BLOCKED` is rejected so blocker metadata is recorded.

## WBS schema

    {"schema_version":1,"items":[{"id":"WBS-001","title":"Requirement-sized deliverable","priority":"P0","status":"READY","dependencies":[],"acceptance_criteria":["Observable criterion"],"owner":"EM","owned_paths":["src/component.py"],"closure_evidence":{}}]}

Statuses: `NOT STARTED`, `READY`, `IN PROGRESS`, `REVIEW`, `REWORK`, `CLOSED`, `BLOCKED`. Only CLOSED dependencies satisfy downstream eligibility. A blocked item does not prevent independent READY items from being selected. `--max-parallel` is capped at five.

## State files

- `state/PROJECT_STATE.json` — project root and last refresh.
- `ledgers/WBS.json` — current work queue and acceptance evidence.
- `ledgers/DECISIONS.jsonl` — append-only status/decision events.
- `ledgers/BLOCKERS.jsonl` — blocker and unblock details.
- `ledgers/EXECUTION.jsonl` — reserved for actual agent/session execution records; EM appends only verified results.

Never store credentials, environment contents, or personal secrets. Back up state using project policy; do not commit sensitive runtime state.

## Limitations

- No background polling, process persistence, automatic agent dispatch, or automatic path reservation. (A local file lock serializes concurrent CLI access to state; it is not a distributed lock or background scheduler.)
- No Git operations, deployment, credentials, broker interaction, or authority decisions.
- OpenCode native agent sessions perform the work; EM remains accountable.
- State corruption is a hard error; inspect and recover from version control/backup rather than deleting or silently resetting it.

## Tests

Run `python -m unittest discover -s tests -v` from this directory.


## Universal recursive review and goal commands (added)

- `review <id> <gate> <PASS|FAIL|BLOCKED> --evidence ... --reviewer ... [--iteration N]`: record a review outcome for a closure gate. On FAIL, the item is reopened to REWORK. Iterations are tracked in `review_history`.
- `defect-add <id> --description ... --owner ... --gate <gate> [--defect-id ID]`: record an open defect. Reopens CLOSED items to REWORK. Open defects block closure.
- `defect-close <id> <defect_id> --evidence ...`: close a defect with evidence.
- `reopen <id> --to <status> --reason ...`: explicitly reopen an item with an audited reason.
- `agent <id> --role ... --agent-identity ... --session-id ... [--assignment ...] [--result ...]`: record genuine role-agent execution evidence.
- `goal-set [--file PATH | --text TEXT]`: store the project goal reference in state.
- `goal-show`: display the stored project goal.
- `checkpoint-save` / `checkpoint-show`: persist and display a durable checkpoint.

### Gate status values
`gate_status` per item maps each closure gate to one of `PASS`, `FAIL`, `BLOCKED`, `PENDING`, `N/A`. `N/A` requires a reason in `closure_evidence`. Only applicable gates must be `PASS` for closure; omitted/inapplicable gates must be `N/A` with a documented reason.

### Closure invariants
Closure is refused when: any applicable gate is not `PASS`; any defect is `OPEN`; any dependency is not `CLOSED`; or required evidence is missing. Failed gates reopen work automatically.


## Zero-READY interpretation (mandatory EM procedure)

An empty `next` selection is a selector result, not a project-completion decision. EM must apply the zero-READY backlog-discovery procedure in `../SKILL.md` and `autonomous-backlog-discovery.md`:

- Audit statuses, dependencies, active sessions/capacity, owners, acceptance criteria, owned paths, and open defects.
- Distinguish active-capacity waits, dependency waits, untriaged work, genuine authorization/external blockers, host limitations, and genuinely exhausted justified scope.
- Discover additional work only when traceable to the approved project goal, existing requirements, observed defects, or evidenced engineering risks.
- Do not force READY status, invent scope, or label untriaged work BLOCKED.
- Refresh and rerun `next` after legitimate WBS triage.
- Record the diagnosis, evidence, exact unblock/resume action, and whether independent work can proceed.

The controller intentionally does not perform this discovery or make authority decisions. It must remain deterministic and advisory.
