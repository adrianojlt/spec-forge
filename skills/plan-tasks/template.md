# [prefix-task-NN] [Task Title]

Source: [relative path to the spec or item from this task file, e.g. ../../auth-spec.md - never absolute; omit when the source is a conversation]
Contract: [relative path, e.g. ../../auth-contract.md - omit if the task uses none]
Date: [date]
Status: [Draft | Approved | Revise | Done | Blocked]
Attempts: 0
Max attempts: 3

---

**Purpose:** [One sentence: why this task exists and what it enables.]

**Depends on:** [task file names | none]

**Scope notes:**
- In: [what this task covers]
- Not in: [what is explicitly excluded from this task]

**Patterns to mirror:** [omit if there are none]
- [Convention]: `[path/File#symbol]` - [what to mirror or avoid]

**Acceptance criteria:**

Given [initial context or state]
When [action is taken]
Then [expected outcome]

Given [another context]
When [action]
Then [outcome]

**Validate:** [omit if there are none; run from the root of the task's repo, judged by exit code]
- `[command]` - [what it proves]

**Manual checks:** [omit if none; for the user, never run by an agent and never blocking Done]
- [What only a human can confirm: another OS, a real device, a visual judgement]

**Done:** [Specific completion condition the executor can check in the repo. Not "it works" but e.g. "login tests pass and an expired token gets a 401."]
