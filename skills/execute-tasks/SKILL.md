---
name: execute-tasks
description: Run task files unattended, from a start file or a single task file written by plan-tasks, or as a contiguous range. With several tasks each one goes to a fresh subagent; a single task is implemented by the main agent and checked by a fresh subagent. Each completed task gets one commit titled after the task.
argument-hint: "i=<start.md> | i=<single task.md> | i=<first task.md> to=<last task number> [e=tdd] [r=yes] [v=yes] [c=<codebase>] [p=<commit prefix>]"
disable-model-invocation: true
---

# execute-tasks

## Purpose
Drive a set of task files from `tasks/todo/` to `tasks/done/` with nobody watching. The code and every task state transition belong to the executor (`task-execute`, or `tdd` with `e=tdd`), which runs in a subagent, or in the main agent when the run has one task (see One-task run); `task-review` / `task-verify` are optional gates. What this skill adds is the order, subagent isolation, its own validate step (a floor check of the diff, then each task's `Validate` and the project's Definition of Done commands), one commit per task, and stopping conditions.

Three ways to say what to run:
- **Start run**: `$i` is a start file written by `plan-tasks` (its name ends in `-start.md`). It lists the tasks and the repo of each.
- **Single run**: `$i` is a task file with a `Repo:` header (written by `plan-tasks` with `one=yes`), and there is no `$to`.
- **Range run**: `$i` is the first task and `$to` the last number, all in one repo.

Everything below applies to all three. What changes in a start run, a single run or a one-task run is in its own section.

## Inputs
- `$i` - the start file, the single task file, or the first task file of the range, all in `tasks/todo/` (e.g. `features/auth/tasks/todo/auth-task-01.md`). The start number of a range comes from the `-task-NN` suffix.
- `$to` - range run only, required there: without it, a task file with no `Repo:` header is refused. **Inclusive** last task number (a number, not a count): `i=.../auth-task-01.md to=5` runs 01 to 05.
- `$e` - `e=tdd` uses `tdd` as executor; default `task-execute`. Any other value refuses the run.
- `$r` - `r=yes` runs `task-review` after each task (default no).
- `$v` - `v=yes` runs `task-verify` after each task (default no).
- `$c` - codebase root: the git repository where the code is written and where every commit of the run is made. Optional, defaults to the current working directory. Range run only: in a start run it comes from the start file, in a single run from the `Repo:` header. When supplied, forwarded as `c=` to the executor, `task-review` and `task-verify`.
- `$p` - commit prefix, used verbatim plus one space (`p=[auth]` -> `[auth] Add token expiry check`). No separator of its own; no extra space if `$p` already ends with whitespace; empty or whitespace-only counts as not supplied. Applies to every commit of the run and to nothing else.

## Rules
- Sequential, ascending task number only. Never two tasks at once, never reorder by `Depends on:` (an unmet dependency surfaces as a block, which is correct: the range was wrong).
- Locate tasks by matching `*-task-<NN>.md` on the filesystem in `tasks/todo/` and `tasks/done/`, never by building a filename.
- Never push, branch, or open a PR. Commits are local.
- Every git command of this skill (preflight, `add`, `commit`) runs in `$c` and nowhere else. Task and feedback files kept outside `$c` (a separate specs repo) are never committed by this skill.
- Never edit a task file, except as the executor of a one-task run. The start file is not one: this skill closes it (see Start run).
- Never ask the user anything once the run has started.

## Preflight
Check once, before the first task. On any failure, refuse the run, say which check failed, and change nothing.
1. `$i` exists and its filename yields a start number.
2. `$to` >= start number. An inverted range is an error, never an empty success.
3. `$i` is in `tasks/todo/` with a sibling `tasks/done/`. Create a missing sibling `tasks/feedback/`.
4. `$c` is a git repository, and `git config user.name` and `user.email` are both set there.
5. `git status --porcelain` in `$c` is empty. Each task commit runs `git add -A`, so pre-existing changes would be swept into the first commit. List dirty paths and ask the user to commit or stash.

## Running one task
Each attempt uses up to two **fresh subagents**, never reused and never sharing context:
- **Executor**: read and follow `task-execute/SKILL.md` (or `tdd/SKILL.md` with `e=tdd`) with `i=<task file>`, and `c=` when supplied.
- **Checker**: only when the executor left the task `Done` in `tasks/done/`, Validate (below) passed, and a gate is enabled. Runs `task-review/SKILL.md` (if `$r`) then `task-verify/SKILL.md` (if `$v`), each with `c=` when supplied. Read-only; it writes its reports and nothing else.

This keeps task five out of the context of tasks one to four, and keeps any agent from grading its own work. A run with one task splits the work differently: see One-task run. Tell every subagent explicitly: no git writes of any kind (commit, add, push, stash, branch, tag); no work outside the task's `Scope notes: In`; no touching other tasks' files.

## One-task run
A run has one task when its start file has one row, it is a single run, or the range starts and ends at the same number. What counts is the tasks the run names, not how many are still pending. A run driven by another skill (`orchestrate`) is never a one-task run: its main agent carries the context of the earlier steps.

