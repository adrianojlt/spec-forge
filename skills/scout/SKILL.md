---
name: scout
description: "Unattended discovery for an existing project. Through one lens (readiness, product or bugs) explore the codebase, and for product the running app and the web, and write evidence-backed proposals to a proposals file next to the backlog. The user answers each with yes or no; the next run promotes yes into the backlog as todo items for /refine and keeps no, with its reason, so it is never proposed again. With id=, discusses one proposal live and records the decision. With auto=yes, the accepted proposals are also refined on the recommended answers, and with mode=1|2 implemented."
argument-hint: "i=<backlog.md> [lens=<readiness|product|bugs>] [id=<proposal ID>] [c=<codebase>] [auto=yes] [mode=1|2] [branch=new|worktree]"
disable-model-invocation: true
---

# scout

## Purpose
`refine` explores ideas the user already had. `scout` brings the ideas: it looks at the project through one lens, writes what it finds as proposals with evidence, and leaves the decision to the user. A `yes` turns a proposal into a backlog item; a `no` with its reason teaches the next runs what not to propose.

```
scout lens=<l>: proposals with evidence         -> 💡 in proposals.md
user writes Decision: yes | no <reason>
scout (next run, any lens or none): yes -> 📋 in the backlog, ready for /refine   -> ✅
                            no  -> kept with its reason, never proposed again -> ❌
with auto=yes: yes -> 📋 -> /refine auto=yes -> 🟢 -> mode=1|2 -> code in a branch
```

| Lens | Question | Evidence |
|------|----------|----------|
| `readiness` | Can agents work here unattended without doing damage? | commands run and their exit codes and times, config with `file:line` |
| `product` | What would make the app better for the people who use it? | the app as a user sees it, the data model, prior art on the web |
| `bugs` | What is already wrong today? | a failure path traced through the code, reproduced when possible |

Run `readiness` first on a new project: the other lenses produce work for agents, and that is only safe once the gaps it finds are closed.

## Inputs
- `$i` - the project's backlog, in `refine`'s canonical format (`refine/SKILL.md`, Backlog format). Required. The proposals file is `proposals.md` in the same folder; the project folder is the backlog folder's parent.
- `$lens` - `readiness`, `product` or `bugs`: one lens per run keeps each run focused. Optional: without it the run only folds the decisions (step 2) and reports, with no exploration.
- `$id` - one proposal ID (`GYMLOG-P3`). Optional: runs Discuss (below) on that proposal instead of the procedure, or Auto with `auto=yes`; `$lens` is ignored.
- `$c` - codebase root. Optional, defaults to the current working directory.
- `$auto` - `yes` to hand the proposals accepted in this run to `refine` in auto mode, up to 🟢 (see Auto). Omit to stop at the backlog.
- `$mode` - implement them too: `1` one go, `2` `/orchestrate`, as in `refine`. Needs `auto=yes`.
- `$branch` - where `$mode` implements, as in `refine`: `new` or `worktree`. Needs `$mode`. Without `$id` it is always `worktree`.

## Rules
- The run is unattended. Never stop to ask in chat; what needs the user goes into the proposals. The only exception is Discuss, which is a live session.
- Facts come from `$c`, from running the project's own commands, and (`product` only) from the web. Every proposal cites its evidence: `file:line`, a command with its exit code, or a URL. No evidence, no proposal.
- Writes only: `proposals.md` (new proposals, and the ledger line that replaces a decided one), `proposals-archive.md` (decided proposals, appended), and in `$i` the items promoted from a `yes` and the `Next id:` line. Never edit the user's text: `## Notes` and the `Decision:` lines are theirs, and the archive and ledger keep them verbatim. The only exceptions are the decision recorded by Discuss and the `yes (auto)` of Auto.
- `$c` stays as it was. Allowed: reading, searching, and running the project's existing test, build and lint commands, which only write build output that git ignores. Not allowed: editing or adding files in `$c`, installing dependencies or browsers, git writes. Compare `git status --porcelain` at the start and at the end; any difference goes into the report. What `refine` writes in Auto follows `refine`'s rules, not these: compare before handing over to it.
- Never touch shared or production data. Start the app only when the configuration of a fresh checkout, with no environment variables and no untracked config file, is fully local (in-memory or local database, no remote service); otherwise do not start it, and for `readiness` that is a finding. Never open production URLs and never log in with real credentials.
- Never copy a secret into a proposal or the report: cite where it is (`file:line`), not its value.
- Web searches (`product`) are generic ("workout logging app features"), never project code or private details.
- Proposal IDs are `<PREFIX>-P<n>`, with the backlog's `Prefix:`, sequential and never reused: the next one is the highest in `proposals.md`, ledger included, + 1.
- At most 5 proposals waiting for a decision (💡) in the file, across lenses. This run writes at most 5 minus the ones already waiting.
- Language: write the title and prose of new proposals in the language of `## Notes`; when it is empty or ambiguous, in English. An explicit request from the user wins. The rest is as `refine/SKILL.md`, Language: headings, field names, fixed values and keywords stay in English, and an edited proposal keeps its language.

