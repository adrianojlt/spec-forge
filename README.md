# spec-forge

Skill pack for **Claude Code**, **OpenCode**, and **Google Antigravity** implementing a staged, file-driven planning workflow: from a backlog item to committed code, with every step's state kept on disk.

Installation, compatibility and Windows notes: see [INSTALL.md](INSTALL.md).

## Project layout

The skills work on a per-project folder inside a specs repo, recommended structure:

```
ideas/         loose ideas for new projects, input of /incubate
  ideas-backlog.md
  items/       one file per incubated idea, written by /incubate
<project>/
  assets/      files the agents use: images, code, configs
  backlog/     the backlog, input of /refine
    <project>-backlog.md
    <project>-backlog-archive.md   full text of done and dropped items, moved by /refine
    proposals.md    written by /scout, decided by you
    proposals-archive.md   full text of decided proposals
    items/     one file per refined item, written by /refine
  overview/    context files for the agents, html overviews for humans
  features/    output of /plan-tasks and /orchestrate, one folder per feature
    <slug>/
      <p>-spec.md       /orchestrate only
      <p>-contract.md   /plan-tasks, when tasks share names or formats
      tasks/todo/  tasks/done/  tasks/feedback/
  prompts/     generic prompts, reused more than once
  tasks/       standalone tasks, not part of a feature
    todo/  done/
```

