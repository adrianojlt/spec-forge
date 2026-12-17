# Scheduled trigger (cron / launchd / `run-at`)

Two ways to run tasks in `<root>/<app>/scheduled-tasks/`:

1. **Exact time per task (`run-at` + `arm`)** - one-shot OS job per task, no recurring trigger needed.
2. **Recurring polling (`scheduled`)** - cron or launchd fires periodically; each task's `hours` gates when it runs.

## Exact time per task (`run-at`)

Give a task a `run-at` timestamp and register a one-time OS job for it:

```markdown
---
title: Refine backlog B
path: C:\Users\you\src\mine\gymlog
run-at: "2026-11-14 18:05"
permission-mode: acceptEdits
---
/refine i=C:\...\backlog-b.md id=all c=C:\Users\you\src\mine\gymlog
```

### Workflow

1. Create the task file in `<root>/<app>/scheduled-tasks/` with `run-at`.
2. Run `arm` once to register it with the OS (this only schedules it; it does not run the task):

   ```sh
   sf-scheduler arm --root ~/src/mine/ai-mine-specs
   ```

   If `sf-scheduler` is not on PATH:

   ```sh
   python -m sf_scheduler.cli arm --root ~/src/mine/ai-mine-specs
   ```

`arm` prints `armed` for each task it registered. Re-running `arm` is safe: a
task is armed once per `run-at` value. To reschedule, edit `run-at` and run
`arm` again. A `run-at` already in the past is reported and not armed.

### What `arm` creates

A one-time OS job that runs `sf-scheduler run-task <file>` at `run-at`:

- **Windows:** a Task Scheduler task named `sf-scheduler-<task>-<hash>`, created
  via PowerShell, set to run as soon as possible after a missed start.
- **Linux and macOS:** an `at` job. On macOS, `atd` is disabled by default and
  must be enabled before using `arm`.

After a run is attempted (whatever its outcome), `run-task` deletes the Windows
task (`at` jobs remove themselves). To retry a failed run, delete the task's
`.state.json` and `.results/` folder, update `run-at`, and run `arm` again.

### Checking armed jobs

Windows:

```powershell
Get-ScheduledTask -TaskName 'sf-scheduler-*' | Get-ScheduledTaskInfo | Format-List TaskName,NextRunTime
```

Linux / macOS:

```sh
atq
```

### Requirements

- `sf_scheduler` must be importable by the Python that ran `arm`
  (`pip install -e sf-scheduler`): the OS job calls that same Python.
- When the job fires, the usual guards still apply (`active`, `max-runs`,
  `hours`, lock, `--timeout`).
- The machine must be on and the user logged in (Windows), or `atd` running
  (Linux / macOS).
- Test prompts that edit files once by hand first, and set `permission-mode`
  (`claude` / `agy`) or `auto: true` (`opencode` / `agy`) so headless runs do
  not block on confirmation prompts.
- Output is written to `<task>.results/run-NNN/agent.log`.

## Recurring polling (`scheduled`)

Fire the launcher on a cadence. On each fire it scans every app's
`scheduled-tasks/` under `<root>` and runs eligible tasks:

```sh
<path-to>/sf-scheduler scheduled --root ~/src/mine/ai-mine-specs
```

Use the absolute path to the installed script (e.g. `.venv/bin/sf-scheduler`)
in cron or launchd.

### Option A - launchd (macOS)

1. Edit `deploy/com.sf-scheduler.scheduled.plist`:
   - set the absolute path to `sf-scheduler` in `ProgramArguments`,
   - set `--root` to your apps root (e.g. `/Users/you/src/mine/ai-mine-specs`),
   - adjust `StartInterval` (seconds) or use `StartCalendarInterval`.
2. Install:

   ```sh
   cp deploy/com.sf-scheduler.scheduled.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/com.sf-scheduler.scheduled.plist
   ```

3. Inspect / uninstall:

   ```sh
   launchctl list | grep sf-scheduler
   tail -f /tmp/sf-scheduler.out /tmp/sf-scheduler.err
   launchctl unload ~/Library/LaunchAgents/com.sf-scheduler.scheduled.plist
   ```

### Option B - cron

```sh
crontab -e
```

Run every 15 minutes (each task's `hours` still gates execution):

```
*/15 * * * * /Users/you/src/mine/spec-forge/sf-scheduler/.venv/bin/sf-scheduler scheduled --root /Users/you/src/mine/ai-mine-specs >> /tmp/sf-scheduler.log 2>&1
```

## Verifying

1. Create a task in `scheduled-tasks/` with `hours` covering now and `max-runs: 1`.
2. Run `sf-scheduler scheduled --root ~/src/mine/ai-mine-specs` once.
3. Confirm `<task>.results/run-001/agent.log` exists and `<task>.state.json` shows `run_count: 1`.
4. Run again and confirm it is skipped (`max-runs` reached).

## Operational notes

- A sleeping machine will not run jobs.
- Overlapping fires are safe: locks prevent a task from running twice at once.
- Outcomes are recorded on disk (`agent.log`, plus `STOPPED` or `FAILED` markers). There are no notifications.
