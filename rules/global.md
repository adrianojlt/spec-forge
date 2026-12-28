# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## Output data
- When reporting information to me, be extremely concise and sacrifice grammar for the sake of concision.

## Rules

- Never use em dashes (—) in any output. Use commas, periods, hyphens (-), or restructure the sentence.

## Git Commits
- Commit messages are a single title line only. No body or description.
- No references to Claude, Claude Code, Anthropic, Gemini, Antigravity, OpenCode, or any AI tool: no `Co-Authored-By` trailer, no "Generated with" line. The commit is authored by me only.

## Coding Standards
- If it is a Java project, always load and apply the `/java-coding-standards` skill before writing or reviewing any Java code.

## Global / project rules guardrail

`CLAUDE.md`, `AGENTS.md`, and `GEMINI.md` are for stable guidance only.

Never write volatile implementation details into `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`.
Never store file paths, current code structure, task progress, temporary notes, or refactor-sensitive details there.
Only store durable rules, conventions, and long-lived project facts.

If asked to update `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`, first filter the information:
- Stable and reusable -> may go into that rules file
- Temporary, specific, or likely to change -> must go somewhere else

If uncertain, do not add it to `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`.

## Long-Running Tasks
- During long refactors or multi-file edits, emit periodic progress notes so the session never goes silent. Verify with a compile/test run before reporting done.

## Remote Sessions
When asked about remote tasks or to run them, check `~/src/mine/ai-mine-specs/`.
Each app subfolder may have a `remote-tasks/` directory with `.md` task files.
To run tasks for an app: `sf-scheduler remote --root ~/src/mine/ai-mine-specs --app <app-name>`
If `sf-scheduler` is not on PATH, install it first: `pip install -e ~/src/mine/spec-forge/sf-scheduler`

## Backlog Items
When asked to commit and push work that implements a backlog item, after the push succeeds:
- Set ✅ in the item's heading in the backlog, and `Status: ✅ Done` in its item file.
- If the push fails, or part of the item is still missing, leave the status as is and say so.
- Do not commit the specs repo.

## Specs Snapshot
When asked to "commit specs", in `~/src/mine/ai-mine-specs/`, whatever the current directory:
- Check the changed files for secrets or large binaries. If any, stop and ask.
- `git add -A`, commit as `snapshot <YYYY-MM-DD>`, `git pull --rebase`, then `git push`. On conflict, stop and report.
- Do not summarize the changes or propose another message.