## Proposals file
`proposals.md` next to `$i`, following `template.md`, kept small because every run reads it whole:
- `## Notes`: the user's steering (who the users are, what to focus on, what never to propose); every run reads it and never edits it.
- `## Proposals`: only the 💡 ones, waiting decision, each a full block, highest ID first.
- `## Decided`: one line per decided proposal, the memory of what the user wants and does not want: `- ✅ <ID> <title> -> <backlog ID>` or `- ❌ <ID> <title> -> <the Decision text, verbatim>`.

`proposals-archive.md`, in the same folder, holds the full block of every decided proposal, ✅ or ❌, newest at the end, under the title `# <Project> Proposals archive`. It is read only by Discuss, for a decided proposal; created on the first decision.

## Procedure

### 1. Check
With `$id`, go to Discuss, or to Auto with `auto=yes`. Otherwise refuse the run, saying why and changing nothing, when: `$i` is missing or has no `Prefix:` line (tell the user to run `/refine i=<backlog> normalize=yes`); `$lens` is given and is not one of the three; `$c` is not a directory. If `proposals.md` does not exist, create it from `template.md`: the project name is `$i`'s title without `Backlog`, `## Notes` and `## Proposals` are written empty.

### 2. Fold decisions
For each 💡 proposal with a filled `Decision:`:
- `yes`, with optional text after it: promote. Add `### 📋 <PREFIX>-<n> <title>` (highest backlog number, `## Archived` ledger included, + 1) to the `$i` section matching the proposal's `Kind:` (`Bug` -> `## Bugs`, `Minor` -> `## Minor`, `Major` -> `## Major`), above its first item: the new ID is the highest, and sections are highest ID first. Below it: the `Problem:` text, a blank line, the `Proposal:` text, any text the user wrote after `yes` as `Note: <text>` (the `(auto)` of Auto is not a note), and `Proposed by scout (<lens>): [proposals-archive.md](proposals-archive.md) <proposal ID>`. Set `Next id:` in `$i` to `<PREFIX>-<n+1>`, adding the line under `Prefix:` if missing. Then set the proposal to ✅ and add `Backlog: <PREFIX>-<n>` under its `Decision:` line. Any other fix in `$i` (order, repeated IDs) belongs to refine.
- `no`, with or without a reason: set it to ❌.

Then move each decided proposal: append its full block to `proposals-archive.md`, remove it from `## Proposals`, and add its line to `## Decided`.
- Anything else ("maybe", "later", a question): leave it 💡 and list it in the report as unreadable; only `yes` and `no` decide, or the same plain word in another language (`sim`, `não`).

Last, also when nothing was decided: if the blocks left in `## Proposals` are not highest ID first, sort them, moving each whole and verbatim, `Decision:` line included. Never sort `## Decided` or the archive.

