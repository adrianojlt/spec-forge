# [Project] Brief

Idea: [relative link to the idea item file, e.g. ../../ideas/items/IDEA-2-shared-shopping-list.md]
Created: [date]

---

## Understanding

- Outcome:      [from the idea]
- User:         [from the idea]
- Why now:      [from the idea]
- Success:      [from the idea]
- Constraint:   [from the idea]
- Out of scope: [from the idea]

## MVP

[What the first usable version does.]

## Stack

[Per part or shared, with the reason.]

## Parts

| Part | Repo | Prefix | Role | Backlog |
|------|------|--------|------|---------|
| [part] | [~/src/mine/<repo> or tbd] | [PREFIX] | [one line] | [relative link to the part's backlog: ../[part]/backlog/[part]-backlog.md, or ../backlog/[project]-backlog.md for a single part] |

## Contracts

- [part A] -> [part B]: [what crosses: API, file format, package, schema], owned by [part]

## Build order

Run each part's first item with `/orchestrate`, in this order; create the repo first. With a `tbd` repo, run it inside the new repo, without `c=`. Later items go through `/refine`.

1. [part] - [why first] - first item: [relative link to the part's backlog/items/<PREFIX>-1-<slug>.md]
