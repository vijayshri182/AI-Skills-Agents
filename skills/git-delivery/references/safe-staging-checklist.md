# Safe Staging Checklist

Use before `git commit`.

- [ ] `git rev-parse --show-toplevel` confirms the intended repository.
- [ ] `git status --short --branch` reviewed.
- [ ] `git diff --stat` reviewed.
- [ ] Only intended files are staged.
- [ ] No `git add .` or `git add -A` was used.
- [ ] `git diff --cached --name-status` reviewed.
- [ ] No secrets, credentials, tokens, `.env*`, `.pem`, or generated artifacts are staged.
- [ ] `git check-ignore` results reviewed where relevant.
- [ ] Unrelated staged/unstaged/untracked work is preserved.
- [ ] Commit message describes the actual change.
- [ ] Tests/review evidence exists for the change.