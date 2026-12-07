# Recovery Playbook

## Secret accidentally staged
1. `git restore --staged <path>` or `git reset -q HEAD -- <path>`
2. Verify with `git diff --cached --name-status`.
3. Report the incident and required follow-up.

## Authentication failure
1. Run `gh auth status` or equivalent.
2. Report exact blocker and required authorization.
3. Do not invent credentials.

## Merge conflict
1. Run `git status`.
2. Inspect conflicting files.
3. Resolve only intended changes.
4. Re-run tests.
5. Commit merge only if authorized.

## Non-destructive fallback when a push is rejected
- Stop and report the exact rejection.
- Inspect `git status`, branch, upstream, and remote.
- Create a new branch or PR if appropriate and authorized.
- Do not force-push or rewrite published history.

## Unsafe recovery prohibited
- Do not use `git reset --hard`.
- Do not use `git clean`.
- Do not force-push.
- Do not rewrite published history.