The skills never commit the specs repo. Asking the agent to commit and push the work of a backlog item also marks the item ✅ in the backlog and in its item file. Say "commit specs" to the agent, from any directory, to commit and push everything in it as `snapshot <date>` (both rules in `rules/global.md`, see [INSTALL.md](INSTALL.md#global-rules-install); the repo path is set there).

## The workflow

![spec-forge workflow](docs/diagrams/workflow.svg)

1. [`/incubate`](#1-incubate-a-new-project) (new projects only) refines a loose idea into a project brief and one seeded backlog per part.
2. [`/refine`](#2-refine-the-backlog) explores backlog items while you are away and asks its questions in a file. [`/scout`](#feed-the-backlog-scout) (optional) proposes new items for you to accept or reject.
3. [`/grilling`](#3-stress-test-an-idea) (optional) stress-tests an idea that is not in the backlog.
4. [`/implement`](#one-go-implement) turns a ready item into one commit. For something bigger, [`/plan-tasks`](#from-a-conversation-plan-tasks) turns a conversation or an item into task files, and `/execute-tasks` runs them with one commit per task. [`/orchestrate`](#with-a-spec-orchestrate) does the same with an interview and a spec first.
5. [`/graduate`](#5-after-the-feature) retires the feature folder once it ships.

Every step is also a skill you can run by hand.

### Language

The skills that write specs follow the language you write in: an idea in Portuguese gets Portuguese findings, questions, spec and tasks; an idea in English gets English. Each backlog item is judged on its own, and a file that already exists keeps its language. Text too short or mixed to tell gets English. `/scout` has no text of yours to follow, so it uses the language of `## Notes` in `proposals.md`, or English when it is empty.

Headings, field names and keywords (`Status:`, `rec`, `yes`) always stay in English, because the skills read them; so do task titles, which become commit messages. Code follows the codebase, not the spec. To override, say it when you run the skill: `/refine i=... id=MODB-3, write it in English`.

## 1. Incubate a new project

`/incubate` is `/refine` for ideas that are not a project yet: no codebase, maybe several repos. Ideas live in one backlog at the specs root, `ideas/ideas-backlog.md`, in refine's format with one `## Ideas` section and prefix `IDEA`. The question loop is refine's (item file, `Answer:` lines, `rec`, `## Notes`, `next`, explicit `yes`), but it explores your own repos (stack you use, code to reuse) and the web (prior art, libraries), and its questions shape a project: MVP, stack, parts with one repo each, contracts between parts, build order.

![incubate flow](docs/diagrams/incubate.svg)

When nothing is open it writes `## Understanding` and `## Project`. The run that folds your `yes` scaffolds the project, creating only new files, and marks the idea ✅ with a `Project:` line:

```
<project>/
  overview/<project>-brief.md        understanding, MVP, stack, parts, contracts, build order
  <part>/backlog/<part>-backlog.md   seeded items; the first one is 🟢
  <part>/backlog/items/<PREFIX>-1-<slug>.md   ready for /orchestrate
```

With a single part there is no `<part>/` folder: the backlog goes to `<project>/backlog/<project>-backlog.md`, the usual project layout.

If `<project>/` already exists, it writes nothing there and asks for another name in the item file. No repo is created and nothing runs the parts for you: create each repo and run its first item with `/orchestrate` in the brief's build order; later items go through `/refine`. A part's repo path can stay `tbd`: then run `/orchestrate` inside the new repo, without `c=`. `c=` on `/incubate` is not a new repo: it is where your existing repos live, explored for stack and reuse.

```
/incubate b=ai-mine-specs/ideas/ideas-backlog.md                  # all eligible ideas, up to 3 in parallel
/incubate b=ai-mine-specs/ideas/ideas-backlog.md id=IDEA-2 c=~/src/mine
/incubate b=ai-mine-specs/ideas/ideas-backlog.md i=notes/shopping-list.txt   # import a text file as a new idea, then refine it
next                                                              # same session: next round
```

## 2. Refine the backlog

`/refine` does the expensive part of a backlog item, the exploration, without you watching. For each item it reads the code, sizes the change, judges if it is worth doing, and writes the decisions it cannot make as questions in the item file. You answer there when you have time; the next run folds the answers in, until the item is ready to implement: in one go with [`/implement`](#one-go-implement), or with `/orchestrate`.

![refine flow](docs/diagrams/refine.svg)

**Backlog format.** One file, three sections (`Bugs`, `Minor`, `Major`), one heading per item. The backlog holds only your text; refine writes to `items/<ID>-<slug>.md` and links it with the `Item:` line.

```markdown
# MoDb Backlog

Prefix: MODB
Next id: MODB-7
Legend: 📋 todo | ❓ waiting answers | 🟢 ready | 🚧 in progress | ✅ done | ❌ dropped

## Bugs
### 📋 MODB-6 Search crashes on empty query
Typing a space and pressing search closes the app.

## Major
### ❓ MODB-3 Search for vidsrc alternatives
Item: [items/MODB-3-vidsrc-alternatives.md](items/MODB-3-vidsrc-alternatives.md)

Implement more than one source, so playback survives when vidsrc is down.

## Archived
- ✅ MODB-2 Adaptar layout para android box TV
```

**Archive.** Every run moves the ✅ and ❌ items to `<project>-backlog-archive.md`, next to the backlog, verbatim. Each leaves one line under `## Archived`, so IDs are never reused and `/scout` does not propose them again. The file every run reads stays small.

**Next id and order.** `Next id:` in the header is the ID to use for an item you add by hand; you can pass it to `id=` right away. Every refine run updates it and sorts each section highest ID first; `/scout` updates it when it promotes a proposal. The run also fixes what has only one possible fix: a repeated ID (the item with no item file and no `## Archived` line gets a new one, when only one of the two is like that), a missing status, `Item:` line or `## Archived`. Everything else is only reported, and items whose repeated ID could not be fixed are skipped until you fix it. Without `id`, a run does only this and the archive, then lists the items ready to process; `id=all` or specific IDs process them.

**Item file.** Findings (with `file:line`), tier, route, verdict, and up to 5 questions per round, each with options and one recommended. Answer with `Answer: rec` (the recommendation), a letter, or free text, or write context in `## Notes`. Answered questions move to `## Decisions`. When nothing is open, refine writes `## Understanding`; the item turns 🟢 only after `Answer: yes`. Best-practice answers ("scalable", "the standard way") are re-asked, and after 3 rounds without rising confidence refine asks you to step back.

**Next round.** Answer in the item files, then type `next` in the same session: refine runs again with the same arguments. Only the exact word `next` starts a run. With `id=all`, refine picks up every 📋 item and every ❓ item you answered, and skips the rest.

**Route.** `one go` by default: `/implement` works straight from the item file. `/orchestrate` only when the change has several parts worth delivering and reviewing separately, or is too big for one session. For a 🟢 item the report gives the command. An item that changes more than one repo goes through `/plan-tasks`: `/implement` and `/orchestrate` commit in one repo only.

**Auto.** `auto=yes` answers every question with its recommendation (`rec (auto)` in Decisions), loops the rounds in one run and confirms the Understanding as `yes (auto)`, so items reach 🟢 without you. It stops and leaves the item ❓ on a drop question, on the step-back question, or after 5 rounds. Add `mode=1` (one go, with `/implement`) or `mode=2` (`/orchestrate ... auto=yes` into `features/<slug>/` next to the backlog folder) to implement too, whatever `Route:` says. `auto=yes` needs `id`; `mode` needs `auto=yes`, and also stops on a security, public-API, deployment or CI touch. The item ends 🚧, also on a failure, which stays uncommitted; you review and set ✅. Never pushes.

**Branches and worktrees.** `mode` commits to the current branch of `c`. `branch=new` uses a new branch, `branch=worktree` a new branch in its own folder, `<c>-worktrees/<ID>-<slug>`. With several IDs or `id=all`, each item always gets its own worktree. They run one at a time, all from the same commit, and one failure does not stop the others. The report lists the files changed by more than one branch: see [Merging](#one-go-implement).

```
/refine i=MoDb/backlog/modb-backlog.md normalize=yes          # once: convert a backlog to the format above
/refine i=MoDb/backlog/modb-backlog.md                        # tidy only: fix IDs, archive, order, next id
/refine i=MoDb/backlog/modb-backlog.md id=all c=~/src/mine/modb   # all eligible items, up to 3 in parallel
/refine i=MoDb/backlog/modb-backlog.md id=MODB-3 c=~/src/mine/modb
next                                                          # same session: next round
/refine i=MoDb/backlog/modb-backlog.md id=all auto=yes c=~/src/mine/modb   # all eligible items to 🟢 on the recommendations
/refine i=MoDb/backlog/modb-backlog.md id=MODB-6 auto=yes mode=1 c=~/src/mine/modb
/refine i=MoDb/backlog/modb-backlog.md id=MODB-6,MODB-7 auto=yes mode=1 c=~/src/mine/modb   # one worktree per item
```

Read-only on the codebase, except `mode`. It writes only item files, the backlog archive and, in the backlog, status emojis, `Item:` lines, repeated IDs, the order of the items, `Next id:` and the `## Archived` ledger.

### One go: /implement

`/implement` takes a 🟢 item to one local commit, titled `<ID> <title>`, without spec or task files. A fresh subagent writes the code; the run then checks the result itself, as `/execute-tasks` does: the floor check of the diff, then the Definition of Done commands of `docs/principles.md` (without them, the test, build and lint commands the repo documents). On a failure nothing is committed. The item ends 🚧. It needs a clean tree in `c`, except with `branch=worktree`.

```
/implement i=MoDb/backlog/items/MODB-6-search-crash.md c=~/src/mine/modb                   # current branch
/implement i=MoDb/backlog/items/MODB-6-search-crash.md c=~/src/mine/modb branch=new
/implement i=MoDb/backlog/items/MODB-6-search-crash.md c=~/src/mine/modb branch=worktree
```

**Local config in worktrees.** A worktree has no git-ignored files. If the build needs some (`local.properties`, `.env`), list them in a `.worktreeinclude` file at the root of the code repo, in `.gitignore` syntax: only those are copied.

**Merging.** The runs never merge. Merge one branch at a time, or ask the agent to ("merge branch X"). Before each one after the first, bring the target branch into it, in its worktree, and run the tests again, even without conflicts: two branches can merge cleanly and still contradict each other. To reject an item, remove its worktree and branch.

### Feed the backlog: /scout

`/refine` explores ideas you already had; `/scout` brings them. It looks at an existing project through one lens and writes proposals with evidence to `backlog/proposals.md`, next to the backlog:

| Lens | Question | Evidence |
|------|----------|----------|
| `readiness` | Can agents work here unattended without doing damage? Tests, CI gate, deploy trigger, where the app writes, migrations, default credentials, agent-visible UI, fresh checkout. | commands run, config with `file:line` |
| `product` | What would make the app better for its users? | the app walked as a user, the data model, prior art on the web |
| `bugs` | What is already wrong today? | failure path traced through the code, reproduced when possible |

![scout flow](docs/diagrams/scout.svg)

Under each 💡 proposal write `Decision: yes` or `Decision: no <reason>`. The next run, with any lens or none, promotes `yes` into the backlog as 📋 (ready for `/refine`) and keeps `no` with its reason, so it is not proposed again. Decided proposals shrink to one line under `## Decided`; their full text moves to `proposals-archive.md`, so the file every run reads stays small. `## Notes` at the top of `proposals.md` steers every run (who the users are, what never to propose). Not sure about a proposal? `id=<proposal ID>` opens a live discussion of it: scout rechecks the evidence, answers your questions, edits the proposal when you ask, and records your `yes` or `no` from the chat. At most 5 proposals wait for a decision at a time. Run `readiness` first on a new project: the other lenses create work for agents.

**Auto.** `auto=yes` hands the proposals accepted in the run to `/refine ... auto=yes`, up to 🟢; add `mode=1|2` to implement them too. Only what you accepted goes ahead: proposals written by the same run stay 💡.

| Call | What goes ahead | Where `mode` implements |
|------|-----------------|-------------------------|
| `id=<proposal ID>` | that proposal; naming it counts as `yes` when `Decision:` is empty | current branch, or `branch=new\|worktree` |
| no `id`, with or without `lens` | every proposal with `Decision: yes` | always one worktree per item: bugs, then minor, then major |

```
/scout i=gymlog/backlog/gymlog-backlog.md lens=readiness c=~/src/mine/gymlog
/scout i=gymlog/backlog/gymlog-backlog.md lens=bugs          # from inside the code repo
/scout i=gymlog/backlog/gymlog-backlog.md                    # no lens: only fold your decisions
/scout i=gymlog/backlog/gymlog-backlog.md id=GYMLOG-P3        # discuss one proposal live, decide in chat
/scout i=gymlog/backlog/gymlog-backlog.md auto=yes mode=1     # every yes: backlog, refine, one worktree each
/scout i=gymlog/backlog/gymlog-backlog.md id=GYMLOG-P3 auto=yes mode=1 branch=new
```

Read-only on the codebase: it runs the project's own test and build commands, never starts the app against shared data, and never copies a secret.

## 3. Stress-test an idea

`/grilling` is a live interview, the synchronous version of `/refine`. One question at a time, each with a recommended answer and a confidence number; facts come from the code, decisions are yours. It stops when it can predict your next three answers, restates the understanding (outcome, user, why now, success, constraint, out of scope, decisions) and waits for an explicit yes ("sounds good" is not one). It starts nothing itself.

![grilling flow](docs/diagrams/grilling.svg)

Nothing is written unless you pass `o=`. A saved summary is a valid `/orchestrate` input, which then asks only about the gaps.

```
/grilling i=inbox/idea.md o=features/auth/auth-understanding.md
```

## 4. Build a feature

### From a conversation: /plan-tasks

Discuss the idea, turn it into tasks in the same session, then run them in a new one:

```
/conversation d=03                                             # discuss; nothing is written
/plan-tasks o=MoDb/features/user-info/ p=user-info             # same session: tasks, start file, contract
/clear
/execute-tasks i=MoDb/features/user-info/tasks/todo/user-info-start.md
```

`/plan-tasks` reads the conversation itself, so there is nothing to save first. It also takes a 🟢 item (`i=`). It writes one task for the whole work by default, and splits only when a part should be released or reverted on its own, the work crosses two repos or a server and its client, or it is too big for one run (more than ~15 files or ~15 Given/When/Then). Besides the task files, it writes:

- **Start file** (`<p>-start.md`), the only one you run: the order with the repo of each task, the decisions already made, the limits of the run, the final checks, and your steps afterwards (e.g. what to push first).
- **Contract** (`<p>-contract.md`), only when tasks share names or formats, such as an API between a server and an app.

It ends by listing the decisions it made that you had not settled, so you can correct them before the run. Running it again for the same feature, once the earlier tasks are done, continues the numbering with a new start file.

`one=yes` forces a single task in a single file, with no start file or contract: the task file also holds the repo, the decisions, the limits and your steps afterwards. Run it with `/execute-tasks i=<task file>`.

### With a spec: /orchestrate

`/orchestrate` takes an idea to committed code with two human gates: approve the spec, then confirm the task list and run options. With `auto=yes` (needs `i` and `o`) it asks nothing: interview gaps take its recommended answers, marked `(auto)` in the spec's Decisions, and both gates pass with the defaults. `/refine ... mode=2` calls it this way.

![orchestrate flow](docs/diagrams/orchestrate.svg)

```
/orchestrate i=MoDb/backlog/items/MODB-3-vidsrc-alternatives.md o=MoDb/features/vidsrc/ p=vidsrc
/orchestrate i=features/auth/auth-understanding.md o=features/auth/ p=auth c=/path/to/repo
```

- **Input** (`i=`): a ready backlog item, a `/grilling` summary, a draft, or the idea in chat.
- **Size first.** Trivial changes are sent back to be made directly. Small ones skip the interview and get one gate. Changes touching security or a public API are always standard. You can override the tier.
- **Spec** (`<p>-spec.md`): problem, goals, non-goals, decisions, codebase patterns and test commands, vertical slices with Given/When/Then, ordered by dependency with the riskiest first.
- **Tasks** (`/plan-tasks`): one file per slice in `tasks/todo/`, each carrying the patterns to mirror and commands to validate, so a fresh executor does not search for them. A slice is split when it touches more than ~5 files, needs more than ~5 Given/When/Then, spans two subsystems, or its title needs an "and". Existing task files are never overwritten without asking.
- **Manual checks:** what only you can confirm (another OS, a real device, a visual judgement) is kept out of the acceptance criteria and listed under `Manual checks` in the spec and the task. Agents skip them, they never block a task, and the final report lists them for you.
- **Gate 2** asks for executor (`task-execute` or `tdd`), review, verify and commit prefix; `go` takes the defaults. It also checks the working tree of the code repo is clean and, when the spec lives in that repo, offers to commit the spec and tasks.
- **Plan only:** stop at gate 2. Run `/execute-tasks` later.
- **Resume:** state is on disk, so a new run picks up at the first step whose output is missing.
- **Code repo:** `c=` is the repository where the code is written and committed; it defaults to the current directory. The spec and task files may live there or in a separate specs repo. The run never commits in the specs repo: that stays yours.

`docs/principles.md` in the code repo (`c=`), when present, is binding for `orchestrate` and the executors. Its `Definition of Done` (DoD) commands (full test suite, build, lint) run after every task, on top of the task's own `Validate`. Keep them fast: they run once per task.

### Execution: /execute-tasks

Runs task files unattended, one after the other: from a start file, a single task file written with `one=yes`, or as a range of numbers. With several tasks, each goes to a fresh executor subagent; the run then checks the result itself, so nothing is committed on the executor's word: a floor check of the diff (tests skipped, deleted or emptied, new suppression comments, stubs, loosened config fail the task), then the task's `Validate` and the DoD commands, judged by exit code. Optional review and verify run in a separate checker subagent. Each passing task gets one local commit.

With one task, the main agent implements it, so you can follow and correct it as it goes, and a fresh read-only subagent does the floor and scope checks and the optional review and verify. Start it in a new session (`/clear`), since the main agent keeps whatever context it already has. `/orchestrate` always uses an executor subagent.

![execute-tasks loop](docs/diagrams/execute-tasks.svg)

```
/execute-tasks i=features/auth/tasks/todo/auth-start.md
/execute-tasks i=features/auth/tasks/todo/auth-task-01.md                 # written with one=yes
/execute-tasks i=features/auth/tasks/todo/auth-task-01.md to=5 p=[auth]
/execute-tasks i=features/auth/tasks/todo/auth-task-01.md to=5 e=tdd r=yes v=yes c=/path/to/repo
```

| Arg | Meaning |
|-----|---------|
| `i` | the start file, a single task file written with `one=yes`, or the first task file of a range, in `tasks/todo/` |
| `to` | range only: last task number, inclusive (a number, not a count) |
| `e` | `e=tdd` uses `tdd` as executor (default `task-execute`) |
| `r` / `v` | `yes` runs `task-review` / `task-verify` after each task (default off) |
| `c` | range only: codebase root, where code is written, commands run and commits are made (default: current directory). A start file names the repo of each task, and a single task file its own |
| `p` | commit prefix, prepended verbatim plus one space |

- **Commits:** message is the task title (`# [auth-task-03] Add token expiry check` gives `[auth] Add token expiry check` with `p=[auth]`). No push, no branch, no PR.
- **Preflight** of a range refuses a dirty tree (each commit runs `git add -A`), unset git identity, or an inverted range.
- **Start file runs** can span several repos and accept your uncommitted changes: they are recorded at the start (`tasks/feedback/<start>-baseline.md`), never staged, and the run halts if a task touches one of those files. Each task's diff is also checked against its scope and the contract. At the end the start file moves to `tasks/done/` and the report gives your next steps. A single task file runs by the same rules, in its one repo.
- **Halt** on the first blocked task, leaving the working tree as is. Run the same command again to continue: done tasks are skipped. A range needs the tree cleaned first; a start file does not, but asks whose the new uncommitted changes are.

**Task state lives in files.** Each task has `Status:` (`Draft | Approved | Revise | Done | Blocked`), `Attempts:` and `Max attempts:`; the folder (`todo/` or `done/`) also signals state. The executor, the `Validate` run, `task-review` and `task-verify` each write a report per attempt to `tasks/feedback/` (`<task-id>-attempt-NN.md`, `-validate-NN.md`, `-review-NN.md`, `-verify-NN.md`) with a `verdict` and `failed_checks`. A retry fixes only the `failed_checks` of the latest failing report.

### Running steps by hand

Every stage of `/orchestrate` is its own skill:

```
/plan-tasks  i=features/auth/auth-spec.md o=features/auth/ p=auth
/task-execute i=features/auth/tasks/todo/auth-task-01.md     # implement, verify, move to done/
/tdd          i=features/auth/tasks/todo/auth-task-01.md     # same, test-first
/task-review  i=features/auth/tasks/done/auth-task-01.md     # read-only review report
/task-verify  i=features/auth/tasks/done/auth-task-01.md     # read-only Given/When/Then check
```

`/task-execute` and `/tdd` also work on standalone tasks in the project's `tasks/` folder.

## 5. After the feature

- **Pull request:** ask the agent to open it. The `pr` skill loads automatically and shapes the body (Summary visual, before/after Evidence from `tasks/feedback/`, Merge Danger). It does not push or create branches.
- **Retire:** once merged and stable, `/graduate o=features/auth/ p=auth` writes a one-page `auth-decision.md`, keeps your original draft, and moves the rest to `archive/`. Add `h=yes` for an `auth-decision.html` summary to read in a browser; on an already graduated feature it writes only the HTML.
- **Session end:** `/handoff o=sessions/2026-05-23-auth.md n="Begin auth-task-02"` writes a resumable session document.

## Reference

### Skills

| Skill | Input -> output |
|-------|-----------------|
| `incubate` | ideas backlog (+ idea IDs) -> `ideas/items/<ID>-<slug>.md`; on yes, `<project>/` brief + one backlog per part |
| `refine` | backlog file (+ item IDs) -> `backlog/items/<ID>-<slug>.md`, backlog statuses, done items to `<project>-backlog-archive.md` |
| `scout` | backlog file (+ lens or proposal ID) -> `backlog/proposals.md`; on yes, new 📋 backlog items (with `auto=yes` refined, with `mode` implemented) |
| `implement` | one 🟢 item file -> one commit, on the current branch, a new branch or a worktree |
| `grilling` | idea, plan or decision -> confirmed understanding (file only with `o=`) |
| `orchestrate` | idea, draft, item or summary -> spec, tasks, committed code |
| `plan-tasks` | conversation or 🟢 item -> task files, start file, contract (`one=yes`: one task file); approved spec -> task files |
| `execute-tasks` | start file, single task file, or first task file + last task number -> one commit per task |
| `task-execute` / `tdd` | one task file -> code (`tdd`: tests first), task moved to `tasks/done/` |
| `task-review` / `task-verify` | one task file -> review / Given/When/Then pass-fail report (read-only) |
| `pr` | branch commits (+ `tasks/feedback/`) -> PR body (model-invoked) |
| `graduate` | shipped feature dir + prefix -> `<p>-decision.md` (+ `.html` with `h=yes`), rest to `archive/` |
| `handoff` | session state -> resumable `sessions/<name>.md` |
| `project-principles` | project rules -> `docs/principles.md` in the code repo (`c=`): binding rules + DoD commands every task must pass |
| `conversation` | read-only Q&A -> `/plan-tasks` when you ask for the plan; on "save" `<o>.md` + `<o>-qa.md`, "save html" adds `<o>.html` |
| `improve-codebase-architecture` | current directory -> `architecture-report.md` (shallow modules, scattered concepts, tight coupling) |
| `detail-level` | `d=01`-`05` (no `d`: `01`) -> shorter chat answers; `more detail` expands one answer, `d=5` is off |
| `teach` | topic -> stateful learning workspace (lessons, learning records, references) |
| `angular-clean-code`, `react-clean-code` | Angular / React code -> review findings + safe refactors |
| `coding-principles`, `<lang>-coding-standards` | guidelines: generic, Java, Go, Rust, Swift, TypeScript, Python, Kotlin |

`sf-scheduler` (not a skill) runs tasks unattended while you are away: drop a task file in a watched folder or give it a `run-at`. See [sf-scheduler/README.md](sf-scheduler/README.md).

### Arguments

| Arg | Stands for | Used by |
|-----|-----------|---------|
| `i` | input file (incubate: an idea text file to import) | incubate, refine, scout, implement, grilling, orchestrate, plan-tasks, task-execute, tdd, task-review, task-verify, execute-tasks, conversation |
| `o` | output file or directory | all writing skills |
| `c` | codebase root: the repo with the code (default: current directory); for incubate, the root of your repos (default `~/src/mine`) | incubate, refine, scout, implement, orchestrate, plan-tasks, execute-tasks, task-execute, tdd, task-review, task-verify |
| `p` | prefix (filenames, task IDs) or commit prefix | orchestrate, plan-tasks, graduate, execute-tasks |
| `one` | write a single task for all the work, in a single file (`yes`) | plan-tasks |
| `e` | executor (`e=tdd`) | execute-tasks |
| `to` | last task number, inclusive | execute-tasks |
| `r` / `v` | run task-review / task-verify (`yes`) | execute-tasks |
| `h` | also write the HTML decision record (`yes`) | graduate |
| `d` | detail level `01`-`05` | detail-level, conversation |
| `n` | next-session purpose | handoff |
| `id` | backlog item or idea IDs, or `all`; refine: omit to only tidy the backlog; scout: one proposal ID | incubate, refine, scout |
| `b` | ideas backlog | incubate |
| `normalize` | rewrite the backlog into the canonical format (`yes`) | refine |
| `auto` | take every recommended answer, no gates (`yes`); scout: refine the accepted proposals that way | refine, scout, orchestrate |
| `mode` | implement after `auto=yes`: `1` one go, `2` orchestrate | refine, scout |
| `branch` | where to implement: `new` branch or `worktree` (default: current branch; several items: always `worktree`) | implement, refine, scout |
| `lens` | what to look for: `readiness`, `product` or `bugs` | scout |
