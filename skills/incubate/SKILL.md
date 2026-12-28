---
name: incubate
description: "Unattended refinement of loose ideas for new projects. Explore your own repos and the web for each idea, write findings, a verdict and open questions (each with options and one recommended) to an item file the user answers later; a confirmed idea becomes a project: a brief plus one seeded backlog per part."
argument-hint: "b=<ideas-backlog.md> [i=<idea file>] [id=<ID,ID|all>] [c=<repos root>]"
disable-model-invocation: true
---

# incubate

## Purpose
`refine` needs a codebase; a loose idea for a new project has none yet, and may need several repos and several `/orchestrate` runs. `incubate` refines such ideas while the user is away, with the same asynchronous question loop as `refine`, but it explores the user's own repos (the stack they use, code to reuse) and the web (prior art, libraries) instead of one codebase, and its questions shape a project: problem, user, MVP, stack, parts with one repo each, contracts between parts, build order. When the user confirms, the same run scaffolds the project in the specs repo: a brief plus one backlog per part, whose first item is ready for `/orchestrate`.

```
idea (📋) in ideas/ideas-backlog.md
  -> incubate: findings, verdict, questions             -> ❓ (waiting answers)
  -> user writes Answer: lines in the item file
  -> incubate: answers -> Decisions, follow-ups         -> ❓ again
  -> incubate: nothing open -> Understanding + Project + confirm question -> ❓
  -> user answers yes
  -> incubate (same run): brief + part backlogs         -> ✅ (scaffolded)
  -> user, per part in the brief's build order:
       /orchestrate i=<part first item>                 (later items: /refine as usual)
```

## Inputs
- `$b` - the ideas backlog (e.g. `ai-mine-specs/ideas/ideas-backlog.md`). Required. Its folder's parent is the specs root `$r`, where projects are scaffolded.
- `$i` - a text file holding one idea to import. Optional. The idea is imported into `$b` (step 0) and refined in the same run.
- `$id` - comma-separated idea IDs (`IDEA-3,IDEA-5`) or `all`. Default `all`. Ignored on import: the run processes only the imported idea.
- `$c` - root of the user's repos to explore. Optional, defaults to `~/src/mine`.

## Ideas backlog format
`refine`'s canonical format (`refine/SKILL.md`, Backlog format) with one section, `## Ideas`, and prefix `IDEA`:

```markdown
# Ideas Backlog

Prefix: IDEA
Legend: 📋 todo | ❓ waiting answers | 🟢 ready | 🚧 in progress | ✅ done | ❌ dropped

## Ideas
### ❓ IDEA-2 Shared shopping list
Item: [items/IDEA-2-shared-shopping-list.md](items/IDEA-2-shared-shopping-list.md)

Phone app plus a small sync server, so the family edits one list.

### ✅ IDEA-1 Salary diff
Item: [items/IDEA-1-salary-diff.md](items/IDEA-1-salary-diff.md)
Project: [../salario/](../salario/)

Compare two salary offers net of taxes.
```
- Same rules as refine: one heading per idea, sequential IDs never reused, the backlog holds only the user's text, the item file `items/<ID>-<slug>.md` holds incubate's output.
- ✅ means "scaffolded into a project". The `Project:` line, right under the `Item:` line, links `<project>/`.

## Rules
- Read-only outside the specs repo: read, search, read-only shell commands in `$c`, web search and fetch. No edits, no builds, no repos created.
- Writes only: idea item files in `items/`; in the ideas backlog the status emoji, `Item:` and `Project:` lines of the processed ideas, and on import the new idea's heading and description; the imported idea file is never changed; and, at scaffold, new files under `$r/<project>/`. Never change an idea's title or description. The scaffold only creates files; it never overwrites one.
- The run is unattended. Never stop to ask in chat; every question goes to the item file.
- Facts come from `$c` and the web, each finding citing a path (`file:line` for code) or a URL; decisions are the user's. Never ask what `$c` or the web can answer, never answer your own question.
- Status transitions owned by incubate: 📋 -> ❓, ❓ -> ❓, ❓ -> ✅ only in the run that folds the user's yes to the confirm question and scaffolds the project, and ❓ -> ❌ only when the user answered yes to a drop question.
- Paths in file headers and links are relative to the file's own folder, never absolute. Repo paths of parts are written as the user writes them (e.g. `~/src/mine/shoplist-app`), or `tbd` while the user does not know yet; a `tbd` repo never blocks the stop test or the scaffold.
- Language: as `refine/SKILL.md`, Language, from the idea's title and description. The brief, the part backlogs and the first item files use the language of the idea's item file; their headings, field names and labels stay in English.

