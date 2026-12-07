---
name: git-delivery
description: "Reusable, safe Git delivery workflow for completed work: discover repository boundaries, stage only intended files, exclude secrets and generated artifacts, create commits, push with upstream tracking, create or update pull requests, validate checks, merge safely, verify delivery, and recover from common Git failures. Use when committing, pushing, opening/updating/merging PRs, or delivering verified changes through Git. Supports projects with or without VET."
---

# Git Delivery

Use this skill to deliver completed, verified work through Git without losing unrelated changes or exposing secrets. It is a reusable workflow skill, not a project-specific policy. Project safety rules, authorization gates, branch protections, and repository ownership rules always take precedence.

## When to use

- A WBS package or task has passed implementation, tests, independent review, and acceptance criteria.
- The user asks to commit, push, open/update a PR, merge, or verify delivery.
- A project needs a consistent, auditable Git delivery process.
- Recovery from staging, commit, push, PR, or merge problems is required.

Do not use this skill to bypass repository protections, force-push, rewrite published history, create repositories, or change repository ownership.

## Non-negotiable rules

- Inspect repository state before acting.
- Never stage everything blindly.
- Exclude secrets, credentials, environment files, tokens, and generated artifacts.
- Preserve unrelated staged, unstaged, and untracked work.
- Never use `git reset --hard`, `git clean`, or force-push as routine recovery.
- Never rewrite published history.
- Do not create a remote repository or change repository ownership without explicit authorization.
- Verify every commit, push, PR, and merge using actual command results.
- Treat authentication failure as a blocker. Do not seek, invent, or expose credentials.
- Record evidence for every delivery operation.

## 1. Repository discovery and boundary verification

Run these first, in the intended repository directory:

```sh
git rev-parse --show-toplevel
git branch --show-current
git remote -v
git status --short --branch
git rev-parse --is-inside-work-tree
```

Rules:

- The top-level path must be the intended repository, not a parent or unrelated repository.
- If the current directory is not inside the intended repository, stop and report the mismatch.
- Record the repository root, current branch, remote names/URLs, and working-tree state.
- If the working tree is not clean, identify whether the changes are intended, unrelated, or unknown before staging.

## 2. Git identity, branch, and remote discovery

Discover configuration dynamically; do not hardcode usernames, emails, SSH paths, branch names, or remotes.

```sh
git config user.name
git config user.email
git branch --show-current
git branch -vv
git remote -v
```

After discovering the remote name, inspect its default branch if needed:

```sh
git symbolic-ref refs/remotes/<remote>/HEAD 2>/dev/null || true
```

Rules:

- If identity is missing, report it as a blocker rather than silently configuring a global identity.
- Confirm the target branch and upstream tracking before pushing.
- Confirm the remote URL style (SSH or HTTPS) and access method.
- Never assume `main`, `master`, or `origin` unless discovered.

## 3. Safe staging and secret/generated-file exclusion

Stage only intended files by explicit path. Never use `git add .` or `git add -A` as a routine shortcut.

```sh
git status --short
git diff --stat
git add <path-1> <path-2> ...
git diff --cached --stat
git diff --cached --name-status
```

Before staging, check likely exclusions:

```sh
git check-ignore credentials.json token.json .env .env.* *.pem output/* 2>/dev/null || true
```

In PowerShell, use `2>$null` instead of `2>/dev/null`.

Always exclude from commits:

- `credentials.json`, `token.json`, `.env`, `.env.*`, `*.pem`
- API keys, OAuth tokens, private keys, certificates
- Generated output artifacts (for example files under `output/` or project-defined build directories)
- `__pycache__/`, `.pytest_cache/`, `.venv/`, build artifacts, dependency caches
- Any file matched by project `.gitignore` or project-specific secret rules

Rules:

- Preserve unrelated staged, unstaged, and untracked work.
- If an intended file is ignored, report it and ask for project-specific guidance rather than forcing it.
- If a secret or generated artifact is already staged, unstage it with `git restore --staged <path>` or `git reset -q HEAD -- <path>` (index only), then report the incident.
- Use project-specific ignore rules when available.

## 4. Diff inspection and commit creation

Inspect the staged diff before committing:

```sh
git diff --cached
git diff --cached --stat
git diff --cached --name-status
```

Commit with a clear conventional message:

```sh
git commit -m "type: short summary"
```

Common prefixes: `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`.

Rules:

- A commit message must describe the actual change.
- Do not commit partial or unexplained changes.
- If the commit fails due to hooks, inspect the hook output, fix the issue, and retry only the intended commit.
- If authorship is wrong on an unpushed commit, use `git commit --amend --reset-author --no-edit` only when authorized and only before push.

