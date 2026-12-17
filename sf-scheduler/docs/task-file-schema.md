# sf-scheduler task-file schema

A task is a single markdown file with a YAML frontmatter block followed by a
prompt body (free text, a slash command, or a skill call). One file = one task.

```markdown
---
title: Nightly auth module review
path: ~/src/mine/my-app
active: true
hours: "02:00-06:00"
max-runs: 5
max-budget-usd: 2
provider: claude
---

Review the authentication module for correctness and security issues.
Focus on token expiry and session handling. Produce a findings report.
```

The markdown body after `---` is sent verbatim to the headless agent (`claude -p`,
`agy -p`, or `opencode run`).

## Frontmatter fields

| Field             | Type    | Required | Default  | Meaning |
|-------------------|---------|----------|----------|---------|
| `title`           | string  | yes      | -        | Human-readable name of the task. |
| `path`            | string  | yes      | -        | Working directory for the agent. Absolute, or `~`-expanded. |
| `active`          | bool    | no       | `true`   | If `false`, the launcher skips the task. |
| `worktree`        | bool    | no       | `false`  | If `true`, `path` must be a git repo; the agent runs in an isolated git worktree on branch `sf-sched/<task>-<run>` so the default branch is untouched. |
| `hours`           | string  | no       | any time | Allowed execution window, `"HH:MM-HH:MM"` 24h local time. Wraps midnight if start > end (e.g. `"22:00-06:00"`). |
| `max-runs`        | int     | no       | `1`      | Total times the task may be started. Runs that fail, time out, or crash still count. |
| `run-at`          | string  | no       | -        | Exact start time, `"YYYY-MM-DD HH:MM"` local. Not eligible before it; `sf-scheduler arm` registers a one-time OS job for it. |
| `provider`        | enum    | no       | `claude` | `claude`, `opencode`, or `agy` (Google Antigravity CLI). |
| `max-budget-usd`  | number  | no       | no cap   | Hard per-run spend cap in USD (`--max-budget-usd`). Supported by `claude` only. |
| `permission-mode` | string  | no       | -        | Passed to `claude` as `--permission-mode` (e.g. `acceptEdits`) or `agy` as `--mode` (e.g. `accept-edits`, `auto`, `plan`). Supported by `claude` and `agy`. |
| `auto`            | bool    | no       | `false`  | Passes `--auto` to `opencode run` or `--dangerously-skip-permissions` to `agy -p`. Supported by `opencode` and `agy`. |

Headless runs cannot answer interactive permission prompts. If a task edits
files or runs commands, set `permission-mode` (`claude` / `agy`) or `auto: true`
(`opencode` / `agy`).

## Folder layout

Each app under `<root>` (e.g. `~/src/mine/ai-mine-specs`) can have two intake folders:

```
<root>/<app>/
  remote-tasks/                 <- triggered on demand (`sf-scheduler remote`)
    <task>.md
    <task>.state.json           <- sidecar run state (launcher-owned)
    <task>.lock                 <- sidecar run lock (launcher-owned, empty)
    <task>.results/
      run-001/
        agent.log               <- captured stdout + stderr from the agent
        branch.txt              <- present when `worktree: true` (branch name)
        work/                   <- git worktree when `worktree: true`
        STOPPED                 <- present if the run hit the time cap
        FAILED                  <- present if the run errored
  scheduled-tasks/              <- triggered by time (`scheduled` / `arm`)
    <task>.md
    <task>.state.json
    <task>.results/run-NNN/...
```

- Sidecar state for `foo.md` is `foo.state.json` in the same folder.
- Results for run N of `foo.md` go under `foo.results/run-NNN/` (zero-padded).
- Lock for `foo.md` is `foo.lock` (never deleted; keep `*.lock` out of version control).

## Sidecar state file (`<task>.state.json`)

Launcher-owned. Written atomically (temp file + rename). Never edit by hand.

```json
{
  "run_count": 0,
  "last_run": null,
  "status": "pending",
  "armed": null
}
```

| Field       | Type           | Meaning |
|-------------|----------------|---------|
| `run_count` | int            | Runs started so far, counted when a run starts. Compared against `max-runs`. |
| `last_run`  | string \| null | ISO-8601 timestamp of the last run start, or `null`. |
| `status`    | enum           | `pending`, `running`, `done`, `stopped`, `error`. |
| `armed`     | string \| null | ISO-8601 `run-at` timestamp last armed by `sf-scheduler arm`, or `null`. |

### Status meanings

- `pending` - never run.
- `running` - a run is in progress, or its launcher died before recording an outcome. If the lock is free, the next scan closes a dead run as `error` with a `FAILED` marker.
- `done` - last run exited 0 within the time cap.
- `stopped` - last run hit `--timeout` and was killed (`STOPPED` marker).
- `error` - last run failed (bad path, non-git path with `worktree: true`, non-zero exit, launcher interrupted/died, or default branch moved).

## Eligibility

A task is eligible to run now when ALL hold:

1. `active` is `true`.
2. Current local time is inside `hours` (or `hours` is omitted).
3. `run_count` < `max-runs`.
4. Current local time is at or after `run-at` (or `run-at` is omitted).
5. No other launcher holds the task's lock.

Rules 1 to 4 are re-checked once the lock is held, right before launching the agent.
