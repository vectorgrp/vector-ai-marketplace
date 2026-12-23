---
name: use-diva-mcp-server
description: Use when working with the project or report open in CANoe.DiVa through the DiVa MCP server tools — overview of its tools, resources and prompts, ad-hoc lookups (test case details, comments, linked requirements, DTC details and stimuli, bus signals, system variables, VT-System templates and channels), single edits, and undoing AI-generated comments, requirement links and DTC stimuli. Trigger when the user mentions the DiVa MCP server or its tools, the user asks to look something up in the open DiVa project or report via AI, or to remove AI comments, AI requirement links or AI DTC stimuli ("show me DTC 0x…", "which comments does the report contain", "remove the AI comments again").
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Use the DiVa MCP Server

Look up and edit the project and report open in CANoe.DiVa with the DiVa MCP server tools. The
three guided workflows have their own skills.

## When to use

- Overview of what the server offers (lookup table below).
- Ad-hoc lookups or single edits: one test case, one DTC, a signal, comments, requirement links.
- Undoing AI-generated changes.
- **Not** for the guided workflows — one skill per DiVa MCP prompt:
  - `configure-diva-dtc-stimuli` — prompt `Configure_DTC_Stimuli`
  - `link-diva-requirements` — prompt `Link_Requirements_To_TestCases`
  - `analyze-diva-failed-test-cases` — prompt `Analyze_Failed_TestCases_And_Comment`

## Working with the user

- **Change only on explicit request.** Look up and explain freely; add, update, link or remove
  something only when the user explicitly asks for that change.
- **Confirm before removing all AI changes.** Before calling any `RemoveAll*` tool, ask the user
  whether they really want this and state the scope: it removes *all* AI-generated items of that
  kind in the whole report or project, including those from earlier sessions.
- **Comment text from the user is taken verbatim.** If the user dictates a comment, pass their
  text unchanged — the headline / `Analysis:` / `Recommended Actions:` structure is only for
  comments the AI writes on its own. Use the classification and action the user names, otherwise
  the defaults.

## Overview

- The DiVa MCP server only works while CANoe.DiVa is running with a project open (for report
  tools also the report). If the DiVa tools are missing or fail, ask the user to open DiVa and
  the project, then reconnect the MCP server in the AI application.
- The AI functionality requires a CANoe.DiVa license with AI support; without it the server
  offers no tools.
- Names in these skills are the names defined by the DiVa MCP server (e.g.
  `GetTestCaseDetails`); MCP clients may show them with a prefix.
- Before calling a DiVa MCP tool, read its description and parameter descriptions provided by
  the server — they define inputs, defaults and outputs.
- Test cases are the test cases of the report open in DiVa.
- Resources the client cannot read directly → `ReadResource` with the resource name;
  `resourceName='list'` returns all resource names with their descriptions.

## Steps — lookup

| Need | Tool / resource |
|------|-----------------|
| Details of test cases (by IDs, max 50, or by result via `filter`) | `GetTestCaseDetails` |
| All test cases with result and error summary | resource `GetTestCasesWithResult` |
| All comments of the report | `GetComments` |
| All requirements | resource `GetRequirements` |
| Requirements linked to test cases | `GetLinkedRequirements` |
| All DTCs with configuration status | `GetDTCConfigurationStatus` |
| All DTCs as a list (hex ID, description, included) | resource `GetDTCNumbers` |
| One DTC / its stimuli | `GetDTCDetails` / `GetDTCStimuli` |
| Usable stimulus types and their required fields | `GetStimulusTypes` |
| Find a bus signal, then its full metadata | `SearchBusSignals` → `GetBusSignalDetails` |
| Find a system variable | `SearchSystemVariables` |
| All system variables (path, name, data type, min/max, unit) | resource `GetSystemVariables` |
| Direction and sender node of bus messages and nodes | resource `GetBusSignals` — full network list, never for searching |
| VT-System templates and their channels | `GetAvailableVTTemplates` → `GetVTTemplateChannels` |
| All VT-System modules and their channels | resource `GetVTSystemChannels` |

Single edits (only on explicit request): `AddComment` / `UpdateComment`, `LinkRequirement`,
`AddDTCStimulus` → `SetDTCStimulusCriteria`.

## Steps — undo AI-generated changes

AI-generated changes are marked: comments carry the author `AI generated`, requirement links
`IsAIMapping=true`, DTC stimuli `AIGenerated=true`.

| Kind | Targeted | All AI-generated ones (confirm first) |
|------|----------|---------------------------------------|
| Comments | `RemoveComment` (test case ID + comment text) | `RemoveAllAIComments` |
| Requirement links | `RemoveRequirementLink`, `RemoveRequirementLinksBatch` | `RemoveAllAIRequirementLinks` |
| DTC stimuli | `RemoveDTCStimulus` (DTC hex ID + stimulus ID) | `RemoveAllAIDTCStimuli` |

- The `RemoveAll*` tools act on the whole report and project, not only on the latest changes.
- `RemoveRequirementLink(sBatch)` are not restricted to AI-generated links.
- `RemoveDTCStimulus`: if the removed stimulus was the last one, a new empty stimulus is created;
  if no enabled stimulus remains, the DTC is disabled.
- `RemoveAllAIDTCStimuli`: for each affected DTC without remaining configured stimuli, a new empty
  stimulus is added and the DTC is disabled.

## Notes

- Prefer batch tools (`LinkRequirementsBatch`, `RemoveRequirementLinksBatch`,
  `ConfigureDTCStimuliBatch`, `AddComment` with several IDs) over one call per item.
- Never load the full signal list (resource `GetBusSignals`) to find a signal — use
  `SearchBusSignals` with short terms (comma = AND).
