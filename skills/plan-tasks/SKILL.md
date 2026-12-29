---
name: plan-tasks
description: "Turn agreed work into as few task files as it needs, each with Given/When/Then acceptance criteria. Takes the current conversation, a ready backlog item or an approved spec. From a conversation or an item it also writes the start file that /execute-tasks runs, or, with one=yes, a single task file that runs on its own."
argument-hint: "[i=<path>] o=<path> p=<prefix> [c=<codebase>] [one=yes]"
disable-model-invocation: true
---

# plan-tasks

## Purpose
Turn work that is already decided into task files, one per task. Each task file is what a single executor run (`task-execute` or `tdd`, often in a fresh subagent with no other context) implements and verifies on its own, so it must carry everything that run needs.

```
conversation or 🟢 item  -> tasks/todo/*.md + <p>-start.md (+ <p>-contract.md)  -> /execute-tasks i=<p>-start.md
the same, with one=yes   -> one file in tasks/todo/                              -> /execute-tasks i=<task file>
approved spec            -> tasks/todo/*.md                                      -> /execute-tasks i=<first task> to=<last>
```

## Inputs
- `$i` - what to plan. Omit it to plan what was agreed in this conversation. Otherwise a backlog item file (written by `refine`), a spec (`<p>-spec.md` from `orchestrate`), or any plan.
- `$o` - the feature folder (e.g. `features/user-auth/`); tasks go to its `tasks/todo/`. A path that already ends in `tasks/todo/` is that folder.
- `$p` - prefix for file names and task IDs (e.g. `user-auth`)
- `$c` - codebase root. Optional, defaults to the current working directory. The work may also touch other repos named in the source.
- `$one` - `one=yes` writes a single task for all the work, in a single file (see How many tasks and Single file). Omit it to let the skill decide.

Ask for `$o` or `$p` when missing.

## Rules
- Writes only the files listed under Output. Never edit code, never start the implementation.
- The source must be decided. A spec or plan needs `Status: Approved`, an item needs to be 🟢 in the backlog; if not, or if a question is open whose answer changes the tasks, settle it with the user before writing.
- Never split by layer. "Set up the database schema" is not a task; "User can log in with email and password" is. Every task delivers something a user or stakeholder can observe working. The one exception is a boundary between two repos, or between a server and its client: each side is a task, and the contract holds what they share.
- Acceptance criteria are Given/When/Then, checkable without judgment, and cover at least one failure path besides the happy path. Carry over the slice's criteria from the plan when it has them, and add what is missing.
- Every criterion and the Done condition must be checkable by the executor, in the environment it runs in. What only a human can confirm (another OS, a real device, a visual judgement) is not a criterion: it goes under `Manual checks`, carried over from the slice when the plan lists it. Never write a task that holds only manual checks; attach them to the last task that touches that behavior.
- Order and number tasks by dependency, matching the plan's sequence. `Depends on:` names only earlier task IDs.
- `Patterns to mirror` and `Validate` spare the executor a search: each task carries only the entries it touches. From a spec, copy them from its `Codebase Findings`; if the spec has none, omit both sections. From a conversation or an item, look them up in the repo of the task: the convention to follow, and the test, build and lint commands it documents. Never invent a pattern or a command. Reference code as `file#symbol`, never by line number: earlier tasks move lines.
- `execute-tasks` runs each `Validate` command itself, from the root of the task's repo, and goes by the exit code alone. So each one must run from there, end by itself, and exit 0 only on success. Leave out a command that does not (a dev server, a watcher, one that needs a human).
- No `TBD` in scope, criteria, or Done.
- Paths to other spec files in headers (`Source:`, `Contract:`) are relative to the file's own folder (e.g. `../../auth-spec.md` from `tasks/todo/`), never absolute. Omit `Source:` when the source is the conversation. Repo paths in the start file and in a `Repo:` header are absolute.
- Language: write the prose in the language of the spec or item, or of the user's messages when the source is the conversation, unless the user explicitly asks for another. The H1 title is always in English, because it becomes the commit message. Section labels, field names, `Status:` values and the words `Given`, `When`, `Then` stay in English, exactly as in the templates: the executors read them.

