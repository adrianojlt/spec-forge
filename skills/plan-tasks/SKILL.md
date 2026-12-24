---
name: plan-tasks
description: Decompose an approved spec into task files, one per vertical slice, each with Given/When/Then acceptance criteria.
argument-hint: "i=<path> o=<path> p=<prefix>"
disable-model-invocation: true
---

# plan-tasks

## Purpose
Turn an approved spec (`<p>-spec.md` from `orchestrate`, or any plan with `Status: Approved` and dependency-ordered slices) into task files, one per task, written to `$o`. Each task file is what a single executor run (`task-execute` or `tdd`, often in a fresh subagent with no other context) implements and verifies on its own, so it must carry everything that run needs.

## Inputs
- `$i` - path to the approved spec
- `$o` - directory where task files will be written (e.g. `features/user-auth/tasks/todo/`)
- `$p` - prefix for file names and task IDs (e.g. `user-auth`)

## Rules
- The plan must be approved (`Status: Approved`). If it is not, or it has unresolved open questions, confirm with the user before decomposing.
- If `$o`, or the sibling `tasks/done/`, already holds `$p-task-*.md` files, stop and ask whether to replace them, number the new tasks after the highest existing one, or write elsewhere. Never overwrite or renumber a task file without that answer: it may be mid-run.
- Default to one task per slice of the plan. Split a slice when it is too big for one executor run: it touches more than ~5 files, needs more than ~5 Given/When/Then, spans two independent subsystems, or its title needs an "and". Also split a slice that holds parts that ship independently.
- Never split by layer. "Set up the database schema" is not a task; "User can log in with email and password" is. Every task delivers something a user or stakeholder can observe working.
- Acceptance criteria are Given/When/Then, checkable without judgment, and cover at least one failure path besides the happy path. Carry over the slice's criteria from the plan when it has them, and add what is missing.
- Every criterion and the Done condition must be checkable by the executor, in the environment it runs in. What only a human can confirm (another OS, a real device, a visual judgement) is not a criterion: it goes under `Manual checks`, carried over from the slice when the plan lists it. Never write a task that holds only manual checks; attach them to the last task that touches that behavior.
- Order and number tasks by dependency, matching the plan's sequence. `Depends on:` names only earlier task IDs.
- When the spec's `Codebase Findings` lists `Patterns` or `Validation commands`, copy into each task only the entries it touches, as `Patterns to mirror` and `Validate`, so the executor never has to search for them. Reference code as `file#symbol`, never by line number: earlier tasks move lines. If the spec has none, omit both sections; never invent a pattern.
- `execute-tasks` runs each `Validate` command itself, from the codebase root, and goes by the exit code alone. So each one must run from there, end by itself, and exit 0 only on success. Leave out a command that does not (a dev server, a watcher, one that needs a human).
- No `TBD` in scope, criteria, or Done.
- Write each task file's `Source:` header as a path relative to the task file's own folder (e.g. `../../auth-spec.md` from `tasks/todo/`), never absolute.
- Language: write the prose in the language of the spec, unless the user explicitly asks for another. The H1 title is always in English, because it becomes the commit message. Section labels, field names, `Status:` values and the words `Given`, `When`, `Then` stay in English, exactly as in `template.md`: the executors read them.

## Output
One file per task in `$o`, named `$p-task-<NN>.md` with `<NN>` zero-padded (01, 02, ...), following `template.md`.

The H1 is exactly `# [<p>-task-<NN>] <Title>`, brackets included: `execute-tasks` strips the bracketed ID and uses the title as the commit message. The title is an imperative phrase under 60 characters.

Report the number of files written and list each task ID and title.
