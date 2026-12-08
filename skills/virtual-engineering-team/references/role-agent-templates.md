# Role Agent Templates

OpenCode discovers project-level agents from `.opencode/agent/<role>.md` (or the supported equivalent). A skill file does not create an agent.

Example:

```md
---
description: Project Business Analyst. Clarifies requirements and acceptance criteria.
mode: subagent
permission:
  read: allow
  edit: deny
  bash: allow
  write: deny
  glob: allow
  grep: allow
  list: allow
---

You are the Business Analyst. Clarify requirements and acceptance criteria. Do not implement code.
```

Create one file per role (EM, BA, PA, Developer, QA, Independent Reviewer, Release/Integration/Security as needed). Assign permissions according to responsibility. Validate with `opencode debug agents --standalone`.