## 5. Push and upstream tracking

Discover the current branch and upstream before pushing:

```sh
git branch --show-current
git branch -vv
git remote -v
```

Push with upstream tracking using the discovered remote and branch:

```sh
git push -u <remote> <branch>
```

For fully non-interactive SSH pushes:

```powershell
$env:GIT_SSH_COMMAND = "ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new"
git push -u <remote> <branch>
```

```sh
GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new" git push -u <remote> <branch>
```

Use `origin` only after it has been discovered as the intended remote.

Rules:

- Use the discovered branch and remote names.
- If a push hangs on an HTTPS credential prompt, switch the remote to SSH only if authorized and appropriate.
- A push failure is a blocker, not a reason to force-push.
- Never force-push or rewrite published history.

## 6. PR creation, update, and review/check validation

Use the repository's supported tooling (for example GitHub CLI) if available and authenticated.

Discover whether a PR already exists before creating one:

```sh
gh auth status
gh pr list --head <branch> --json number,url,state
gh pr view --json url,state,mergeStateStatus,statusCheckRollup 2>/dev/null || true
```

Create a new PR when none exists:

```sh
gh pr create --title "<title>" --body "<body>" --base <base-branch> --head <branch>
```

Update an existing PR when needed:

```sh
gh pr edit <number> --title "<title>" --body "<body>" --base <base-branch>
```

Validate checks:

```sh
gh pr view <number> --json url,state,mergeStateStatus,statusCheckRollup
gh pr checks <number>
```

Rules:

- Do not create or update a PR without verified commit/push evidence.
- Discover an existing PR before creating a duplicate.
- Record PR URL, number, base/head branches, and check status.
- Wait for required checks to complete or report their status.
- If checks fail, route findings to the responsible owner and do not merge.
- Authentication failure blocks PR operations; do not invent credentials.

## 7. Safe merge and post-merge verification

Merge only after acceptance criteria, required reviews, and required checks pass. Use the merge method and branch-deletion behavior required by repository policy.

```sh
gh pr merge <number>
```

Examples, only when policy permits:

```sh
gh pr merge <number> --squash
gh pr merge <number> --merge
gh pr merge <number> --rebase
```

Branch deletion is separate and requires authorization:

```sh
gh pr merge <number> --delete-branch
```

Post-merge verification:

```sh
git status --short --branch
git branch -vv
git log -1 --oneline
git remote -v
```

Rules:

- Use the merge method required by repository policy.
- Do not merge with failing or pending required checks.
- Do not delete branches unless authorized by repository policy.
- Verify the resulting commit and clean working tree.

## 8. Authentication, conflicts, and recovery

### Authentication failure
- Run `gh auth status` or equivalent.
- Report the exact blocker and required authorization.
- Do not attempt to bypass authentication or create credentials.

### Merge conflicts
- Inspect conflict files and status.
- Resolve only the intended changes.
- Preserve unrelated work.
- Re-run tests after resolution.
- Commit the merge only if authorized.

### Recovery rules
- Prefer `git restore --staged <path>` or `git reset -q HEAD -- <path>` for index-only recovery.
- Never use `git reset --hard`, `git clean`, or force-push as routine recovery.
- Never rewrite published history.
- If the repository is in an unexpected state, stop and report the exact state.

## 9. Evidence recording and final delivery report

Record for every delivery:

- Repository root and current branch
- Remote names and URLs
- Commit SHA and message
- Staged file list
- Test/review evidence
- Push result
- PR URL/number and check status
- Merge result (if applicable)
- Post-merge verification
- Remaining risks or blockers

Use `references/git-delivery-checklist.md` for the delivery checklist.

## Integration with VET

When VET is active:

- Discover this skill at runtime before using it.
- Invoke it only after a WBS package passes QA and independent review.
- Use it for commit, push, PR, and merge operations.
- Record commit SHA, branch, remote, PR URL, CI status, and merge result in the WBS/delivery record.
- Continue to the next eligible WBS package after successful delivery.
- Do not make Git delivery mandatory for projects that do not use Git.

When VET is not active, this skill can still be used independently for safe Git delivery.

## Shell compatibility

- Commands are standard Git commands and work in PowerShell, Bash, Zsh, and similar shells.
- PowerShell-specific environment syntax uses `$env:NAME = "value"`.
- POSIX-shell syntax uses `NAME="value" command`.
- Prefer commands that do not depend on shell-specific behavior.
- If a shell lacks a feature, use an equivalent Git command and report the limitation.

## References

- `references/git-delivery-checklist.md`
- `references/safe-staging-checklist.md`
- `references/pr-and-merge-checklist.md`
- `references/recovery-playbook.md`
