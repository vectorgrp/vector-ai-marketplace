---
name: analyze-diva-failed-test-cases
description: Use when failed test cases in the DiVa report open in CANoe.DiVa should be analyzed and commented through the DiVa MCP server — collects all failed test cases not yet commented by AI at once, determines the probable root cause using linked requirements and existing user comments, detects cascading failures, groups identical root causes strictly, classifies them (ECU, specification, environment or other issue) and adds structured comments marked as AI-generated. Trigger when the user asks to analyze, triage or comment failed DiVa test cases or test results ("analyze and comment the failed test cases", "comment on test case ID-231458", "analyze the failed test cases and comment on the result").
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Analyze and Comment Failed Report Test Cases via the DiVa MCP Server

Determine the probable root cause of every failed test case in the report, group identical root
causes strictly and attach one structured comment per root cause.

## When to use

- All failed (non-pass) test cases without an AI comment — the scope of the DiVa MCP prompt.
- Specific test cases: same steps with explicit IDs instead of `filter`
  (`excludeCommentAuthor` only works with `filter`; `detailLevel='complete'` adds all nested
  test steps).

## Working with the user

- **Write only on explicit request.** Add comments only when the user explicitly asks to comment.
  If the user only asks why test cases failed or to analyze them, present the analysis (steps
  1–3) in the conversation and do not write.
- **Plan only on request.** If the user asks to see a plan first, show the groups and comment
  texts after step 3 and wait for approval; otherwise comment directly.
- **Comment language:** before writing AI-authored comments, ask the user whether the comments
  should be in their own (local) language or in English — unless they already said so.
- **User-provided comment text is taken verbatim.** If the user dictates the comment, pass their
  text unchanged. The structure below applies only to comments the AI writes on its own.
- **Large reports:** if the single call returns more than the context can hold, take the failed
  test case IDs from resource `GetTestCasesWithResult` and call `GetTestCaseDetails` in chunks of
  up to 50 IDs; still finish the analysis of all chunks before writing.

## Prerequisites

- DiVa MCP tools available (see `use-diva-mcp-server`), report open.
- Before calling a DiVa MCP tool, read its description and parameter descriptions provided by
  the server — they define inputs, defaults and outputs.
- The same workflow is available as the DiVa MCP prompt `Analyze_Failed_TestCases_And_Comment`.

## Steps

Finish steps 1–3 for all test cases before writing any comment.

1. **Collect everything with one call:** `GetTestCaseDetails` with `filter='failed'`,
   `detailLevel='full'`, `excludeCommentAuthor='AI generated'` — errors with timestamps, linked
   requirements, existing comments and test steps. On `No report is currently loaded.`,
   `No failed test cases found.` or "all already have AI comments" → inform the user and stop.
   Then read resource `GetRequirements` (or `ReadResource`); if requirements are loaded, use them
   as context, especially to detect SpecIssues.
2. **Analyze each test case:**
   - Probable root cause from errors, test steps and linked requirements.
   - **User comments** (non-AI) may contain domain knowledge, known issues or earlier analysis:
     reference them and align the classification with them unless there is strong contrary
     evidence.
   - **Cascading failure:** check the chronological order. If a preceding step changed the ECU
     state (session change, security access, write operation, fault injection, reset) — or
     failed, e.g. the session could not be entered — later failures may be consequences. Say so
     explicitly; do not classify them as independent ECU issues unless the preceding action was
     expected to leave the ECU in a state where the later step should still succeed.
   - **SpecIssue** when the specification or requirement itself is likely wrong, ambiguous or
     contradictory — especially when the diagnostic description contradicts the linked
     requirement.
   - Classification: `EcuIssue`, `SpecIssue`, `EnvironmentIssue` or `OtherIssue`.
3. **Group** only when all hold: same error type (same NRC, same failure mechanism); same or
   closely related diagnostic service (same DID, same routine ID — never across unrelated
   services, even with the same NRC); identical mechanism, only parameters or conditions differ
   (sessions, security levels). When in doubt, keep them separate.
4. **Comment.** Per group one shared comment via `AddComment` with all test case IDs
   comma-separated and the same classification and action; per unique root cause one
   `AddComment` with a single ID. Reference linked requirements (UniqueId and Title), acknowledge
   user comments ("User comment notes: …"), distinguish cascading from primary failures, mention
   when the error occurs across multiple conditions.
5. **Summarize** analyzed test cases, groups formed, comments added and affected requirements.

## Comment format

For comments the AI writes on its own: headline (max 150 chars), blank line, `Analysis:`, blank
line, `Recommended Actions:` — lines separated by line breaks. Action: `ToDo`, `Review` (default)
or `None`.

Examples (comment text as it appears in the report):

```
NRC 0x31 on RoutineControl - ECU rejects request across multiple sessions

Analysis:
Multiple test cases covering requirement [REQ-042] 'RoutineControl availability' send RoutineControl (0x31) with different routine IDs and sessions, but the ECU consistently responds with NRC 0x31 (requestOutOfRange). The root cause appears to be that these routines are not implemented in the current ECU software version.

Recommended Actions:
Verify with the ECU supplier whether the affected routine IDs are supported. If the ECU behavior is correct, update requirement [REQ-042] and the test expectations accordingly.
```

```
NRC 0x22 on ReadDID after failed SecurityAccess - likely cascading failure

Analysis:
The ReadDID request for DID 0xF101 fails with NRC 0x22 (conditionsNotCorrect). However, the preceding SecurityAccess in step 3 already failed with NRC 0x35 (invalidKey), leaving the ECU in a non-authenticated state. The ReadDID failure is likely a cascading effect of the failed SecurityAccess rather than an independent defect. User comment notes: 'Known issue with seed-key DLL version'.

Recommended Actions:
Fix the SecurityAccess issue first (verify seed-key DLL configuration), then re-run the test. The ReadDID failure is expected to resolve once SecurityAccess succeeds.
```

## Notes

- Collect data with one `GetTestCaseDetails` call with `filter='failed'` — chunks only for large
  reports (see *Working with the user*).
- Corrections with `UpdateComment`; undo with `RemoveComment` or `RemoveAllAIComments` (ask the
  user first) — see `use-diva-mcp-server`.
