---
name: refine
description: "Unattended backlog refinement. Explore the codebase for each backlog item, write findings, a verdict, a route (one go or orchestrate) and open questions (each with options and one recommended) to an item file the user answers later. With auto=yes it takes every recommended answer itself, and with mode=1|2 it also implements. Without id it only tidies the backlog (IDs, order, next id, archive). Also normalizes a backlog into the canonical format."
argument-hint: "i=<backlog.md> [id=<ID,ID|all>] [c=<codebase>] [auto=yes] [mode=1|2] [branch=new|worktree] [normalize=yes]"
disable-model-invocation: true
---

# refine

## Purpose
Capturing an idea is cheap; exploring it is the expensive part. `refine` does the exploration while the user is away: for each backlog item it reads the code, sizes the change, judges whether it is worth doing, and writes the decisions it cannot make as questions in the item's file. The user answers in the file when they have time; the next run folds the answers in and asks the follow-ups, until the item is ready to implement: in one go with `/implement`, or with `/orchestrate`.

```
backlog item (📋)
  -> refine: findings, verdict, route, questions   -> ❓ (waiting answers)
  -> user writes Answer: lines in the item file
  -> refine: answers -> Decisions, follow-ups      -> ❓ again
  -> refine: nothing open -> Understanding + confirm question  -> ❓
  -> user answers yes                              -> 🟢 (ready)
  -> Route: one go        /implement i=backlog/items/<ID>-<slug>.md
  -> Route: /orchestrate  /orchestrate i=backlog/items/<ID>-<slug>.md
```

It is `grilling` made asynchronous: same recommended answers, confidence, stop test, should-want check, floor and explicit confirmation, but questions are batched because nobody is there to answer one at a time.

## Inputs
- `$i` - the backlog file (e.g. `MoDb/backlog/modb-backlog.md`). Required.
- `$id` - comma-separated item IDs (`MODB-3,MODB-5`) or `all` (any case) for every eligible item. Omit to only tidy `$i`: Fix, Archive and Order run, no item is processed and `$c` is not read.
- `$c` - codebase root. Optional, defaults to the current working directory.
- `$auto` - `yes` to answer every question with its recommended option and loop the rounds in one run, up to 🟢 (see Auto mode). Omit to refine as below.
- `$mode` - implement after auto mode reaches 🟢: `1` one go with `/implement`, `2` `/orchestrate`, whatever `Route:` says (see Implement). Needs `auto=yes`.
- `$branch` - where `$mode` implements: omitted, the current branch of `$c`; `new`, a new branch; `worktree`, a new branch in its own git worktree. More than one item always uses worktrees. Needs `$mode`.
- `$normalize` - `yes` to rewrite `$i` into the canonical format (see Normalize). Omit to refine.

## Backlog format (canonical)
```markdown
# <Project> Backlog

Prefix: MODB
Next id: MODB-7
Legend: 📋 todo | ❓ waiting answers | 🟢 ready | 🚧 in progress | ✅ done | ❌ dropped

## Bugs
### 📋 MODB-6 Search crashes on empty query
Typing a space and pressing search closes the app.

## Minor

## Major
### ❓ MODB-3 Search for vidsrc alternatives
Item: [items/MODB-3-vidsrc-alternatives.md](items/MODB-3-vidsrc-alternatives.md)

Implement more than one source, so playback survives when vidsrc is down.

## Archived
- ✅ MODB-2 Adaptar layout para android box TV
```
- Sections: `Bugs` (something wrong to fix), `Minor` (simple idea), `Major` (complex idea), and last `Archived`, the ledger of finished items, written by refine (see Archive). Items are in order inside their section, highest ID first; the ledger keeps the order things were archived in.
- One heading per item: `### <status> <PREFIX>-<n> <title>`. The description below it is optional and as long as the user wants.
- IDs are sequential per project and never reused. A new item takes the highest number in the backlog, `## Archived` included, + 1.
- `Next id:`, right under `Prefix:`, shows that number to the user, for an item added by hand (`<PREFIX>-1` in a backlog with no items). It is stale once the user adds an item, until the next run: a run that needs an ID computes it, never reads it from this line.
- An ID of another shape (`CLIPX-BUG-1`) is compared whole, so it does not repeat `CLIPX-1`. It is never renamed, does not count for the highest number, and goes after the numbered items of its section.
- An item's block is its heading and every line up to the next item heading (`###` with an ID), the next of the four sections above, or the end of the file. Any other heading inside it is part of the description.
- One author per section. The backlog holds only the user's text (title and description). The item file `items/<ID>-<slug>.md` holds refine's output, plus the user's `Answer:` lines and `## Notes`; its link is the `Item:` line right under the heading.
- The status emoji is the only status of the item. Task files track task status; neither mirrors the other.

