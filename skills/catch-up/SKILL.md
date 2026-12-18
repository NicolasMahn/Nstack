---
name: catch-up
description: Get Nicolas back into an old thread. Clears out work that is no longer needed, or brings it up to date and says where it stands. Use when Nicolas says "catch up" or "catch me up".
---

# Catch up

Nicolas is coming back to an old thread. Clear the work out if it is no longer needed. Otherwise bring it up to date and get him back into it with as little reading as possible.

This request lets you close this thread's own PRs and issues, rebase its branch, stop what this thread started, and settle the thread after a drop. It does not let you merge, or close a PR this thread did not open.

## Is the work still needed?

Fetch `origin` and check GitHub and the current default branch. What this thread remembers is old.

- Was our PR merged or closed in the meantime?
- Does the problem still exist on the default branch, or was it fixed, removed, or made pointless by newer code?
- Did another session get further with the same thing: a merged fix, or an open PR that is ahead of ours?
- Is it still worth his attention?

Drop only when the evidence is clear. On a close call, continue.

## Drop

1. **Close** this thread's open PRs, and the issues it opened that are now obsolete, each with a one-line reason. If another open PR replaces ours, leave the shared issue open for that PR to close.
2. **Clean up** what this thread started: dev servers, watchers, emulators, temporary branches. Stop each by the handle you recorded (a task ID, a PID after checking its command line, a branch name), never by port, process name or pattern. Delete the work branch and its worktree only when a merged or closed PR still holds the commits. Leave uncommitted files, and anything you cannot tie to this thread, where they are and name them. In T3 Code, call `unwatch_pull_request` if a PR is watched.
3. **Settle.** If every step worked, call `t3_thread_organize` with `action: "settle"` as your last tool call in T3 Code, then say in a line or two what you closed and why. If a step failed, say which and leave the thread open.

## Continue

Bring the work up to date with the `modernize` skill. This request covers its rebase and push. With no PR yet, rebase a clean local branch onto the latest base and leave uncommitted edits alone. If it finds the work obsolete after all, drop. If it says REWORK, do not push, and put the smallest rewrite into the summary.

Then leave the thread open and write a summary he can scan in 15 seconds. No commit log and no walk through the diff.

- **What this is:** one sentence on the problem and why it still matters.
- **Where it stands:** the PR or issue link, what is built, whether it was rebased or needs a rework, and the checks and reviews as they are now.
- **What is left:** one to three bullets, real blockers and remaining work only.
- **Next step:** one action or one decision, with your recommendation first.
