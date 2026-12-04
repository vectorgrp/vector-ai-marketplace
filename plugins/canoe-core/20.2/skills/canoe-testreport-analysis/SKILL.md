---
name: canoe-testreport-analysis
description: >-
  Use when: analyzing CANoe test reports (.vtestreport files), finding failing,
  erroneous or inconclusive tests, investigating test failures, adding comments or
  reassessing verdicts, navigating the test tree hierarchy, searching for
  activities or steps within test cases, summarizing test results.
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"

---

# CANoe Test Report Analysis

## Tree Structure

Test reports are organized as hierarchical tree structures where nodes represent different levels of testing organization:

- Nodes are identified by unique aliases (e.g., `TestCase<37>`, `TestUnit<1>`)
- **Root Node**: The test report root (represented by empty alias)
- **TestUnit**: Top-level container for tests
- **TestSequenceList / TestCaseList**: Collections of sequences or cases
- **TestSequence**: Logical grouping of test cases (can only contain TestCases, no other containers; may include activities mixed between test cases)
- **TestGroup**: Container for logical grouping of tests, similar to TestFixture but without preparation and completion sections
- **TestFixture**: Container with preparation and completion sections (analogous to setup and teardown)
- **TestCase**: Individual test execution units (leaf nodes)
- **SkippedTestCase**: Test case not selected to run — not executed, no investigation needed.
- **ConcurrentTestCase**: Test case implemented as a parallel observer running concurrently.
- **Activities**: Detailed events and steps within test cases, accessed via `CANoe_TestReport_SearchActivities`, not via tree-node tools
- `CANoe_TestReport_GetTreeNodeChildren` returns **direct children only** — recurse for full traversal.

## Verdict System

Test execution outcomes use a standardized verdict system:

- **Pass**: Test executed successfully with expected results
- **Inconclusive**: Executed but results were insufficient to determine Pass or Fail — often due to missing data or ambiguous conditions. Investigate like failures.
- **Fail**: Test did not meet expected results
- **Error**: Test execution encountered an error or exception
- **None**: Did not produce any meaningful result — does not mean the element was not executed.
- **Undefined**: Used for activities that do not bear any verdict or tests that were not executed (distinct from None).

Severity order: **Error > Fail > Inconclusive > Pass > None** — parent nodes inherit the worst-case verdict of their children.

### Verdicts and Propagation

- Individual test case verdicts (which may be reassessed) propagate up to parent containers
- A sequence fails if any contained test case or activity fails
- Error verdicts have higher severity than failures
- The verdict (potentially reassessed from TestRunVerdict) reflects the overall outcome at each level

### Semantics of Verdict Properties

| Concept | Meaning |
|---------|---------|
| **Verdict** | Current outcome — may be a reassessment overriding the original run result |
| **TestRunVerdict** | Original verdict from the test run, preserved even after reassessment |

Search on `Verdict` for the current state; search on `TestRunVerdict` for the original run outcome.

Reassessed test cases have `IsReassessed = true`. When investigating, always report both the original `TestRunVerdict` and the reassessment justification alongside the current `Verdict`.

`CANoe_TestReport_ReassessTestCases` accepts only: `None`, `Pass`, `Inconclusive`, `Fail`, `Error`.

## Timestamp Semantics

- `BeginTimestamp` / `EndTimestamp` — **seconds since measurement start**; use for relative time comparisons within a session.
- `BeginDateTime` — ISO wall-clock time; use for absolute time context.

## Tool Selection

| Goal | Tool |
|------|------|
| High-level statistics and verdict counts | `CANoe_TestReport_GetSummary` |
| Find nodes matching criteria across the whole report | `CANoe_TestReport_SearchTreeNodes` |
| List all direct children of a known node | `CANoe_TestReport_GetTreeNodeChildren` |
| Fetch a specific node by alias | `CANoe_TestReport_GetTreeNode` |
| Inspect step-level events inside test cases | `CANoe_TestReport_SearchActivities` |
| Fetch a deferred property indicated by a hint | `CANoe_TestReport_GetTreeNodeRelatedData` |
| Annotate test objects with notes | `CANoe_TestReport_AddComments` |
| Override a verdict with justification | `CANoe_TestReport_ReassessTestCases` |

