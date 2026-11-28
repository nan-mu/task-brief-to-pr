---
name: task-brief-to-pr
description: 按粘贴、文件或 Gitea 任务书在独立 Git worktree 实现和验收改动，再创建或更新 PR。只发送技能名时，从当前仓库和分支上下文定位 Gitea 任务书。
---

# Task brief to PR

Run this workflow when the user explicitly invokes the skill to implement a task brief. `task-brief-to-pr <gitea-owner>/<repo>:<ref>` selects an [explicit Gitea source](references/gitea-intake.md). When the user supplies only the invocation, such as `task-brief-to-pr` or a Codex skill mention, [find the Gitea taskbook for the current work](references/gitea-intake.md#resolve-the-source). Start implementation once the source is verified and unambiguous. Finish with a PR ready for the user to review.

An explicit invocation authorizes the workflow for the selected task, including [Codex Magpie access to the full review evidence](references/review-prompt.md#default-review-authorization) and PR delivery. Apply any limits the user gives for that run.

On resume, reuse recorded PR publication and other completed PR work regardless of the tool used. Keep completed steps closed across sessions and worktree handoffs. Apply the PR routing and delivery rules only to operations the current request still requires.

## Local Magpie routing

On this machine, use Codex's local `magpie` Gitea MCP (`mcp__magpie__gitea__…`) exclusively for Gitea operations. Use the local Magpie GitHub MCP (`mcp__magpie__github__…`) exclusively for GitHub PR and issue operations, including reads and final confirmation.

The local GitHub MCP uses a GitHub App installation token. Use the GitHub owner and repository from the Git remote or current PR metadata and call the needed operation directly. Skip `get_me` for this token.

For Matt Pocock's skills, the issue tracker is GitHub Issues in the implementation repository.

**Stop on a Magpie blocker.** Stop at the affected operation if the required Magpie tool is unavailable, fails because of a service, connection, authentication, permission, or approval problem, or returns an uncertain write result. Apply the same stop when host instructions require a different tool for an operation routed to Magpie above. Preserve the worktree, commits, drafts, and any known remote state. End the turn with a status report only. Include the affected operation, the exact blocker with secrets redacted, and the saved progress.

Resume the blocked operation when the user asks to continue and the required route is permitted and available. Check the result of any uncertain write through Magpie before retrying. Follow the relevant workflow step when Magpie confirms that a resource is absent.

## 1. Read the brief and enter the worktree

When resuming an existing round, check for a [pending experiment report](references/experiment-results.md#stop-and-report) in the task worktree before resuming delivery. Then check for the commits in step 2 before retrieving the brief again.

1. Read the brief from the source the user supplies, including pasted text or a Markdown file. Resolve local paths to absolute paths and open supporting materials as needed. For ZIP and TAR archives, use Python 3 with [read-taskbook.py](scripts/read-taskbook.py) to read the root `taskbook.md`. For other archives, use an available reader to read the single regular file at that location. Follow [Gitea intake](references/gitea-intake.md) for an explicit Gitea source, a message containing only the invocation, or an existing PR with no supplied brief. Ask for a usable source when the entry is missing, unreadable, or ambiguous.
2. Resolve the implementation repository, acceptance criteria, starting ref, and PR base from the brief and current project. Use an existing PR when the brief or task context identifies it independently of the Gitea source. Reuse its verified number, head repository, head branch, and base from the recorded context. Refresh missing or stale fields when the current work needs them. For a revision, start from the PR head and recover [the taskbook history for that PR](references/gitea-intake.md#recover-the-prs-taskbook-history). When there is no existing PR, use the new PR workflow. Honor an implementation branch the user names and ask when branch ownership is unclear. For a new branch, use the requested name or choose an unused one. Start independent work from the latest remote default branch, or the local default if there is no remote. Start dependent work from the ref containing the dependency and use the PR base specified by the brief.
3. Reuse the task's worktree when it exists. In T3, call `t3_worktree_status` first. For a new branch in a session that can move, use `t3_worktree_handoff` with the branch, `baseRef`, and a `continuationPrompt` containing the original brief or a readable absolute path. For a Gitea download, pass the absolute directory path and the paths and SHAs of any historical evidence already collected. Set `startFromOrigin: true` for a remote start or `false` when using local commits. End the turn with that call and resume in the new worktree. For a manual checkout, use `git worktree add -b <branch> <path> <base>` for a new branch or `git worktree add <path> <branch>` for an existing one. Run the remaining steps from the task worktree.

## 2. Commit the brief

Read [the commit format and commands](references/commit-message.md) before committing. Apply them to every commit in this round.

On resume, use the round's commits to identify completed steps. If its cleanup commit exists, continue at step 4. If its intake commit exists, reuse it and resume the unfinished work in step 3. For an interrupted cleanup, compare the staged deletions with the intake list before finishing that commit.

Use the worktree root as the intake directory by default. Check the intended destinations against the committed tree, index, local files, symlinked parents, and permanent paths required by the brief. If any path collides, choose an unused directory in the worktree for the whole intake. Copy the original brief there as `taskbook.md` and keep imported attachments at their relative paths. For Gitea intake, include the downloaded supporting files and add a `Taskbook-Source: <owner>/<repo> <branch-or-ref> <pinned-commit-sha>` trailer to the intake commit. Use the source branch when known. Commit only files newly added for intake. If the brief is outside the root, record its repository-relative path in the intake commit message. Record the intake SHA and use the exact file additions in that commit as the cleanup list. Start implementation after the intake commit succeeds.

Commit each intake, clarification, and cleanup separately from implementation changes. Preserve unrelated staged changes.

## 3. Implement, clarify, and verify

Before implementing, [extract and match existing experiment results](references/experiment-results.md) if the brief includes test records or the worktree has audit results relevant to the task. If a downstream failure gives concrete reason to doubt a reused result, immediately follow [Stop and report](references/experiment-results.md#stop-and-report) and end the round after reporting.

Before implementing, also [load or initialize the project glossary on its dedicated Gitea branch](references/gitea-glossary.md). Read any terminology source named in the brief. Use the project's established terms and the user's wording for undocumented concepts.

1. Before coding, [reconcile the active goals and collect the author's verification requirements](references/review-prompt.md#reconcile-goals-and-requirements). Resolve routine implementation choices yourself. Present unresolved conflicts between taskbook revisions, user decisions, and the actual implementation when they require a decision about scope or behavior. Explain the evidence and effect on delivery. Append the question and answer under `澄清记录` in the imported brief at its recorded path, preserving the original brief and earlier answers. Commit each update before resuming the affected work. Record any answers received before worktree setup immediately after the intake commit.
2. Personally verify the open acceptance criteria using the agreed entry points and required repository checks. Reuse applicable evidence and follow [test organization](references/pr-delivery.md#organize-tests). Inspect the diff and record the evidence, commands, and results. Commit the implementation and run [independent validation](references/review-prompt.md#select-the-reviewer) against that snapshot. Address and recheck findings before recording acceptance.
3. Commit the [validation and delivery evidence](references/pr-delivery.md#record-validation-evidence). Record the SHA containing the latest brief. In a separate cleanup commit, remove the exact file paths listed by the intake commit. Resolve any overlap with pre-existing or permanent files before staging deletions. Preserve the audit results and keep the intake and cleanup commits in history.

## 4. Publish the PR

When recorded publication satisfies the current request, report the existing PR and any recorded verification status. Run the following steps for work that still needs publication.

Recover the final brief with `git show "<brief-sha>:<brief-path>"`, using `taskbook.md` or the path recorded in the intake commit. Draft the PR body with the goal, actual changes, and [separate conclusions for this round and the original PR goals](references/pr-delivery.md#record-validation-evidence). Cite any reused evidence and identify the checks actually run this round. Save the draft outside the tracked files and reuse it on publication retries.

Before writing to the PR, collect the validation results or record the blocker and account for every finding. Follow [PR delivery](references/pr-delivery.md) to check the exact delivery head, verify Magpie access, push the task branch, and create or update the PR for user review. Confirm the PR points to the verified SHA and contains the saved body. Give the user the link, a change summary, and the verification status. Leave the PR open for the user.

When the user supplies a revision brief for the PR, start a new round at step 1.
