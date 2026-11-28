# Codex PR routing reminder

The `UserPromptSubmit` hook gives Codex a routing preference before it selects a PR tool. It recognizes the command-style `task-brief-to-pr` invocation and Codex skill mentions. Its output is advisory context scoped to requests that still need a new PR. The hook reads the current prompt from stdin and runs without network access or session state.

Generate the configuration from this checkout with Python 3.8 or later on macOS or Linux.

```sh
python3 hooks/task-brief-to-pr-prompt.py --config
```

Append the generated `UserPromptSubmit` hook group to the user-level Codex `hooks.json` to enable it across implementation repositories. Keep the existing hook groups. The generated command uses absolute paths to the Python interpreter and this checkout. Review and trust the new hook in Codex with `/hooks`.

The skill itself handles [bare invocations and Gitea discovery](../references/gitea-intake.md#resolve-the-source).
