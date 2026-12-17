# sf-scheduler

Run well-scoped AI tasks against a codebase while you are away from the
computer. Drop a markdown task file in an intake folder, and a headless AI agent
(`claude`, `agy`, or `opencode`) runs its prompt and writes the output to disk
for you to review later.

## How it works

sf-scheduler is a **thin deterministic launcher** (`src/sf_scheduler/`, Python):

- Decides which task files are eligible (`active`, `run-at`, `hours`, `max-runs`).
- Keeps atomic per-task run-count state and a file lock so a task never runs twice at once.
- Sends the task file's markdown body verbatim as the prompt to the headless agent.
- Optionally isolates edits in a dedicated git worktree/branch (`worktree: true`).
- Enforces a hard time cap (`--timeout`, default 30 min) and optional spend cap (`max-budget-usd` on `claude`).

![sf-scheduler architecture](docs/diagrams/architecture.svg)

## Install (first-time setup)

Requirements: Python >= 3.11 and at least one authenticated agent CLI (`claude`, `agy`, or `opencode`).

```sh
pip install -e sf-scheduler
sf-scheduler --help
```

This installs the `sf-scheduler` command (and `pyyaml`) in editable mode, so code updates apply immediately. If Python's `Scripts`/`bin` folder is not on `PATH`, run `python -m sf_scheduler.cli ...` instead. On macOS, enable `atd` before using `arm`.

## Folders

`<root>` is your apps specs folder (e.g. `~/src/mine/ai-mine-specs`). Each app
subfolder has two intake folders:

- `<root>/<app>/scheduled-tasks/` - tasks triggered on a schedule (`scheduled`) or at an exact time (`arm` + `run-at`).
- `<root>/<app>/remote-tasks/` - tasks triggered on demand (`remote --app <app>`).

## Commands

| Command | Scans | What it does |
|---------|-------|--------------|
| `sf-scheduler arm --root <root>` | `<root>/*/scheduled-tasks/` | Registers one-shot OS jobs for tasks with a future `run-at`. Does **not** run tasks now. |
| `sf-scheduler scheduled --root <root>` | `<root>/*/scheduled-tasks/` | Runs every eligible task now (used by cron / launchd). |
| `sf-scheduler remote --root <root> --app <app>` | `<root>/<app>/remote-tasks/` | Runs every eligible task for one app now (used via remote control). |
| `sf-scheduler run-task <file.md>` | single file | Runs one task now if eligible (invoked by armed OS jobs). |

## Run a task at an exact time (`run-at`)

![run-at flow](docs/diagrams/run-at.svg)

1. Create a task file in `<root>/<app>/scheduled-tasks/` with `run-at: "YYYY-MM-DD HH:MM"`.
2. Register it with the OS (once per task, or again if you edit `run-at`):

   ```sh
   sf-scheduler arm --root ~/src/mine/ai-mine-specs
   ```

Step 2 is required: without `arm`, nothing is scheduled. Details and requirements:
[`docs/scheduling.md`](docs/scheduling.md).

On Windows, list armed jobs (`NextRunTime` is the task's `run-at`):

```powershell
Get-ScheduledTask -TaskName 'sf-scheduler-*' | Get-ScheduledTaskInfo | Format-List TaskName,NextRunTime
```

The job is deleted automatically after a run is attempted. To remove one manually:

```powershell
Unregister-ScheduledTask -TaskName 'sf-scheduler-<task>-<hash>' -Confirm:$false
```

On Linux and macOS, `arm` queues an `at` job (`atq` to list, `atrm <job-id>` to
remove; `at` jobs remove themselves after running). On macOS, enable `atd` first.

## Remote session setup

To trigger tasks from a phone via Claude Code or Antigravity remote control
without typing long commands, add this to `~/.claude/CLAUDE.md` /
`~/.gemini/config/AGENTS.md` (already included by `install-rules`):

```markdown
## Remote Sessions
When asked about remote tasks or to run them, check `~/src/mine/ai-mine-specs/`.
Each app subfolder may have a `remote-tasks/` directory with `.md` task files.
To run tasks for an app: `sf-scheduler remote --root ~/src/mine/ai-mine-specs --app <app-name>`
```

Then from a remote session just say: "run remote tasks for `<app>`". Details:
[`docs/remote-trigger.md`](docs/remote-trigger.md).

## Docs & examples

- Task-file schema, state files and markers: [`docs/task-file-schema.md`](docs/task-file-schema.md).
- Scheduled triggers (cron / launchd / `run-at`): [`docs/scheduling.md`](docs/scheduling.md).
- Remote triggers: [`docs/remote-trigger.md`](docs/remote-trigger.md).
- Example tasks: [`examples/`](examples/).

## Safety

- Hard time cap (`--timeout`, default 30 minutes) kills a runaway run and its child processes.
- `max-budget-usd` sets a hard spend cap for `claude` tasks (`--max-budget-usd`).
- File lock prevents double runs; a run whose launcher died is closed as `FAILED` on the next scan.
- `worktree: true` runs the agent in an isolated git worktree on branch `sf-sched/<task>-<run>` and verifies the default branch `HEAD` did not move.
- Every run leaves `agent.log` (plus `STOPPED` or `FAILED` if it did not finish cleanly) under `<task>.results/run-NNN/`.

## Planned enhancements

- **Per-task model selection** - add a `model` frontmatter field and pass `--model` to the headless agent command.