There are no other tasks to keep out of the context, so you, the main agent, are the executor, and a fresh subagent judges what you wrote. Everything else in this skill stays the same. For each attempt:
1. **Implement**: follow the executor skill yourself, with the same inputs and under the same limits a subagent would get: no git writes before the commit, nothing outside `Scope notes: In`.
2. **Commands**: when the task is `Done` in `tasks/done/`, run the commands of Validate.
3. **Checker**: one fresh, read-only subagent, also when a command failed. It does the Floor and, in a start run or a single run, the Scope check. When it finds no hit and every command passed, it also runs the enabled gates. Give it the task file, `$c`, the contract and the baseline when there are any, the path of this skill, whether every command passed, and which gates are enabled. Never give it your account of the work or your reasons for a choice.
4. **Report**: write the validate report. Copy each hit of the checker as it came: never drop, soften or dispute one. A checker that returns no clear floor or scope result failed: halt.

On a retry you fix the `failed_checks` yourself, from the report, and the checker is a new subagent each time.

## Validate
When the executor left the task `Done` in `tasks/done/`, validate it yourself, not in a subagent, from `$c` (in a one-task run the checker does the floor and the scope check). This is the one check of the run that no executor's word decides.
1. **Floor**: scan the task's diff for moves that lower the bar (see Floor).
2. **Commands**: the task's `Validate` commands, then the `Definition of Done` commands of `$c/docs/principles.md` when it has them. Run each exactly as written, in the order listed. Only the exit codes count: 0 passes, anything else fails. A command that does not end by itself (a dev server, a watcher) is stopped and counts as failed.

