# Remote trigger (on demand)

The remote trigger runs the launcher against one app's `remote-tasks/` folder on
demand, so you can kick off tasks while away from the keyboard.

The command:

```sh
sf-scheduler remote --root ~/src/mine/ai-mine-specs --app <app-name>
```

It scans `<root>/<app-name>/remote-tasks/`, runs every eligible task, and writes
results in-folder under `<task>.results/run-NNN/`.

## Triggering from a phone (Claude Code / Antigravity remote control)

1. Drop a task `.md` file into `<root>/<app-name>/remote-tasks/` (same schema
   as scheduled tasks).
2. From a remote-control session connected to your machine, run:

   ```sh
   sf-scheduler remote --root ~/src/mine/ai-mine-specs --app <app-name>
   ```

   **Tip:** add a `## Remote Sessions` section to `~/.claude/CLAUDE.md` /
   `~/.gemini/config/AGENTS.md` (already included by `install-rules`). Then you
   can just say "run remote tasks for `<app>`".
3. Check `<task>.results/run-NNN/agent.log` (and `branch.txt` if `worktree: true`).

## Verifying

1. Put a small read-only task in `~/src/mine/ai-mine-specs/<app>/remote-tasks/`
   pointing `path` at a real directory.
2. Run `sf-scheduler remote --root ~/src/mine/ai-mine-specs --app <app>` locally,
   then from remote control.
3. Confirm `<task>.results/run-001/agent.log` exists and `<task>.state.json`
   shows `run_count: 1`, `status: done`.

## Notes

- `active`, `hours`, `run-at`, and `max-runs` are still honoured in `remote` mode
  (omit `hours` and `run-at` for tasks meant to run whenever triggered).
- `scheduled` and `arm` ignore `remote-tasks/` completely.
