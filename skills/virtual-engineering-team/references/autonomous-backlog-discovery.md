# Autonomous backlog discovery and zero-READY recovery

## Purpose

The WBS controller selects work already represented in the backlog. It does not discover missing requirements, infer project goals, triage unclassified items, or decide whether the programme is complete. Engineering Manager (EM) owns those decisions.

## Mandatory trigger

Whenever the controller returns an empty selection, or the WBS reports zero READY items, run this protocol before ending the session.

## Diagnostic sequence

1. Refresh and validate the WBS; reconcile it with Git status, recent commits, checkpoints, active child sessions, defects, tests, and review results.
2. Audit all statuses and dependencies. Identify active work, occupied concurrency slots, path conflicts, incomplete prerequisites, untriaged NOT STARTED items, missing owners/acceptance criteria, and open defects.
3. Inspect the approved project goal and evidence sources: architecture, requirements, production/operational observations, test gaps, security/reliability findings, technical debt, and deferred decisions.
4. Create new WBS items only when justified by an approved goal, existing requirement, observed defect, or evidenced engineering risk. Define observable acceptance criteria, dependencies, priority, owner, and owned paths.
5. Keep external authorization and dependency blockers distinct from host execution limitations and ordinary untriaged work.
6. Mark READY only when entry criteria and dependencies are satisfied. Never force READY to make the controller select something.
7. Refresh and run the selector again. Continue with the highest-priority safe work; blocked items do not stop independent work.
8. If no justified safe work can proceed, save a checkpoint with the diagnosis, inspected evidence, blocker owner/unblock action, active-session status, and exact resume instruction.

## Required stop classifications

Use one or more exact classifications:

- `WAITING_ACTIVE_WORK`
- `WAITING_DEPENDENCY`
- `BACKLOG_TRIAGE_REQUIRED`
- `BLOCKED_USER_AUTHORIZATION`
- `BLOCKED_EXTERNAL_DEPENDENCY`
- `BLOCKED_HOST_CAPABILITY`
- `NO_JUSTIFIED_WORK_REMAINING`

A generic "zero READY", "blocked", or "done" message is insufficient.

## Evidence record

Record:
- empty controller selection and refresh timestamp
- WBS status/dependency audit
- active child-session and capacity/path-conflict audit
- project-goal and backlog-discovery sources inspected
- new WBS items and traceability rationale, if any
- blocker classification, owner, exact unblock action, and independent work availability
- next selected item, or evidence-based reason no safe work can proceed

## Important limitation

This protocol does not make OpenCode persistent. The controller is not a scheduler or daemon. If the host session terminates, save a durable checkpoint and resume in a new session. Never claim background continuation unless a persistent runner is verified.