**SearchTreeNodes vs GetTreeNode and GetTreeNodeChildren**: Prefer `CANoe_TestReport_SearchTreeNodes` when you need filtered results (by verdict, title, time window, etc.) across the report. Use `CANoe_TestReport_GetTreeNode` and `CANoe_TestReport_GetTreeNodeChildren` for full recursive traversal, or when you need to enumerate all direct children of a specific node without filtering.

**Getting the Containing Tree Node for Results from SearchActivities**: When using `CANoe_TestReport_SearchActivities` without a specific scope, use `CANoe_TestReport_GetTreeNode` with the `ContainingTreeNode` alias included in the result to inspect the owning tree node.

## Workflows

### Report Overview and Failing Tests

```
1. CANoe_TestReport_GetSummary
   → understand scope, total counts, which verdicts occur
2. CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase",
     jsonCriteria: Verdict=Fail OR Verdict=Error)
   → collect aliases of failing test cases
3. For each failing alias:
   CANoe_TestReport_SearchActivities(containingNodeAlias=<alias>,
     jsonCriteria: Verdict=Fail OR Verdict=Error)
   → pinpoint which step caused the failure
```

### Investigate a Time Window

```
1. CANoe_TestReport_SearchActivities(containingNodeAlias="",
     jsonCriteria: BeginTimestamp ≤ T_end AND EndTimestamp ≥ T_start)
   # Finds all activities whose execution overlaps [T_start, T_end] (seconds)
2. CANoe_TestReport_GetTreeNode(<parent alias from activity result>)
   → identify the owning test case
```

### Full Hierarchy Traversal

```
1. CANoe_TestReport_GetTreeNode(nodeAlias="")  → root node
2. CANoe_TestReport_GetTreeNodeChildren(parentNodeAlias=<root alias>)
3. Recurse into each child with GetTreeNodeChildren
   Skip subtrees whose verdict is better than what you are looking for, or whose element type contains "Skipped" — only skip when certain no relevant content is nested there.
4. When GetTreeNode returns a property with a deferred hint:
   CANoe_TestReport_GetTreeNodeRelatedData(nodeAlias=<alias>, relation=<hint value>)
```

### Find All Non-Passing Tests

```
1. CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase",
     jsonCriteria: Verdict=Inconclusive OR Verdict=Fail OR Verdict=Error)
   → all test cases that did not pass, with their aliases and verdicts
```

Note: Supply all three as separate criteria entries for the `Verdict` property — same-property criteria are OR-combined automatically.

### Find Tests by Keyword or Topic

```
1. CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase",
     jsonCriteria: Title Contains "<keyword>")
   → matching test cases with their aliases and verdicts
2. Optionally for each result:
   CANoe_TestReport_SearchActivities(containingNodeAlias=<alias>,
     jsonCriteria: Verdict=Fail OR Verdict=Error)
   → step-level detail for the matched tests
```

### Overall Result and Major Issues

```
1. CANoe_TestReport_GetSummary
   → note which non-pass verdicts appear and their counts
2. CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase",
     jsonCriteria: Verdict=<each verdict that appears in the summary that is not Pass or None>)
   → collect all non-passing test cases
3. For each test case:
   CANoe_TestReport_SearchActivities(containingNodeAlias=<alias>,
     jsonCriteria: Verdict=<matching verdict>)
   → activities that caused the outcome
4. Classify and summarize the root causes
```

### Investigation and Documentation

