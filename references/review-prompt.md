# Read-only independent review

Start independent review only at the user's explicit request. A taskbook verification section supplies evidence requirements. Share evidence within the scope the user authorizes for the requested review.

## Select the reviewer

Use the model the user requests. For a review request without a named model, use a native Codex subagent with the inherited GPT model.

- **GPT** uses Codex's native subagent tool (`spawn_agent`). Use the requested GPT model when specified and supported. Wait for the subagent's result.
- **DeepSeek or Qwen4** uses T3 `delegate_task` with `role: "review"`, `isolation: "shared"`, `target.providerInstanceId: "codex_magpie"`, and `target.options: {"reasoningEffort":"high"}`. Before the first T3 delegation in the thread, call `orchestrator_capabilities` to verify the route and model. For a family-only request, use the corresponding alias from the table. Include the target repository or PR and review stage in the task.

| Family | Reviewer | `target.model` |
| --- | --- | --- |
| DeepSeek | DeepSeek Flash | `nas/group/deepseek-flash` |
| Qwen4 | Qwen4-Max | `nas/qoder-cn/qmodel_latest` |

If the requested route, model, or setting is unavailable, report the blocker. Get the user's direction before switching tools or models.

Use `plan` to review a proposal before implementation, `diff` to review committed changes and test evidence, and `final` for a review of the delivery head. If the user asks for an implementation review without specifying a stage, use `diff`. Carry applicable results into delivery.

## Supply the evidence

- Send the prompt below and the completed INPUT in `spawn_agent.message` or `delegate_task.task` for the selected tool. Inline the full taskbook and evidence when they fit. Otherwise provide the absolute worktree root and index the full files at absolute paths for the reviewer to read. Include the original text of every applicable author question, counterexample and expected evidence, including referenced attachments, inline or through readable files. Identify each by source SHA, path, and section or item. If the brief supplies no independent validation questions, derive them from the goals and acceptance criteria and list them under `additional_questions`. For evidence containing credentials, supply a masked excerpt in place of the file or path. Record any resulting gap.
- For `plan`, supply the plan text or path. For `diff` or `final`, pin the PR base and the code snapshot. From the worktree root, compute their merge base and generate the PR diff with `git --no-optional-locks diff --no-ext-diff --no-textconv <merge-base-sha> <code-sha> --`. Use the full changed-file list to select evidence for scoped reviews and identify out-of-scope changes. Verify that the source and tests the model reads match the pinned versions. Supply the relevant baseline source when a question depends on previous behavior. For a cross-repository contract, include the actual producer and consumer entry points, artifacts and corresponding repository SHAs. Record a gap when a required version or artifact cannot be supplied.
- Include the active goals and user decisions, the original source text that supports them, relevant historical validation records, repo standards, and the primary agent's actual checks and outputs. Show which version, conditions, and behavior each check covers, and identify open checks.
- Include the skill's [test organization](pr-delivery.md#organize-tests) and [audit evidence rules](pr-delivery.md#record-validation-evidence) inline in `standards`. For implementation review, supply the intake SHA and exact imported file paths. When the review covers the delivery head, include the earlier reviewed SHA if available, the diff to the delivery SHA, and the [committed-tree checks](pr-delivery.md#check-the-delivery-head).

## Handle unavailable validation

- If Codex Auto-review rejects `delegate_task`, report the denial reason and follow the platform's approval response. For a tool, model, or evidence access blocker limited to independent validation, record `BLOCKED` for the affected requirements and continue unaffected work. Apply the [Gitea stop rule](../SKILL.md#gitea-access) to blocked Gitea operations.
- If a started review pauses for approval of a tool outside its scope, stop it using the selected tool's cancellation mechanism (`interrupt_agent` for a native Codex subagent or `task_cancel` for T3). Gather the missing evidence in the main thread. If the requested review still needs to be completed, start a fresh review through the same route with that evidence.

## Resolve findings

1. Check every result against the cited snapshot, source, original requirement, and evidence. Missing answers or unsupported conclusions remain `UNVERIFIED`, or `BLOCKED` when a concrete dependency prevented the check. Record primary-agent checks separately from independent results.
2. Fix substantiated findings within the authorized task scope and verify the fixes yourself. If the user's request covers an independent recheck, start a fresh review through the same route for the affected requirements at the new committed snapshot. Include the original requirements, the earlier finding and its evidence, and the changes or new evidence. Reuse unaffected results after checking applicability.
3. For disputed findings, retain both the primary agent's and reviewer's evidence and record the unresolved issue. Bring scope or requirement conflicts and out-of-scope fixes to the user. Keep the author requirements and acceptance criteria in the record.

