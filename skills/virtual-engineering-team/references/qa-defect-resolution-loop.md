# QA Defect Resolution and Feature Closure Loop (Mandatory Reference)

This reference details the mandatory loop summarised in `SKILL.md`. It applies to every feature, WBS package, integration, and release candidate.

## Loop steps

1. Developer implements against explicit acceptance criteria.
2. QA independently executes applicable functional, negative, boundary, integration, and regression tests (developer self-testing is not independent QA).
3. Every valid defect is recorded with severity, owner, reproduction steps, expected vs actual behaviour, evidence, and status.
4. EM routes each defect to the responsible specialist.
5. Developer investigates root cause, implements the fix, and adds regression coverage (developer self-testing is not independent QA).
6. QA reruns the original failing test and relevant regression tests.
7. Independent Reviewer reviews the fix and checks for side effects.
8. If any valid defect remains or any mandatory test fails, reopen the package and repeat.
9. Only when all mandatory acceptance criteria pass, defects are verified closed, independent review accepts the result, and closure evidence is recorded may EM mark the package CLOSED.

## Defect status lifecycle

| Status | Meaning |
|---|---|
| `OPEN` | Defect recorded, not yet assigned/fixed. |
| `IN_PROGRESS` | Owner actively investigating/fixing. |
| `FIXED_PENDING_QA` | Developer claims fix; awaiting independent QA verification. A claim is not evidence. |
| `REOPENED` | Previously fixed/closed defect failed retest or review; back in cycle. |
| `VERIFIED_CLOSED` | Independent QA + independent review confirm closure with evidence. |
| `BLOCKED` | Cannot progress due to external/authorization dependency. Not CLOSED. |

## Defect record template

| Field | Value |
|---|---|
| Defect ID | |
| Package / feature | |
| Traced acceptance criterion | |
| Severity | |
| Owner | |
| Status | OPEN / IN_PROGRESS / FIXED_PENDING_QA / REOPENED / VERIFIED_CLOSED / BLOCKED |
| Reproduction steps | |
| Expected behaviour | |
| Actual behaviour | |
| Evidence | |
| Fix commit SHA | |
| Regression test added | |
| QA retest result | |
| Reviewer session ID | |
| Closure evidence | |

## Mandatory rules

- Developer self-testing is not independent QA.
- A developer's claim that a defect is fixed is not closure evidence.
- Never weaken, delete, skip, or suppress a valid failing test merely to achieve a green result.
- Do not classify an unverified defect as fixed.
- `BLOCKED` is not `CLOSED`. Continue unrelated eligible packages.
- Maintain defect-to-acceptance-criteria traceability.
- Record test commands, results, commit SHA, reviewer session ID, and closure evidence.
- Rerun impacted regression suites after fixes.
- If the same diagnostic approach is not converging, escalate to EM and Principal Architect, revise the diagnosis and plan, and continue where authorized. Never spin indefinitely or silently abandon the defect.
- The EM owns the loop until closure; it must not return unresolved routine defects to the user for permission.

## Premature-closure prevention

A package may be marked CLOSED only if all of the following hold:

- Every mandatory acceptance criterion has passing evidence.
- No defect remains unless its status is `VERIFIED_CLOSED` (i.e., none in `OPEN`, `IN_PROGRESS`, `FIXED_PENDING_QA`, `REOPENED`, `BLOCKED`, or with missing/unknown status).
- The original failing test(s) and relevant regression suites pass after the fix.
- Independent review has accepted the fix and checked side effects.
- Closure evidence (test commands/results, commit SHA, reviewer session ID) is recorded.

Any single missing item blocks closure.