```
1a. By topic:  CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase", jsonCriteria: Title Contains "<keyword>")
1b. By verdict: CANoe_TestReport_SearchTreeNodes(treeNodeType="TestCase", jsonCriteria: Verdict=Fail OR Verdict=Error)
   → identify test cases of interest; collect their aliases
   → use whichever search is appropriate; combine both if needed with separate calls
2. CANoe_TestReport_SearchActivities(containingNodeAlias=<alias>, ...)
   → gather step-level detail for each
3. think about common root causes, patterns, and findings, classify them
4. CANoe_TestReport_AddComments(
     aliasListJson=["TestStep<25>", "Command<112>"],
     commentText="Investigated: <classified finding>")
   → document analysis on any class of relevant elements in one call
5. consider reassessing verdicts for any test cases where test case activities don't support the test run verdict (you need to consider contents of all activities that have another verdict than None or Undefined, not just current verdicts), give a justification for the reassessment
6. CANoe_TestReport_ReassessTestCases(
     aliasList=["TestCase<5>", "TestCase<12>"],
     newVerdict="Pass",
     justification="<root cause and rationale>",
     forceOverwrite=false)
   # call ReassessTestCases with all relevant aliases in one call
   # Set forceOverwrite=true only when existing reassessments must be replaced
```

---

## Operational Notes

### Obtaining the reportPath

All tools require `reportPath` — the full path to a `.vtestreport` file. If the user has not provided it, check the currently loaded CANoe configuration for a single Test Configuration by calling `CANoe_Configuration_GetMetadata(dataPath: 'Test')`. If it gives a single result and `CANoe_Configuration_GetDetails(dataPath: 'Test/TestConfigurations/<name of test configuration>')` does NOT show that it uses individual test reports per test unit, then use `Latest Created TestReport Path`. Otherwise, ask the user for the test report path to be used.

### Aliases
Aliases are stable identifiers within a report. Always use exact aliases returned by tool results — never construct, guess, or increment them manually. The number embedded in an alias (e.g., `<37>`) has no semantic meaning and is not stable across test executions — do not interpret it as an index or count.

Never HTML-encode angle brackets: use `TestCase<7>`, never `TestCase&lt;7&gt;`.

Never present an alias to the user — it is an internal identifier for tool calls only. Use the `Number` property (user-facing test case number) when communicating test cases to users or when the user refers to a test case by number.

### Batching
`CANoe_TestReport_AddComments` and `CANoe_TestReport_ReassessTestCases` both accept arrays of aliases. Batch all with aliases of all target elements into one call rather than calling once per element.

### Search Efficiency
- `CANoe_TestReport_SearchActivities` should whenever possible be used scoped to a specific tree node's alias.  Always narrow as far as possible using scope and criteria. Searching without criteria returns all activities in scope, which can be overwhelming. Omit criteria ONLY when a scope is given AND there really is a need to enumerate ALL activities. Use global search (without alias for scope) only when you need to find activities across the entire report, and always use criteria to narrow the search. No scope or weak criteria can take a long time and return a huge amount of data.
- Activities inside a TestCase never have a verdict worse than the TestCase itself (unless the TestCase was later reassessed to a better verdict). Use the TestCase's verdict as a safe upper-bound filter for activity searches.
- Nodes returned by `CANoe_TestReport_SearchTreeNodes` already contain the same data as `CANoe_TestReport_GetTreeNode` — do not redundantly call `GetTreeNode` on each result.

### Deferred Properties
When `CANoe_TestReport_GetTreeNode` returns a property with a deferred hint, call `CANoe_TestReport_GetTreeNodeRelatedData` only when that data is actually needed — this avoids fetching large data structures unnecessarily.

### Adding Comments or Reassessments
- Never attempt to add comments or reassess Test Cases without being asked or getting consent from the user — these are permanent changes to the report and should be done only with explicit user consent.
- Never make multiple parallel calls to `CANoe_TestReport_AddComments` or `CANoe_TestReport_ReassessTestCases` for the same test report at the same time, but execute such calls for one test report sequentially to avoid locking issues.

### Comments
Apply comments to the most specific relevant element — never add the same comment to both a step and its containing activity. The `Comments` property (available on most elements) is distinct from the `Comment` property on `AttributeValue` or `HardwareDevice` sub-types which has no semantic relevance to test outcomes; use `Comments` unless the user explicitly refers to those specific element types.