## Rules
- Read-only on the codebase: read, search, read-only shell commands. No edits, no builds that write, no tests that write. The only exception is Implement, with `$mode`.
- Writes only: item files in `items/`; in `$i` the status emoji and `Item:` line of the processed items, the fixes of step 1 (Fix), and the moves and `Next id:` of step 3 (Archive, Order); and the archive file. Never change an item's title or description; moves, the archive and the ledger keep them verbatim.
- The run is unattended. Never stop to ask in chat; every question goes to the item file. The only exception is normalize, which needs one confirmation.
- Facts come from the codebase; decisions are the user's. Never ask what `$c` can answer, never answer your own question.
- Status transitions owned by refine: 📋 -> ❓, ❓ -> ❓, ❓ -> 🟢 only when the user answered yes to the confirm question (or `yes (auto)` in auto mode), ❓ -> ❌ only when the user answered yes to a drop question, and 🟢 -> 🚧 only after Implement ran. ✅ belongs to the user.
- Paths in item file headers are relative to the item file's own folder, never absolute.

## Language
- Write the prose of the item file (findings, verdict, questions, options, decisions, Understanding) in the language of the item's title and description in the backlog. When that is ambiguous or too short to tell, use English.
- An item file that already has findings keeps its language. The user's answers and notes never change it.
- An explicit request from the user ("write it in English") wins over both. Pass it on to every subagent and delegated skill.
- Always in English, exactly as written here and in `template.md`, because the skills read them: section headings, field names and their fixed values, labels (`Context:`, `Answer:`, `Recommended:`, `Outcome:`), and keywords (`rec`, `yes`, `auto`). The fixed questions, such as the confirm question, are prose: translate them, but keep the keywords inside them.
- A plain yes or no in the file's language (`sim`, `não`) counts as `yes` or `no`.
- Never translate the user's text, quotes, code, commands or paths.

## Procedure (refine)

### 1. Select
Read `$i`. If it does not follow the canonical format (no `Prefix:`, items that are not `###` headings with an ID), stop and tell the user to run `normalize=yes` first.

