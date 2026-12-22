# Checkpoint template

A durable checkpoint (`.opencode/vet/state/CHECKPOINT.json`) records:
- `at`: timestamp
- `project_root`, `branch`, `head`
- `goal`: stored project goal reference
- `counts`: WBS status counts
- `active`: in-progress/review/rework item IDs
- `blocked`: blocked items with blocker metadata
- `available_slots`: concurrency slots
- `next_eligible`: selected next task IDs
- `open_defects`: open defect references

On resumption: reload the skill and references, reconcile with live `git status`/HEAD, then continue from `next_eligible`. Never claim a terminated host process is still running.
