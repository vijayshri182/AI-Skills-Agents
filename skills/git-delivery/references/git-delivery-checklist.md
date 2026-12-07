# Git Delivery Checklist

Use for every commit/push/PR/merge delivery.

## Repository and branch
- [ ] Repository root verified.
- [ ] Current branch discovered.
- [ ] Remote and upstream discovered.

## Staging
- [ ] Only intended files are staged.
- [ ] No `git add .` or `git add -A` used.
- [ ] Secrets and generated artifacts excluded.
- [ ] `git diff --cached --name-status` reviewed.
- [ ] Unrelated work preserved.

## Commit
- [ ] Commit message describes the change.
- [ ] Commit SHA recorded.

## Push
- [ ] Push succeeded or blocker recorded.
- [ ] Upstream tracking confirmed.

## Pull request
- [ ] Existing PR discovered/updated or new PR created.
- [ ] PR URL and number recorded.
- [ ] Required checks status recorded.

## Merge
- [ ] Required reviews and checks passed.
- [ ] Merge method follows repository policy.
- [ ] Post-merge verification recorded.

## Evidence
- [ ] Test/review evidence recorded.
- [ ] Remaining risks/blockers recorded.