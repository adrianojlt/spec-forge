# [ID] [Title]

Backlog: [relative path to the ideas backlog, e.g. ../ideas-backlog.md] (title and description: `### [ID]` there)
Status: [📋 Todo | ❓ Waiting answers | ✅ Scaffolded | ❌ Dropped]
Round: [n]
Confidence: ~[n]% [- what is still unresolved, required below 70%]
Updated: [date]
Brief: [only after the scaffold: relative link to ../../<project>/overview/<project>-brief.md]

---

## Findings

- [Fact from your repos, with a path or file:line: stack you use, code to reuse.]
- [Fact from the web, with the URL: prior art, a library or service, the limit or cost that matters.]

## Verdict

[Worth doing / not worth it. One paragraph with the reason.]

## Questions

### Q[n]. [One focused question]
Context: [why it matters, what it changes]
- A) [option] (Recommended: [reason])
- B) [option]
- C) [option]

Answer:

## Notes

[Write this section with no content; any text here makes the idea eligible. The user's free text: context, corrections, constraints that fit no question. Folded into Decisions on the next run.]

## Decisions

- Q[n] (round [r]): [question] -> [answer, and the option text if a letter or `rec` was given]
- Note (round [r]): [the user's note]

## Understanding

[Only when the stop test passes. Draft until the user answers `yes` to the confirm question.]
- Outcome:      [one line]
- User:         [one line - who benefits]
- Why now:      [one line - what changed]
- Success:      [one line - how we know it worked]
- Constraint:   [one line - the binding limit]
- Out of scope: [one line - what we are explicitly not doing]

## Project

[Only with the Understanding, same draft rule. The scaffold copies it into the brief and the part backlogs; it invents nothing beyond it.]
- Name:  [project] (folder `<specs root>/[project]/`)
- MVP:   [what the first usable version does, one or two lines]
- Stack: [per part or shared, with the finding or decision that set it]

### Parts

| Part | Repo | Prefix | Role |
|------|------|--------|------|
| [part] | [~/src/mine/<repo> or tbd] | [PREFIX] | [one line] |

### Contracts

- [part A] -> [part B]: [what crosses: API, file format, package, schema], owned by [part]

### Build order

1. [part] - [why first]

### Items

#### [part]
- 🟢 [first item title]
  - Outcome:      [one line]
  - Success:      [one line]
  - Out of scope: [one line]
- 📋 [Minor | Major]: [later item title] - [description]
