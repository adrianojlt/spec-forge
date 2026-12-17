# [Project] Proposals

Backlog: [relative path to the backlog, e.g. gymlog-backlog.md]
Archive: proposals-archive.md (full text of every decided proposal)
Legend: 💡 waiting decision | ✅ promoted to the backlog | ❌ rejected

How to decide: under each 💡 proposal write `Decision: yes` (optional note after it) or `Decision: no <reason>`. The reason keeps similar proposals away. The next `/scout` run folds the decisions; without `lens=` it only does that.

## Notes

[Write this section with no content. Yours, never edited by scout: who the users are, what to focus on, what never to propose.]

## Proposals

### 💡 [PREFIX]-P[n] [Title]
Lens: [readiness | product | bugs]
Kind: [Bug | Minor | Major]
Size: [trivial | small | standard] - [signal that set it; says so when it touches security, deployment or CI]
Confidence: [bugs lens only, omit the line otherwise: reproduced | traced | hypothesis]
Problem: [what goes wrong or is missing, and for whom]
Evidence:
- [file:line, a command with its exit code and time, or a URL]
Proposal: [the change, in 1-3 lines; bugs: the test that fails today]
Decision:

## Decided

- ✅ [PREFIX]-P[n] [Title] -> [backlog ID]
- ❌ [PREFIX]-P[n] [Title] -> [the Decision text, verbatim]