Write `tasks/feedback/<task-id>-validate-<NN>.md` following `template.md` (`<NN>` = the task's current `Attempts`, zero-padded; never overwrite an earlier report): `verdict: PASS` when the floor is clean and every command exits 0, else `FAIL` with one `failed_checks` line per floor hit and per failing command. Apart from what Start run adds, this report is the only file this skill writes.

Every `Done` task gets a validate report, since the floor always runs. A task with no commands to run (no `Validate` section and no Definition of Done) is committed on the floor check and the executor's word, and the final report says so.

## Floor
The diff is everything uncommitted in `$c`: `git diff HEAD` plus untracked files (`git ls-files --others --exclude-standard`). Preflight required a clean tree and every passing task is committed, so it holds only this task's work. Look for these moves, matching by what the line does in its language:
- **Test made easier**: a skip or focus marker added (`.skip`, `.only`, `xit`, `xdescribe`, `@Disabled`, `@Ignore`, `@pytest.mark.skip`, `t.Skip`, `#[ignore]`), a test file deleted, or assertions removed from a test that stays.
- **Checker silenced**: a new suppression comment (`@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# noqa`, `# type: ignore`, `@SuppressWarnings`, `//nolint`, `#[allow(`, `istanbul ignore`, `NOSONAR`, `nosemgrep`).
- **Unfinished work**: a stub that throws instead of doing the work (`NotImplementedError`, `UnsupportedOperationException`, `todo!()`, `unimplemented!()`, "not implemented"), an empty `catch` or `except` block, or a `TODO` or `FIXME` standing in for what the task asks for.
- **Bar moved**: test, lint, type-check, coverage, build or CI config, or `$c/docs/principles.md`, edited to lower a threshold, exclude a path, or remove a check.

A line moved unchanged is not a hit. A move is allowed only when the task's `Scope notes: In` names that exact change (e.g. "remove the legacy export and its tests"). Every other hit is a `failed_checks` line `floor: <move> at <file:line>`.

## Outcome and commit
Judge from disk, never from a subagent's narrative. Success is all of:
- task `Status: Done` and the file in `tasks/done/`;
- the validate report for this attempt has `verdict: PASS`;
- for each enabled gate, its report for this attempt (`tasks/feedback/<task-id>-review-<NN>.md` / `-verify-<NN>.md`, `<NN>` = current `Attempts`) has `verdict: PASS` or `PASS_WITH_WARNINGS`.

An enabled gate with no report for this attempt means the checker failed: halt.

On success, `git add -A` and commit in `$c`. The message is the task's H1 with the bracketed ID stripped (`# [auth-task-03] Add token expiry check` -> `Add token expiry check`), with `$p` in front when supplied, and nothing else: no task ID, no `Co-Authored-By` trailer, no generated-with footer, no emoji. Authorship comes from the repo's git config. If the H1 does not match that shape, use the task ID from the filename and note it in the report. If nothing is staged, skip the commit and record "no changes"; never force an empty commit.

No other outcome produces a commit.

## Control flow
For each number from start to `$to`:
- **No matching file**: skipped-missing.
- **In `tasks/done/`**: skipped-already-done, no commit. Exception: if its latest validate, review or verify report is `verdict: FAIL` (an earlier run stopped mid-retry), run it like a todo task.
- **In `tasks/todo/`**: run it, then branch on disk state:
  - success: committed, next number;
  - `Done` but Validate or a gate `FAIL`, or `Status: Revise`: retry with a brand-new executor subagent (in a one-task run, yourself). The executor reads the latest failing report, fixes only its `failed_checks`, and sets `Blocked` itself once `Max attempts` is used up;
  - `Status: Blocked`: halt.

**Halt** stops the whole run at that task; later tasks usually build on it. Leave the working tree exactly as it is (no stash, revert, or commit) so the user can see what the failed attempt produced. Because the preflight of a range needs a clean tree, rerunning it is refused until the user deals with that work. This is deliberate: the failed task is never buried in the next task's commit.

## Start run
The start file replaces `$to` and `$c`; refuse the run when either is given. Read it whole, and the file in its `Contract:` header. `<feature>` is the folder that holds `tasks/`.

**Repo.** For each task, `$c` is the repo in its row of the `Order` table. It is always forwarded as `c=`, and every section above that says `$c` means that repo. Work on the branch each repo is on.

**Order.** The rows of the table, top to bottom, instead of a number range. Control flow is the same for each row. Preflight steps 1 and 2 become: `$i` exists in `tasks/todo/`, and every row of the table names a file that is in `tasks/todo/` or `tasks/done/` and a repo that exists.

**Subagents.** Tell each one, and follow yourself in a one-task run, on top of the usual: the `Decisions` and `Limits` of the start file, word for word; to read the `AGENTS.md` or `CLAUDE.md` of `$c`, because the session may have been opened in another folder; and the paths in the baseline of `$c`, which are the user's own changes and must not be touched. `Limits` bind this skill too.

**The user's own changes are allowed.** Preflight step 5 becomes this, for every repo of the table:
1. Write `tasks/feedback/<start file name without .md>-baseline.md` with, per repo: the branch, the `HEAD` commit, and each path of `git status --porcelain -uall` with its `git hash-object` (or `deleted`). Leave out paths inside `<feature>`.
2. If that file already exists, an earlier run stopped midway: keep it, and do not write it again. Dirty paths that are not in it, or whose hash changed, are either work the halted task left behind or changes the user made since. Show them and ask which, once, before the run starts. What is the user's goes into the baseline; the rest is given to the executor of the next pending task, to review and finish. With nobody to ask, refuse the run.

**The diff of a task** is what is dirty in `$c` and not in its baseline, never anything inside `<feature>`. Floor and Commit use only those paths. When a baseline path has another hash after the executor returns, the task changed a file that holds the user's work: halt and name the file, because the two cannot be committed apart.

**Scope check.** In Validate, between the floor and the commands, read the task's diff against its `Scope notes`, its acceptance criteria and the contract. Missing work, work outside `In`, or a name or format that differs from the contract is a `failed_checks` line `scope: <what> at <file:line>`.

**Commit.** Never `git add -A` on the whole repo. `git add -A -- <paths of the task's diff>`, then `git commit -m <message> -- <the same paths>`, so nothing the user had staged goes in. With no paths, skip the commit and record "no changes": without paths `git commit` would take what the user had staged.

**Closing.** After the last row, run each command of `Final checks` in its repo. When all exit 0, set `Status: Done` in the start file and move it to `tasks/done/`. When one fails, leave the start file in `tasks/todo/` and report it; running the same file again skips the done tasks and repeats the checks.

**Halt.** A new run of the same start file continues from the halted task, with no need to clean the tree. A task that is `Blocked` has used its attempts: the report says that the user has to fix the cause and set `Attempts: 0` and `Status: Approved` in its file first.

**Report.** On top of Reporting: the branch and commits of each repo, that validation ran with the user's uncommitted changes in place (when the baseline has any), the result of `Final checks`, and the steps of `After the run`, in order, as written. On a halt, say whether the commits already made are safe to push without the tasks that are missing.

## Single run
The task file is its own start file: everything in Start run applies, with one row, this file and the repo in its `Repo:` header. What differs:
- Only `$c` refuses the run, since `$to` would make it a range run.
- Preflight steps 1 and 2 become: `$i` is in `tasks/todo/`, or a file of the same name is already in `tasks/done/`, and the repo exists. The filename needs no number.
- `Decisions` and `Limits` come from the task file, and so does `After the run`.
- The baseline is `tasks/feedback/<task file name without .md>-baseline.md`.
- There are no `Final checks` and nothing to close: `Validate` is the last check, and the executor moves the task file to `tasks/done/`.

## Reporting
Between tasks, one line each: `task-03 done, committed "[auth] Add token expiry check" (3 of 7)`.

At the end or at a halt:
1. Every number in the range with exactly one outcome: `executed-and-committed` (or "no changes to commit"), `skipped-missing`, `skipped-already-done`, `blocked`. For each executed task, its validate result: floor clean or the hits, commands passed, or no commands to run.
2. Every commit subject created, in order.
3. Where the run stopped and why.
4. Whether uncommitted work remains in `$c`, and, for a range run, that a rerun is refused until it is handled. When task and feedback files live outside `$c`, that this run did not commit them.
5. Pending manual checks: for each executed task, the entries of its `Manual checks` section. They are the user's to do; no agent ran them.

If nothing was executed, say plainly that the run was a no-op. Never report a no-op as success.
