# PR delivery

Before pushing the task branch, [check the delivery head](#check-the-delivery-head), confirm that the required PR tools are available, and verify access to the target repository through a Magpie GitHub MCP read. Then push the checked SHA to the task branch. Repeat the delivery checks if the head changes. Follow the [local Magpie routing and stop rule](../SKILL.md#local-magpie-routing) throughout PR delivery.

In T3, link the full PR URL with `link_pull_request` immediately after creating, taking over, or pushing to a PR. Reuse the link when the tool creates it automatically.

## Organize tests

- Reuse existing tests, helpers, and real inputs where they cover the requirement. Add persistent tests for specific regressions that existing checks would miss or when the brief explicitly requires them. Use the implementation language and the project's native test framework by default. Follow an established repository harness where it already handles the workflow.
- Place unit tests with the implementation according to language conventions, for example in the corresponding Rust `src/` module under `#[cfg(test)]`. Use the project's integration tests for complete workflows through public entry points, for example in Rust `tests/`. When end-to-end acceptance depends on Release artifacts, exercise actual Release build outputs through the normal consumer in the project's integration harness. Let the workflows and distinct regressions determine the number of tests.
- Comment nontrivial inputs, invariants, and boundary cases so maintainers can see why the setup and assertions matter and what regression they catch. Write generated test files to scoped temporary directories and clean them up on success and failure. Run one-off verification programs in temporary storage and remove them after recording their results.

## Record validation evidence

Use the round's [taskbook audit record](experiment-results.md#extract-and-reuse), creating it at the specified path if needed. Keep the detailed results there, add missing evidence on resume, and cite it in the PR body.

Use `.audit/` for actual results, reproduction commands recorded as text, logs, summaries, and necessary non-executable evidence artifacts. Keep automated tests, implementation code, temporary scripts, and other executable verification logic out of `.audit/`, regardless of file extension or executable bit. Put durable regression checks in the project's test suite.

- Record the current taskbook's source SHA (the intake SHA for a local brief), the clarification SHA if applicable, the reviewed code SHA or SHAs, and the actual independent model and scope. Cite the taskbook history and user decisions used to establish which original goals remain active.
- Map each specified verification requirement and each active goal to its conclusion, source locations, and evidence. Identify the checks run in this round, the applicable evidence reused, any independent validation blocker, and unresolved findings or disputes. For a fix, retain the original result and record the independent recheck at its new code SHA.
- State whether this round's goals are complete and whether the full PR's active original goals are complete as two separate conclusions. List open original goals and any explicitly withdrawn or replaced goals with the decision source. Only supported `PASS` results count as independent verification. `FAIL`, `UNVERIFIED`, and `BLOCKED` leave the affected conclusion open. Primary-agent checks are recorded under their own source. An open PR can be delivered for user review with its outstanding validation made explicit.

## Check the delivery head

1. After committing audit evidence and cleanup, pin the delivery SHA. Compare the exact intake file list with the repository-relative paths from `git ls-tree --full-tree -r --name-only -z <delivery-sha>`. Verify every temporary import is absent. Inspect the PR diff for copies of the imported files at other paths. Check that the cleanup commit removes only temporary imports and preserves pre-existing files and permanent implementation and test paths.
2. Check the round diff against its scope. Compare the reviewed snapshot with the delivery SHA. If independent review was blocked, use the implementation SHA checked by the main agent and identify the blocker. Inspect new and changed tests and `.audit/` files in the PR against the rules above, including any files added after review. Remove any remaining temporary verification files and confirm their absence from the delivery tree. Revalidate affected requirements when code, tests, or supporting evidence changed. Use the existing [independent validation](review-prompt.md#select-the-reviewer) when an affected independent result needs a recheck.
3. Correct any delivery-tree violations and check the resulting SHA. Update the saved PR draft with that SHA, the changes since the implementation checks, and which results apply to delivery.

## Create a PR

Verify the repository, head, and base. Open a review-ready PR unless the brief requests a draft. On resume after uncertain creation, look up the head and base before retrying.

## Update an existing PR

1. Work on the original PR. Keep its base, title, and review status unless the brief asks to change them. Read the current body and conversation comments before publishing.
2. Look for `<!-- taskbook-revision:<intake-commit-sha> -->` in the comments. If this round has no archive comment, post one to the PR conversation. Outside the fold, put the marker and a short summary of the issues and their resolution. Inside `<details>` with `<summary>上一版 PR 说明</summary>`, place the previous PR body verbatim in a fenced code block. Use a fence longer than any run of backticks in the body. Label an empty body `上一版无正文`.
3. Confirm the archive comment exists before editing the body. Re-read the current body and compare it with the saved draft and archived text.
   - If it matches the saved draft, finish.
   - If it matches the archived text, replace it with the saved draft.
   - If it differs from both, preserve the concurrent edit and resolve how to incorporate it before updating.
4. On resume after an uncertain write, re-read the comments and body before deciding whether to retry.