**Fix.** Then fix in `$i` what has exactly one possible fix, on every run and for every item, whatever `$id` names. In this order:
1. **Repeated IDs.** Two items share an ID, or an item has the ID of a ledger line with another title. An item is *recorded* when it has an item file (its `Item:` line links it, or the file's `# <ID> <title>` is its title) or a ledger line (same ID and title). When exactly one of them is not recorded, change the ID in its heading to the highest number + 1. In any other case, or when you cannot tell whose the item file is, change nothing: those items are skipped by the whole run, Archive included (only Order still moves them), and reported until the user fixes the ID.
2. **Status.** An item heading with no status emoji gets 📋.
3. **`Item:` line.** An item without one, with exactly one `items/<ID>-*.md`, gets the line right under its heading.
4. **`## Archived`.** Create it, empty, as the last section if missing.

Anything else that is off (an `Item:` link to a missing file, two item files for one ID, an ID with another prefix) is only reported.

When `$id` names an ID that Fix just changed, process the renamed item if it is the only one of the two that is eligible, otherwise the one that kept the ID. If it is the renamed one, `$id` holds its new ID from here on, `next` included.

Eligible items: 📋, and ❓ whose item file has at least one `Answer:` filled or any text in `## Notes`. `id=all` processes all of them. With IDs, process only the named items; a named item in another state is reported and skipped. Without `$id`, process none: skip step 2 and go to step 3 (Archive, Order).

### 2. Refine each item
More than one item: process each in a fresh subagent when the host supports it, passing the item's heading and description, the item file path, `$c` and this skill's path. Run them in parallel, at most 3 at a time; items are independent and each subagent writes only its own item file. The subagent returns the new status; only the main run edits `$i`, after all subagents finish. Without subagent support, process the items one at a time in this context.

For each item:
1. **Read** the heading and description, and `items/<ID>-<slug>.md` if it exists. Create the file from `template.md` if missing; the slug is the title, lowercased, hyphenated, at most 5 words.
2. **Fold answers.** Move every answered question, with its answer, to `## Decisions`. `Answer: rec` accepts the recommended option. An answer that delegates without choosing ("whatever", "you decide") is not an answer: re-ask it with two concrete options. A *should-want* answer is not folded either: best-practice talk ("scalable", "clean architecture", "modern"), deference to convention ("the standard approach"), or "I should probably...". Re-ask it with the user's answer quoted and the line "If you didn't have to justify this to anyone, what would you actually want?". Unanswered questions stay open.
   **Confirm question.** `yes` confirms the Understanding: record it in `## Decisions` and the item is ready. A vague approval ("sounds good", "looks fine") is not a yes: re-ask it, adding "Anything you'd refine?". Any other answer is a correction: fold it like a note and redo step 7.
   **Fold notes.** Each entry in `## Notes` is the user's fact or decision. Check a fact against `$c` and correct `## Findings`; if the code contradicts it, keep the note and add a question showing both. Move each note to `## Decisions` as `Note (round <r>): <text>`, then leave `## Notes` empty. A note that contradicts an earlier decision is not resolved by refine: open a question with both as options.
3. **Explore** `$c` for what the item touches. Write `## Findings` as facts with `file:line`. For a bug: the path from symptom to cause, and the root cause or ranked hypotheses with the evidence for each.
4. **Size** with the tier table in `orchestrate/SKILL.md` step 0 (trivial, small, standard). Write it to `Tier:` with the signal that set it.
   **Route.** `one go` by default, also at tier standard: `/implement` does it straight from the item file, without spec or task files. `/orchestrate` only when the change has several parts that are worth delivering and reviewing separately, or is too big for one implementation session. The number of files, a new dependency, contract or schema, or a security touch is not a reason by itself. Write it to `Route:` with the signal that set it, and append `(provisional)` while the item has open questions.
5. **Verdict.** Worth doing, not worth it, or trivial (make the change directly, skip `orchestrate`). One paragraph, with the reason. If not worth it, add a drop question with that as the recommended answer.
6. **Questions.** Write the decisions the item still needs, most decisive first, at most 5 per round. Only questions that are independent of every open question; one whose answer depends on another waits for the next round. Each question has context (why it matters), 2-4 options with exactly one marked `(Recommended: <reason>)`, and an empty `Answer:` line. When options do not fit, ask open and still give a recommended answer.
7. **Stop test.** Passes when there are no open questions and you can predict the user's reaction to the next three questions you would ask. Then write `## Understanding` (Outcome, User, Why now, Success, Constraint, Out of scope; Out of scope is mandatory) from the backlog description and Decisions only. It must stand alone: `orchestrate` reads the item file, not the backlog. Then add the confirm question as the only open question: `Is the Understanding right?`, context `yes marks the item ready; anything else is a correction`, no options and no recommended answer (`rec` does not apply). The item is ready only after a `yes` (step 2).
   **Floor.** From round 3, if `Confidence` did not rise over the header's previous value, the questions are not converging. Put a step-back question first: "<n> rounds and I still can't predict your answers; something foundational is missing", with options A) answer live with `/grilling i=<item file>` and write the result in `## Notes` (Recommended: one question at a time converges faster than batched rounds), B) rewrite the item's description in the backlog, C) drop the item.
8. **Header.** Update `Status:`, `Round:` (+1), `Tier:`, `Route:`, `Confidence:` (0-100%; below 70% add one line naming what is unresolved), `Updated:` (today).

### 3. Update the backlog
For each processed item set the status emoji in its heading (🟢 Understanding confirmed, ❓ open questions or waiting confirmation, ❌ drop confirmed) and add the `Item:` line right under the heading if missing.

**Archive.** Then move every item of `$i` whose heading is ✅ or ❌, processed or not, so the file every run reads holds only open work. Runs on every refine run, also when no item was processed or `$id` names other items. For each, in file order:
1. Append its block, verbatim, to the archive file: `<backlog file name>-archive.md` in `$i`'s folder (`modb-backlog.md` -> `modb-backlog-archive.md`), newest at the end. Create it on the first move, titled `# <Project> Backlog archive`. Its `Item:` links stay valid: same folder.
2. Remove the block from its section in `$i`.
3. Append `- <status> <ID> <title>` to `## Archived`.

The archive is never read by refine; item files of archived items stay in `items/`.

**Order.** Last, also on every refine run:
1. Sort the blocks of `## Bugs`, `## Minor` and `## Major`, each section on its own, highest ID first. Text between the section heading and its first item stays there. Never sort `## Archived` or the archive file. Move blocks by line range with a shell command, never by retyping them, and check that the file has the same lines before and after, only in another order.
2. Set `Next id:` to the highest number + 1; add the line under `Prefix:` if missing.

Fix and Order write only what is off: a tidy backlog with nothing to process or archive is left untouched.

### 4. Report
One line per processed item: ID, new status, tier, route, number of open questions (`confirm` when the only one is the confirm question, `floor` when a step-back question was added). Then the skipped items and why (waiting answers, not eligible, not found, repeated ID), and the IDs archived by this run. Then what Fix and Order changed, one line each: an ID change as `<old ID> -> <new ID> <title>`, saying which of the two items was processed when `$id` named the old one, and adding, for an item with a `Proposed by scout` line, that `proposals.md` still shows the old ID; the sections sorted; the new `Next id:`. Then the problems found and not fixed, with what the user has to do. Without `$id`, then list the eligible items (ID and title, saying which ❓ have answers waiting to be folded) and end with the command that processes them, ready to paste: `/refine i=<i> id=all c=<codebase>`, with `$c` when it was given; with no eligible items, say so instead. Next step for 🟢 items, by route:
- one go: `/implement i=<item file> c=<codebase>`, with `$c` when it was given; add `branch=new` or `branch=worktree` to keep it off the current branch.
- /orchestrate: `/orchestrate i=<item file> o=features/<slug>/ p=<prefix>`. Without a spec: `/plan-tasks` with the same arguments, then `/execute-tasks` on the start file it writes.
- An item that changes more than one repository, whatever its route: the `/plan-tasks` command above, because `/implement` and `/orchestrate` commit in one repository only.

When at least one processed item is still ❓, end the report with: `Answer in the item files, then type next here to run the next round with the same arguments.`

### 5. Next round
In the same session, a message that is exactly `next` starts the next round: run again from step 1 with the same `$i`, `$id` and `$c`. Any other message is not a run; answer it as a normal chat message.

## Auto mode (`auto=yes`)
For items where the user would take the recommendations anyway. The procedure above runs with these changes; everything not named here is unchanged.

**Arguments.** Check before step 1; on a failure refuse the run, say why, and change nothing. `auto=yes` without `$id` is refused: there is no item to process. `$mode` is `1` or `2`, and without `auto=yes` is refused. `$branch` is `new` or `worktree`, and without `$mode` is refused. With `$mode` and an `$id` that is `all` or a list, `$branch` is `worktree` also when omitted, and `new` is refused: each item needs a workspace of its own.

**Eligible.** 📋, and every ❓ item. Drop, step-back and confirm questions are never answered by `rec (auto)`: an item with one of them open and unanswered is skipped as waiting answers.

**Rounds in one run.** Per item, step 2 folds the user's answers and notes as written there. Each round then runs steps 3-8 as written. At the end of a round whose stop test did not pass, and when no stop below applies, every open question is answered with its recommended option and moved to `## Decisions` as `Q<n> (round <r>): <question> -> rec (auto): <option text>`, and the next round starts at step 3, in the same run. There is no `next` and no ❓ waiting for the user between rounds.

**Stops.** The item stays ❓ with that round's questions open, unanswered by `rec`, and the report names the reason, when:
- the round wrote a drop question (step 5): `rec` would drop an item nobody has read the reason for;
- the floor added a step-back question (step 7): its recommended answer needs the user;
- 5 rounds of this run pass without passing the stop test;
- with `$mode` only: the stop test passes but the change touches security or a public API (as listed in `orchestrate/SKILL.md` step 0), deployment or CI. The confirm question stays open, its context naming the touch; the user answers it as in a normal run.

**Confirm.** When the stop test passes, record `Q<n> (round <r>): Is the Understanding right? -> yes (auto)` in `## Decisions` and set the item 🟢.

**Report.** As step 4, with `auto` and the number of rounds of this run per item, and the stop reason for each item left ❓. Without `$mode` the run ends there: the user implements the 🟢 items by hand from the report.

## Implement (`mode=1|2`)
Runs after step 3, on the items of `$id` that this run left 🟢. Unattended: never ask in chat, never push, never merge, never set ✅.

**Several items.** One at a time, never in parallel: tests may share a port, a database or a device. Follow the order of `$id`; for `all`, the order of the backlog, top to bottom. Every worktree starts from the same commit of `$c`, so no item sees the code of another. A failed or refused item does not stop the run: go on to the next.

**mode=1, one go.** Read and follow `implement/SKILL.md` with `i=<item file>`, and `c=<c>` and `branch=<branch>` when they apply. It checks, implements, validates, commits and sets the item 🚧. When it refuses, the item stays 🟢.

**mode=2, orchestrate.**
1. With `$branch`, create the workspace as `implement/SKILL.md` steps 1 and 2; `<work>` is the folder it gives. When it refuses, the item stays 🟢. Without `$branch`, `<work>` is `$c`.
2. Read and follow `orchestrate/SKILL.md` with `i=<item file> o=<project>/features/<slug>/ p=<ID> c=<work> auto=yes`, with absolute paths. `<project>` is the folder that holds the backlog's folder, so `features/` sits next to it; `<slug>` is the item file's slug.
3. When orchestrate ends, complete or halted, set the item 🚧 in `$i` and in the item file's `Status:`. With `branch=new`, go back to the original branch only when it completed.

**Report.** Per item, in the order they ran: its line from step 4, the mode, the outcome (the `implement` report, or the orchestrate final report), its branch and worktree folder, and on a failure the reason and where the uncommitted work is. Then the items not implemented and why. With more than one branch, list the files each one changed (`git diff --name-only <start commit> <branch>`) and mark those changed by more than one: they need care when merging. Next step: review the work, merge one branch at a time as in `implement/SKILL.md` (Merging a branch), then set ✅ yourself.

## Normalize (`normalize=yes`)
Rewrite `$i` into the canonical format without losing text.

**Empty file.** If `$i` is empty or whitespace only, write the base structure and stop: title `# <Project> Backlog` with the project folder name, `Prefix:` (step 1), `Next id: <PREFIX>-1`, `Legend:`, and the empty `## Bugs`, `## Minor`, `## Major`, `## Archived` sections, in the order of the canonical format. No confirmation: there is no text to lose. Report the prefix used.

1. **Prefix.** Use `Prefix:` if present; otherwise propose the project folder name, uppercased, letters and digits only (`MoDb` -> `MODB`).
2. **Map.** Map headings at any level to `Bugs`, `Minor`, `Major`; a heading that fits none, or an item that sits under the wrong one, is listed for the user. Turn every item into a `###` heading with an ID, in file order, done items included (the next refine run archives them); keep an existing ID. Items without a status become 📋. `## Archived` and its ledger lines stay as they are, last; their IDs count when numbering. Write `Next id:` under `Prefix:`, the highest number + 1. Repeated IDs and the order are left to the next refine run.
3. **Gather the user's text.** Text that belongs to an item (continuation lines, a separate `### <item>` section, anchor-link lists) goes verbatim under its heading. An item file with a `## Idea` section (older format) gives that text back to the backlog: move it under the heading, remove the section from the item file, and add the `Item:` line.
4. **Leftovers.** Every original line must end up in the backlog or an item file. Lines that are none of these (stray legends, notes) are listed; propose where each goes.
5. **Confirm.** Show the new backlog, the item files changed, and the leftovers with their proposed place. Write only after an explicit yes; fold in corrections and show again.

Normalize never refines. Report the files written.

## Output
- `items/<ID>-<slug>.md` per processed item, following `template.md`
- `$i` with updated status emojis and `Item:` lines, ✅ and ❌ items moved to the `## Archived` ledger, sections in order and `Next id:` up to date (normalize: rewritten)
- `<backlog file name>-archive.md` next to `$i`, with the full blocks of the archived items