## Procedure

### 0. Import (only with `$i`)
Read `$i`. If it is empty, stop: nothing to import. The first non-empty line, without leading `#` and spaces, is the title; the remaining text, verbatim, is the description. If `$b` is missing or empty, write its base structure first (step 1). If `$b` already has an idea with that title, import nothing: report its ID and stop, so a rerun never duplicates an idea. Otherwise append `### 📋 IDEA-<n> <title>` (highest existing number + 1) and the description at the end of `## Ideas`. From here on `$id` is the new ID.

### 1. Select
Read `$b`. If it is missing, empty or whitespace only, write the base structure (title, `Prefix: IDEA`, `Legend:`, empty `## Ideas`) and stop (on import, continue with step 0). If it does not follow the format above, stop and tell the user what is off.

Eligible ideas: 📋, and ❓ whose item file has at least one `Answer:` filled or any text in `## Notes`. With `$id`, process only the named ideas; a named idea in another state is reported and skipped.

### 2. Incubate each idea
Run each idea as `refine/SKILL.md` step 2 does an item: same subagent and parallel rule (at most 3, each writes only its own item file, only the main run edits `$b`), same sub-steps, with these differences:

1. **Read.** Create the item file from this skill's `template.md`.
2. **Fold answers, confirm question, fold notes.** As refine. A note's fact is checked against `$c` or the web. A `yes` to the confirm question confirms both `## Understanding` and `## Project`: record it in `## Decisions` and return `scaffold` to the main run (step 3). A correction to either is folded like a note and step 7 is redone.
3. **Explore** `$c` and the web, instead of one codebase:
   - `$c`: the stack the user already uses for this kind of part (languages, frameworks, build tools, hosting), and code or projects to reuse. Cite `path` or `file:line`.
   - The web: prior art (existing apps or projects that already do this), libraries and services the parts could use, with the limit or cost that matters. Cite the URL.
   Write `## Findings`. A finding that settles a question removes it.