### 3. Context
Read before exploring, so nothing proposed repeats or contradicts what is known:
- `## Notes` of `proposals.md`.
- Every item of `$i`, any status, and its `## Archived` ledger (refine's finished items; not the backlog archive); the 💡 proposals; and the `## Decided` ledger, with the reasons of the ❌ ones. Not the archive.
- The project folder's `overview/` (briefs, context files), and `$c`'s `README`, `CLAUDE.md`, `AGENTS.md`, `docs/principles.md`.

Without `$lens`, or when 5 proposals are 💡 after step 2, skip steps 4 to 6: the run only folded decisions.

### 4. Explore through the lens
Follow the lens section below. Collect candidates, each with its evidence.

### 5. Filter and rank
Drop a candidate that: has no evidence; repeats a backlog item, a 💡 proposal or a ledger line; falls under the reason of a ❌ line or a line in `## Notes`. Merge candidates only when the same change fixes all of them; sharing a file is not enough. Rank the rest (`readiness` and `bugs`: by the harm they prevent, data loss and production first; `product`: by value for the user over size) and keep as many as the cap allows.

### 6. Write
Add the new proposals at the top of `## Proposals`, following `template.md`, highest ID first. Number them from the lowest ranked up, so the best one has the highest ID and is read first. `Size:` uses the tier table in `orchestrate/SKILL.md` step 0, with the signal that set it. A proposal that touches security, deployment or CI is at least standard and says so in `Size:`, so the user and `/refine` know it needs a human review. `Kind:` sets the backlog section on promotion: `Bug` when something behaves wrongly or exposes data today, otherwise `Minor` for size trivial or small and `Major` for standard. `Confidence:` is written for the `bugs` lens only; omit the line otherwise.

### 7. Report
One line per decision folded (proposal ID, ✅ with the new backlog ID, or ❌), the unreadable decisions, and one line per new proposal (ID, kind, size, title). For `readiness`, the full check table below with each check's result, including the checks that passed. Then: the candidates the cap left out, one line each (later runs find them again once slots free up); any difference in `git status` of `$c`; any check that could not run and why. End with: `Write Decision: yes or no <reason> under each 💡 proposal in <proposals.md path>; the next scout run folds them.` When the cap stopped the exploration, say so first; without `$lens`, report the decisions folded and the proposals still waiting.

## Discuss (`id=`)
A live session on one proposal, for when its text is not enough to decide. Same Check as step 1 for `$i` and `$c`; refuse the run when `$id` is neither in `## Proposals` nor in `## Decided`. If `$lens` was given, say it is ignored.

By the proposal's state:
- ✅ or ❌ (in `## Decided`): show its full block from `proposals-archive.md` and change nothing.
- 💡 with a filled `Decision:`: fold that one proposal as step 2 does, and report it as step 7 does for a fold.
- 💡 with an empty `Decision:`: discuss, as below.

**Discuss.**
1. Restate the proposal in plain words: the problem, who it hits, the change, what it costs. Check each `Evidence:` line against `$c` again (and the web for `product`); say which still hold, and correct the ones that do not.
2. Answer the user's questions with facts from `$c` and the web; the rules on `$c`, data and secrets apply as in any run. Give your recommendation (yes or no) with the reason once, when the facts are on the table.
3. Edit the proposal's block only when the user asks for it: `Problem:`, `Proposal:`, `Kind:`, `Size:`, `Confidence:`, `Evidence:`, or the title (keep its ID). Show each change before writing it. Never edit another proposal, `## Notes`, or `$i` outside a promotion.
4. The session ends on the user's decision in chat. A message that starts with `yes` or `no`, about this proposal, is that decision: write it to the proposal's `Decision:` line in the user's words, then fold it as step 2 does. Anything else continues the discussion.

If the session ends with no decision, the proposal stays 💡 with the edits made; a later run, with or without `id=`, picks it up as usual. Discuss never explores for new proposals.

## Auto (`auto=yes`)
Takes the accepted proposals further in the same run. Nothing goes ahead without the user: a proposal counts as accepted by its `Decision: yes`, or by being named in `$id`. Proposals written by this run stay 💡.

**Arguments.** Check with step 1; on a failure refuse the run, say why, and change nothing. `$mode` is `1` or `2`, and without `auto=yes` is refused. `$branch` is `new` or `worktree`, and without `$mode` is refused. `branch=new` without `$id` is refused: there can be several items, and each needs a workspace of its own.

**With `$id`.** No live session. By the proposal's state:
- 💡 with an empty `Decision:`: write `Decision: yes (auto)`, then fold that one proposal as step 2 does.
- 💡 with a filled `Decision:`: fold that one proposal as step 2 does. A `no` or an unreadable decision ends the run there.
- In `## Decided`: change nothing. For a ✅, report the command that continues from its backlog item: `/refine i=<i> id=<backlog ID>` with this run's `c`, `auto`, `mode` and `branch`.

**Without `$id`.** The procedure runs as written, with or without `$lens`. The accepted proposals are the ones promoted by step 2 of this run.

**Hand over.** After step 6, run or skipped (with `$id`, after the fold), when at least one proposal was promoted: read and follow `refine/SKILL.md` with `i=<i> id=<the new backlog IDs> auto=yes`, plus `c=`, `mode=` and `branch=` when given; with `$mode` and without `$id`, always `branch=worktree`, also for a single item. The order of the IDs is the order of implementation: `Bug`, then `Minor`, then `Major`, and inside each the highest proposal ID first.

**Report.** Step 7, then the report of `refine`.

## Lens: readiness
Check each row in `$c`. Run what can be run; read the rest. A gap becomes a proposal; a pass is only reported.

| Check | Gap when |
|-------|----------|
| Tests | No automated tests for a part of the app (backend, frontend, CLI), or the suite fails on a clean checkout. Report the count and the time it took. |
| Fast checks | No lint or type check that runs in seconds. |
| Commands documented | Build, test and run commands are not written where an agent reads them (`CLAUDE.md`, `AGENTS.md`, `README`), or `$c` has no `docs/principles.md` with a `Definition of Done`. |
| CI gate | CI does not run the tests before a merge or a deploy (look for skip flags such as `-DskipTests`, `--passWithNoTests`, `|| true`). |
| Deploy trigger | A push or merge to a branch deploys to production with no gate a human passes. |
| Data target | The default run configuration points at a database or service on another host, so an agent starting the app writes to shared data. |
| Migrations | Schema migrations exist but no test applies them (e.g. migrations disabled in the test profile). |
| Default credentials | Accounts, passwords or keys created with fixed values in a profile that reaches production, or documented in the repo. |
| Agent-visible UI | The app has a UI and no end-to-end or browser test, so only a human can see whether a change works. |
| Fresh checkout | A new clone or worktree needs steps that are not written down (an untracked config file, a manual install, a fixed port). |

## Lens: product
1. **Who and why.** Take the users and their context from `## Notes`, the overview files and the README. If none says, infer it from the app, state the assumption in every proposal's `Problem:`, and the user corrects it with a `no <reason>` or in `## Notes`.
2. **Use the app.** When a browser tool is available and the app can start under the Rules, walk the main flows as that user and count steps, waits and dead ends. Otherwise walk them through the routes and components, and say so in the report.
3. **Data already stored.** What the data model records that the UI never shows or uses (history, trends, totals, records).
4. **Prior art.** Search the web for well-known apps of the same kind; a feature most of them share and this app lacks is a candidate. Cite the URLs.
5. **Taste.** ✅ items in `$i` and the ❌ lines of `## Decided` show what the user wants; propose in that direction.

Each proposal names the user problem, not only the feature.

## Lens: bugs
1. **Failure paths.** Network errors, expired sessions or tokens, empty and very large data, time zones and date parsing, double submits, long sessions, concurrent edits, permissions.
2. **Contradictions.** The client reads a field the server no longer sends, a validation on one side only, a rule enforced in one endpoint and not in its sibling, a comment or doc that the code contradicts.
3. **Proof.** For each candidate, trace the path from symptom to cause with `file:line`. Reproduce it when that needs no change to `$c` (a test command, a local request). `Confidence:` is `reproduced` (with the command and its output), `traced` (path read end to end, not run) or `hypothesis` (with what would confirm it). In `Proposal:`, describe the test that would fail today: it becomes the item's first acceptance criterion.

## Output
- `proposals.md` next to `$i`, following `template.md`: new 💡 proposals, decided ones marked ✅ or ❌
- `$i` with the items promoted from `yes` and `Next id:` up to date
