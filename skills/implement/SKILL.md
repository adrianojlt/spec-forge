---
name: implement
description: "Implement one ready (🟢) backlog item in one go, straight from its item file: a fresh subagent writes the code, the run checks the result itself, one local commit. On the current branch, on a new branch, or in a new git worktree."
argument-hint: "i=<item file> [c=<codebase>] [branch=new|worktree]"
disable-model-invocation: true
---

# implement

## Purpose
The `one go` route of `refine`: from a 🟢 item file to one local commit, without spec or task files. Run it by hand on a ready item, or let `/refine ... mode=1` call it. For a change that needs a spec and several tasks, use `/orchestrate`.

```
item file (🟢)
  -> workspace: current branch | new branch | new worktree
  -> fresh subagent implements
  -> validate: floor + commands, judged by exit code
  -> pass: one commit     fail: nothing committed, work left in place     -> 🚧
```

## Inputs
- `$i` - the item file (`backlog/items/<ID>-<slug>.md`), written by `refine`. Required.
- `$c` - codebase root: the git repository where the code is written and committed. Optional, defaults to the current working directory.
- `$branch` - where the work is done. Omit for the current branch. `new`: a new branch in `$c`. `worktree`: a new branch checked out in its own folder, so `$c` is not touched.

## Rules
- Unattended: never ask in chat once the run has started.
- Never push, merge, open a PR, or set ✅. Those are the user's.
- Never commit the backlog's folder: `<backlog folder>` is the folder of the file named in the item's `Backlog:` header, and when it is inside `$c` every git command below leaves it out with the pathspec `. ':(exclude)<backlog folder>'`.
- The subagent does no git writes of any kind. Branches, worktrees and commits belong to this run.

## Procedure

### 1. Preflight
On any failure, refuse the run, say which check failed, and change nothing.
1. `$i` has a `## Understanding`, and the item's heading in the backlog is 🟢.
2. `$c` is a git repository with at least one commit, and `git config user.name` and `user.email` are both set there.
3. `$branch` is omitted, `new` or `worktree`.
4. Without `worktree`: `git status --porcelain -uall` in `$c` lists nothing outside `<backlog folder>`. List the dirty paths. With `worktree` a dirty `$c` is fine, but its uncommitted changes are not in the worktree: say so in the report.

### 2. Workspace
Sets `<work>`, the folder where the code is written. `/refine ... mode=2` uses this step too. The branch name is the item file's name without `.md` (`MODB-6-search-crash`). If that branch or the worktree folder already exists, refuse and name it: it holds an earlier attempt, and the user decides what happens to it.
- **Omitted**: `<work>` is `$c`, on its current branch.
- **`new`**: note the current branch, then `git switch -c <branch>` in `$c`. `<work>` is `$c`.
- **`worktree`**: `git worktree add -b <branch> <folder> HEAD` in `$c`, with `<folder>` = `<c>-worktrees/<branch>`, next to `$c` and outside it. `<work>` is `<folder>`. It is a fresh checkout: git-ignored files (local config, installed dependencies) are not in it. When `$c/.worktreeinclude` exists (a list of patterns in `.gitignore` syntax), copy from `$c` the files that match it and are git-ignored, keeping their relative paths. Copy no other ignored file: it may hold secrets or point at shared data.

### 3. Implement
A fresh subagent, with the prompt `implement <absolute path of $i> (Findings, Decisions, Understanding)`, `<work>` as working directory, and these limits:
- no git writes of any kind, nothing outside `<work>`, nothing outside what the item needs; `<work>/docs/principles.md`, when it exists, is binding;
- `file:line` in Findings may have moved since they were written: check them before relying on them;
- the language of the item file never decides the language of the code: identifiers, comments, test names and user-facing text follow the codebase, or English when it has none to follow, unless the item asks for another;
- never lower the bar to get to green (the moves listed in `execute-tasks/SKILL.md`, Floor);
- run the commands of step 4 before returning, and fix what fails;
- in a worktree, install dependencies with the project's own documented command when a command needs them. Never copy ignored files from `$c`; if one is missing and the work cannot go on, return `failed` and name it.

It returns `done` or `failed` with the reason, and the checks only the user can make (a real device, another OS, a visual judgement).

### 4. Validate
Only after `done`. Do it yourself in `<work>`, not in a subagent, so nothing is committed on the subagent's word.
1. **Floor**: check the diff as `execute-tasks/SKILL.md`, Floor, with the item file in place of the task: a move is allowed only when `## Decisions` or `## Understanding` names that exact change.
2. **Commands**: the `Definition of Done` commands of `<work>/docs/principles.md`. Without them, the test, build and lint commands documented in `CLAUDE.md`, `AGENTS.md` or `README`. Run each as written; only exit code 0 passes. With none documented, the floor is the only check, and the report says so.

A floor hit or a failing command makes the outcome `failed`.

### 5. Close
1. Set the item 🚧 in the backlog and in `Status:` of `$i`, on `done` and on `failed`.
2. `done`: one commit in `<work>`, `git add -A` then `git commit`, title `<ID> <item title>`, a single line with no trailer or tool footer. With no changes to commit, say so; never force an empty commit. A commit refused by a hook makes the outcome `failed`; never bypass the hook.
3. `failed`: commit nothing. The work stays uncommitted in `<work>`.
4. With `new`: after a commit, `git switch` back to the branch noted in step 2. After a failure stay on the new branch, because the uncommitted work is there.
5. With `worktree`: leave the worktree and its branch in place, on `done` and on `failed`.

### 6. Report
- The outcome: commit subject, or the reason of the failure and the uncommitted paths.
- Where the work is: branch, and worktree folder.
- The commands run with their exit codes, or that there were none.
- The checks only the user can make.
- Next step: review the work, then set ✅ yourself. With a branch, also the merge (below).

**Merging a branch.** The user's step, or the agent's when the user asks for it. Another branch may have been merged since this one was created, and a merge without conflicts can still leave two changes that contradict each other. So, in this order:
1. In `<work>`, merge the target branch into this one, resolving conflicts with the item files of both sides (Decisions, Understanding).
2. Run the commands of step 4 again. For a file that both sides changed, read the two changes together, also when git reported no conflict.
3. Merge this branch into the target. Then `git worktree remove <folder>` and `git branch -d <branch>`.
