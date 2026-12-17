---
title: Add a health-check endpoint
path: ~/src/mine/my-app
worktree: true
hours: "22:00-06:00"
max-runs: 1
provider: claude
permission-mode: acceptEdits
---

Add a simple `GET /healthz` endpoint that returns HTTP 200 with body `{"status":
"ok"}`. Follow the existing routing and handler conventions in the project, add
a test for it, and commit your changes on the current branch.
