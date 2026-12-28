# [prefix-start] [Feature title]

Date: [date]
Status: [Todo | Done]
Source: [relative path to the item file - omit when the source is a conversation]
Contract: [relative path, e.g. ../../auth-contract.md - omit if there is none]

Run with: `/execute-tasks i=<this file>`

---

## Goal

[2-3 sentences: what the user has when every task is done.]

## Order

| # | Task file | Repo |
|---|---|---|
| 01 | `[prefix-task-01.md]` | `[absolute path of the repo]` |

## Decisions

Settled with the user. Do not ask about these again.

- [decision]
- Out of scope: [what the whole feature leaves out]

## Limits

[Omit if none. Only what is specific to these repos, for the run and every subagent:]
- [a command never to run, and why, e.g. a deploy script]
- [a file with secrets never to read, a shared database never to write to, a repo that is read-only]

## Final checks

Run once, after the last task:

- `[absolute path of the repo]`: `[command]`

## After the run

For the user, in this order. No agent does these.

1. [e.g. push the server first, because a push to master deploys it]