## How many tasks
Every extra task costs a fresh executor that reads the code again, one more validation and one more commit. A split has to be worth that.

**From a conversation or an item**: one task for the whole work, by default. Split only when:
- the user wants a part released, reviewed or reverted on its own, or a part changes something that already works for other users and is safer as its own commit (e.g. moving an existing area to a shared layout). That a part could ship alone is not enough;
- the work crosses a boundary between two repos, or between a server and its client;
- it is too big for one executor run: more than ~15 files to change, or more than ~15 Given/When/Then. Split into the fewest tasks that fit.

Parts that change mostly the same files stay in one task, unless it is too big. Never leave a state between two tasks that the second one exists to clean up (e.g. a new menu next to the old one it replaces). Do not add criteria to fill a task: write the ones the work needs.

**From a spec or another plan**: one task per slice. Split a slice when it is too big for one executor run: it touches more than ~5 files, needs more than ~5 Given/When/Then, spans two independent subsystems, or its title needs an "and". Also split a slice that holds parts that ship independently.

**With `one=yes`**, from any source: exactly one task, whatever its size. When it is over the limits above, write it anyway and say so in the report. When the work changes more than one repo, write nothing and say why: a task belongs to one repo.

## Existing tasks
Never overwrite or renumber a task file that is already in `$o`: it may be mid-run.
- From a conversation or an item, when every existing `$p-task-*.md` is in `tasks/done/`: continue the numbering after the highest one.
- In any other case, stop and ask whether to replace them, number the new tasks after the highest existing one, or write elsewhere.

## Single file
With `one=yes`, from a conversation or an item: the task file is the only file written, with no start file and no contract. It also holds what those would have held, in the parts of `template.md` marked single file:
- the `Repo:` header: the absolute path of the repo, required, because `/execute-tasks` reads it from there;
- `Decisions`, `Limits` and `After the run`, with the same content they have in a start file;
- what a start file lists under `Final checks` goes in `Validate`, and the names and formats of a contract go in the scope.

In every other case, leave those parts out of the task files.

## Start file and contract
Only from a conversation or an item, and without `one=yes`: a spec already holds this, and `orchestrate` drives its run.

**Start file**, `$p-start.md` next to the tasks, following `start-template.md`. It is the only file the user runs, in a new session that knows nothing of this one. It holds only what is specific to this feature: the order with the repo of each task, the decisions, the limits of the run, the final checks and the user's steps afterwards. How a run works (subagents, validation, retries, commits, resuming) is in `execute-tasks/SKILL.md`: never repeat it. If `$p-start.md` already exists, in `tasks/todo/` or `tasks/done/`, name it `$p-<slug>-start.md`.

**Contract**, `$o/$p-contract.md`: only when two or more tasks share names or formats (an API, an event, a stored format) that they could write differently. It is the single source of truth for them: exact names, types, limits, defaults, errors, and compatibility with what is already released. Each task that uses it has a `Contract:` header and does not repeat its content. When the file already exists, extend it, and change what it already says only when that was agreed.

## Output
- `tasks/todo/$p-task-<NN>.md`, one per task, `<NN>` zero-padded (01, 02, ...), following `template.md`
- From a conversation or an item: the start file, and the contract when it applies; with `one=yes`, neither. Create the sibling `tasks/done/` if missing.

The H1 of a task is exactly `# [<p>-task-<NN>] <Title>`, brackets included: `execute-tasks` strips the bracketed ID and uses the title as the commit message. The title is an imperative phrase under 60 characters.

Report:
- each task ID and title, with its repo when there is more than one;
- from a conversation or an item, when there is more than one task: the reason for each split, one line each, so the user can ask to join them before the run;
- the decisions you made that the source did not settle, one line each, so the user can correct them before the run;
- from a conversation or an item, the command to run in a new session: `/execute-tasks i=<start file>`, or `i=<task file>` with `one=yes`. When the files or repos are outside the folder that session opens in, list the folders it needs access to (`/add-dir <folder>` in Claude Code).