4. **Size and Route:** skip. A new project always goes through `/orchestrate`, part by part.
5. **Verdict.** As refine: worth doing, or not worth it (e.g. prior art already does it and the user could use it) with a drop question.
6. **Questions.** As refine (at most 5 per round, independent only, options with one recommended). Aim them at what the scaffold needs and the findings cannot settle: problem and user, MVP, stack, how the idea splits into parts (one repo each; its path is optional, recommend `tbd` unless the user named one), contracts between parts, build order, the project name, part names and prefixes, each part's first item.
7. **Stop test.** As refine, but write both `## Understanding` and `## Project` (the brief's draft, see `template.md`) from the backlog description and Decisions only. The confirm question becomes `Are the Understanding and the Project right?`, context `yes scaffolds the project; anything else is a correction`. **Floor:** as refine, with option A `/grilling i=<item file>`.
8. **Header.** Update `Status:`, `Round:` (+1), `Confidence:`, `Updated:`. No `Tier:` or `Route:`.

### 3. Scaffold (ideas that returned `scaffold`)
Only the main run scaffolds, after all subagents finish, one idea at a time. `<project>`, the parts, prefixes and items come from the item file's `## Project`. Each part has a part folder `<pf>` named `<n>`: `$r/<project>/<part>/` with `<n>` = `<part>` when there are two or more parts; `$r/<project>/` itself with `<n>` = `<project>` when there is only one, the same layout as any single-repo project.

1. **Check.** If `$r/<project>/` exists, write nothing under it. Add one open question to the item file: `$r/<project>/ already exists. Which name should the project use?`, context `the scaffold only creates new files`, open answer, recommended: `<project>-2` or a better free name. The idea stays ❓. On the next run, the answer is folded into `## Decisions`, the name is changed in `## Project` and the scaffold runs again in that run; the yes stands.
2. **Brief.** Write `$r/<project>/overview/<project>-brief.md` from `brief-template.md`: the idea's Understanding, MVP, stack, parts, contracts and build order, linking the idea item file and each part's backlog.
3. **Part backlogs.** For each part, write `<pf>/backlog/<n>-backlog.md` in refine's canonical format: title `# <Project> <Part> Backlog` (`# <Project> Backlog` for a single part), the part's `Prefix:`, `Legend:`, sections `Bugs`, `Minor`, `Major`. Seed the part's items from `## Project`, numbered from 1 in that order: the first item under `## Major`, 🟢, with its `Item:` line; later items 📋 under the section `## Project` gives them, title and description only.
4. **First item file.** For each part, write `<pf>/backlog/items/<PREFIX>-1-<slug>.md` from `refine/template.md`, so `/orchestrate` runs on it directly:
   - `Kind: Major`, `Status: 🟢 Ready`, `Round: 0`, `Tier: standard - first item of a new repo`, `Route: /orchestrate - adds the part's first module`, `Confidence:` the idea's, `Updated:` today.
   - `## Findings`: one line saying the repo is new and the item was scaffolded from the brief (linked), then the idea's findings that concern this part, with their citations.
   - `## Verdict`: worth doing, first item of the part, confirmed in the idea item (linked).
   - `## Questions`: `None open.` `## Notes`: empty.
   - `## Decisions`: `- Scaffolded from <IDEA-n> (round <r>): Understanding and Project confirmed with yes.` plus the idea's decisions that concern this part.
   - `## Understanding`: the item's Outcome, Success and Out of scope from `## Project`; User and Why now from the idea's Understanding; Constraint from the part's stack and the contracts it must honor. It must stand alone.
5. **Close.** In the idea item file set `Status: ✅ Scaffolded` and `Brief:` (relative link). In `$b` set the heading to ✅ and add the `Project:` line under the `Item:` line.

### 4. Update the backlog
For each processed idea set the status emoji in its heading (✅ scaffolded, ❓ open questions or waiting confirmation, ❌ drop confirmed) and add the `Item:` line right under the heading if missing.

### 5. Report
On import, first the new ID and that the idea file can now be deleted. Then one line per processed idea: ID, new status, number of open questions (`confirm` when the only one is the confirm question, `floor` when a step-back question was added, `name` when the project folder exists). Then the skipped ideas and why. For each ✅ idea: the brief path and, per part in build order, the repo to create (`git init <repo>`) and `/orchestrate i=<first item file> o=<pf>/features/<slug>/ p=<prefix> c=<repo>`. For a `tbd` repo, omit `c=` and say to create the repo and run the command inside it (`orchestrate` defaults `c` to the current directory). Later items go through `/refine i=<part backlog>`, with `c=<repo>` when known.

When at least one processed idea is still ❓, end the report with: `Answer in the item files, then type next here to run the next round with the same arguments.`

### 6. Next round
As `refine/SKILL.md` step 5: a message that is exactly `next` runs again from step 1 with the same `$b`, `$id` and `$c`, without `$i`. After an import, `$id` is the imported ID: `next` never imports again.

## Output
- `items/<ID>-<slug>.md` per processed idea, following `template.md`
- `$b` with updated status emojis, `Item:` and `Project:` lines
- Per scaffolded idea: `<project>/overview/<project>-brief.md`, and per part `<pf>/backlog/<n>-backlog.md` and its first item file (`<pf>` is `<project>/<part>/`, or `<project>/` for a single part)
