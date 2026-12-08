# WBS Closure Checklist (Mandatory)

Use this checklist before marking any feature, WBS package, integration, or release candidate CLOSED. A package may be marked CLOSED only when every item below is satisfied with evidence. Any single missing item blocks closure.

## Package identity
- [ ] Package ID / name:
- [ ] Owner (EM):
- [ ] Acceptance criteria reference (link/doc):

## Implementation
- [ ] Implementation complete against explicit acceptance criteria.
- [ ] Files changed recorded.
- [ ] Commit SHA recorded:

## Independent QA
- [ ] Independent QA context (distinct from developer) identified:
- [ ] Functional tests executed and passed.
- [ ] Negative tests executed and passed.
- [ ] Boundary tests executed and passed.
- [ ] Integration tests executed and passed.
- [ ] Regression tests executed and passed.
- [ ] Original failing test(s) rerun and passed after fix.
- [ ] Test commands and results recorded.

## Defects
- [ ] Defect log maintained (see delivery report template section).
- [ ] Each defect has severity, owner, reproduction steps, expected vs actual, evidence, status.
- [ ] Defect-to-acceptance-criteria traceability maintained.
- [ ] No defect remains unless its status is `VERIFIED_CLOSED` (i.e., none in `OPEN`, `IN_PROGRESS`, `FIXED_PENDING_QA`, `REOPENED`, `BLOCKED`, or with missing/unknown status).
- [ ] All defects `VERIFIED_CLOSED` with evidence (independent QA + independent review).
- [ ] No valid failing test weakened, deleted, skipped, or suppressed.

## Independent review
- [ ] Independent reviewer context (distinct from developer and QA where supported):
- [ ] Reviewer session ID recorded:
- [ ] Fix reviewed; side effects checked.
- [ ] Review result: accepted.

## Closure evidence bundle
- [ ] Test commands + results recorded.
- [ ] Commit SHA recorded.
- [ ] Reviewer session ID recorded.
- [ ] Closure evidence recorded in delivery record.

## Final
- [ ] All mandatory acceptance criteria pass with evidence.
- [ ] EM marks package CLOSED (only after all above).
- [ ] Next dependent work item identified.

## BLOCKED handling
- If package is `BLOCKED`, it is not `CLOSED`. Record blocker, owner, and unblock condition; continue unrelated eligible packages.

## Process ownership & escalation
- EM owns the closure loop until closure; do not return unresolved routine defects to the user for permission.
- If the same diagnostic approach is not converging, escalate to EM and Principal Architect, revise diagnosis and plan, and continue where authorized. Never spin indefinitely or silently abandon the defect.
