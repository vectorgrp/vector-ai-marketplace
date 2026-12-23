---
name: link-diva-requirements
description: Use when requirements loaded in the CANoe.DiVa project should be linked to the test cases of the DiVa report through the DiVa MCP server — coarse matching on the requirement and test case overviews, refinement of the candidates with their test steps, all links written in one batch; links only clear substantive correlations, precision over completeness. Trigger when the user asks to link, map or trace requirements to DiVa test cases or test results ("link the requirements to the test cases", "link the requirements with the DiVa test cases", "link all matching requirements to test case XY").
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Link Requirements to Report Test Cases via the DiVa MCP Server

A link means "this test case verifies this requirement". Link only on a clear, substantive
correlation between the requirement content (title, description) and the test case content
(name, description, test steps). When in doubt, do not link — a low number of links is expected
and correct.

## When to use

- All loaded requirements against all test cases of the report (the scope of the DiVa MCP
  prompt), or a few given test cases — same steps, restricted to their IDs.
- Removing links → `use-diva-mcp-server`.

## Working with the user

- **Write only on explicit request.** Create links only when the user explicitly asks to link.
  If the user only asks which requirements a test case covers or which would match, answer with
  the matches (steps 1–3) and do not write.
- **Plan only on request.** If the user asks to see a plan first, show the confirmed pairs with
  justification after step 3 and wait for approval; otherwise link directly.
- **Large reports:** if the overview data is too large for the context, process the test cases in
  chunks (IDs from `GetTestCasesWithResult`) and collect the confirmed pairs across chunks before
  linking.

## Prerequisites

- DiVa MCP tools available (see `use-diva-mcp-server`), project with requirements and its report
  open.
- Before calling a DiVa MCP tool, read its description and parameter descriptions provided by
  the server — they define inputs, defaults and outputs.
- The same workflow is available as the DiVa MCP prompt `Link_Requirements_To_TestCases`.

## Steps

The two phases keep the work within context limits.

1. **Overview.** Read resource `GetRequirements` (UniqueId, Title, Description,
   RequirementGroup) and resource `GetTestCasesWithResult` (Id, Name, Description, Result) — or
   `ReadResource` with these names. `No requirements loaded.` or `No report loaded.` → stop and
   inform the user.
2. **Coarse matching** on the overview data only: candidate pairs where the requirement clearly
   describes what the test case verifies. Most test cases have no matching requirement; keep only
   high-confidence pairs. Do not request details for all test cases.
3. **Refine.** `GetTestCaseDetails` for the candidate test cases only — IDs comma-separated in
   groups of up to 50, `detailLevel='condensed'` (test step summaries and already linked
   requirements). Keep a pair only if the test steps show that the test case verifies the
   requirement; remove uncertain pairs and skip requirements that are already linked.
4. **Link** all confirmed pairs with one `LinkRequirementsBatch` call (CSV
   `TestCaseId,RequirementUniqueId`).
5. **Summarize** every created link with a short justification why the correlation is clear. No
   clear matches → report that and create no links.

## Notes

- **Valid:** requirement "ECU shall respond to ReadDataByIdentifier 0xF190 with VIN" ↔ test case
  that sends ReadDataByIdentifier with DID 0xF190 and checks the response; requirement "DTC
  0x010203 shall be stored when supply voltage drops below 9V" ↔ test case that stimulates
  undervoltage and verifies DTC 0x010203.
- **Invalid:** both mention "voltage" but the test case checks a different function; requirement
  on a service (0x2E WriteDID) but the test case only reads the same DID (0x22 ReadDID);
  generic "diagnostics" requirement ↔ any diagnostic test case.
- Batch tools only — no individual tool calls per test case; do not maximize the number of links.
- AI-generated links are flagged `IsAIMapping=true` (see `GetLinkedRequirements`); undo with
  `RemoveRequirementLinksBatch` or `RemoveAllAIRequirementLinks` (ask the user first).
