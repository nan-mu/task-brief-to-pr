#!/usr/bin/env python3
"""Add advisory Codex context for explicit task-brief-to-pr invocations."""

import argparse
import json
from pathlib import Path
import re
import shlex
import sys


EVENT = "UserPromptSubmit"
COMMAND_LINE = re.compile(r"^task-brief-to-pr[ \t]*(?:\r?\n|$)")
COMMAND_WITH_SOURCE = re.compile(
    r"^task-brief-to-pr[ \t]+"
    r"(?:[^/\s:]+/[^/\s:]+:\S+|(?:/|\.{1,2}/|~/)\S+|\S+\.(?:md|zip|tar|tar\.gz|tgz))"
    r"(?=\s|$)"
)
SKILL_MENTION = re.compile(r"(?<![`\\$])\$task-brief-to-pr(?![A-Za-z0-9_-])")
SKILL_LINK = re.compile(r"\[task-brief-to-pr\]\([^\r\n)]*/task-brief-to-pr/SKILL\.md\)")
PR_CONTEXT = (
    "If this request invokes task-brief-to-pr for implementation and still requires "
    "a new GitHub PR, the invocation suggests a preference for local Magpie GitHub "
    "MCP creation. Consider that route before selecting the T3 PR creation tool. "
    "Apply the user's current instructions and the host tool policy. "
    "Reuse completed PR work from the recorded results."
)


def invokes_skill(prompt):
    prompt = prompt.lstrip()
    return (
        COMMAND_LINE.match(prompt)
        or COMMAND_WITH_SOURCE.match(prompt)
        or SKILL_MENTION.search(prompt)
        or SKILL_LINK.search(prompt)
    ) is not None


def print_config():
    command = shlex.join((sys.executable, str(Path(__file__).resolve())))
    config = {"hooks": {EVENT: [{"hooks": [{"type": "command", "command": command}]}]}}
    print(json.dumps(config, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", action="store_true", help="print the Codex hook configuration")
    args = parser.parse_args()
    if args.config:
        print_config()
        return

    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    if not isinstance(event, dict) or event.get("hook_event_name") != EVENT:
        return

    prompt = event.get("prompt")
    if isinstance(prompt, str) and invokes_skill(prompt):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": EVENT,
            "additionalContext": PR_CONTEXT,
        }}))


if __name__ == "__main__":
    main()