## Delegate prompt

```text
Independently review the supplied plan or implementation according to the mode in INPUT. Your role is read-only. The main agent runs verification and tests and makes fixes. Start with the inline evidence and return the result directly when it suffices.

INPUT
mode: <plan | diff | final>
brief: <full current taskbook or absolute path, with taskbook source SHA>
scope: <repository or PR and plan or change scope>
worktree: <absolute checkout roots for evidence reads, or none>
active_goals: <current and earlier goals, source revisions, user decisions, and recorded withdrawals or replacements>
author_requirements: <verbatim questions, counterexamples and expected evidence with referenced attachments or readable paths, or none>
additional_questions: <derived or supplemental questions labeled with their source, or none>
snapshot: <plan text or path, or code SHA, comparison SHA, diff and any other repository SHAs>
intake: <intake SHA and exact imported file paths, or none>
files: <absolute paths and relevant ranges for briefs, decisions, source, tests and artifacts, or none>
standards: <applicable repository and skill standards excerpts or paths>
verification: <actual commands and results, historical evidence with its scope, and open checks>

When more evidence is needed, use tools only to read indexed files and directly relevant source under the supplied checkout roots. Follow references from the diff, imports, and indexed files. Read evidence by absolute path and use supplied masked excerpts for sensitive evidence. If evidence is inaccessible, return the supported results and name the specific file, symbol, or evidence in material_gaps.

In plan mode, assess how the proposal addresses the active goals and repository standards. Return an empty validation list.

In diff and final modes, trace each active goal and specified question from the normal user-facing entry point to the observed or source-supported behavior. Evaluate goals outside this round against their original requirements. For a cross-component or cross-repository contract, trace the real producer's output into the real consumer's normal entry point at the pinned versions. Identify any unverified link in that chain.

For implementation counterexamples, inspect the actual tests, their inputs and assertions, and any observed outputs. Explain whether the wrong implementation would satisfy those assertions. Cite the expected evidence from the brief, the source branch taken, and the relevant test or output. Passing tests support only the behavior their assertions cover.

Assess Spec and Standards independently.

Spec
- Check each acceptance criterion against the proposed or actual entry point for the selected mode. Find missing, partial, incorrect, or out-of-scope behavior.
- Trace callers and interfaces that affect failure paths, existing data, and compatibility.
- Cite the brief clause, location, trigger, and effect for each finding.

Standards
- Start with explicit repository rules. Cite the rule and change location for each violation.
- Check the supplied test rules against the plan or actual tests. Assess native language and framework, unit and integration placement, use of real inputs and normal entry points where the workflow requires them, distinct regression value, comments on nontrivial cases, and temporary-file cleanup.
- Inspect added or changed `.audit/` contents for compliance with the audit evidence rules. At an implementation snapshot, check that intake paths are kept separate from permanent changes. When reviewing the delivery head, verify import cleanup against the intake list and the committed tree. Inspect the audit and cleanup changes since the earlier reviewed snapshot, if any.
- Use Fowler's smells as heuristics. Focus on concrete maintenance or testing costs, and report each issue once per root cause.

For implementation validation, give each active goal and each assigned question or counterexample its own result, identified by its original label or source location. Cite the requirement source, reviewed implementation SHA or SHAs, source locations and supporting evidence. Distinguish observations, code-based conclusions and remaining gaps. Use PASS when evidence supports the requirement, FAIL when implementation or required verification violates it, UNVERIFIED when the evidence is insufficient, and BLOCKED when a missing tool, input, or environment prevents the check.

Return one JSON object:
{
  "spec": {"status": "clear", "findings": []},
  "standards": {"status": "clear", "findings": []},
  "validation": [
    {
      "requirement": "<goal or question and its source>",
      "status": "PASS|FAIL|UNVERIFIED|BLOCKED",
      "commits": ["<reviewed code SHA>"],
      "evidence": ["<source location, result or specific gap>"]
    }
  ],
  "material_gaps": []
}

Use clear, findings, or incomplete for each review axis. Findings have severity (blocking, major, or minor), location, basis, trigger, impact, and fix_direction. Report findings that affect delivery or justify a fix in this round. Include entries for assigned implementation questions even when evidence is missing.
```
