---
name: canoe-medtech-se-tests
description: 'Use to build and run CANoe MedTech Server Edition test units — opening a project, selecting the environment, scenario and test units (Configuration_Create), building them, running them (Execute_TestRun or the Instance_* tools) and reading verdicts — or when a .vtestunit.yaml or .vtesttree.yaml is written, read or edited: test tree, fixtures, parameterization, traceability, stimulation, sequential vs concurrent tests. Also triggers on informal phrasing such as "run my tests", "build the test units", or "write a test unit".'
argument-hint: 'Which CANoe MedTech Server Edition test units should I build or run (environment, scenario, test case filter)?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Server Edition Test Execution

Use this skill to build and run test units in CANoe Server Edition through the vector-canoe-se MCP server: picking an environment, scenario and test units into a configuration, running them, and reading verdicts and reports back. SE has no Test node and no live test-configuration object — there is no `AddTestConfiguration`/`AddTestUnit`/`RemoveTestUnit`/`CompileTestUnit`. The common path is select → `Execute_TestRun` → inspect report, driven by `Project_Open`, `Configuration_Create`, `Execute_TestRun`, and the `TestReport_*` family; `Configuration_Build` plus the granular `Instance_*` tools give finer control when needed.

## Mental model

There is no persistent "Test node" to inspect — **one configuration exists at a time**, held by the MCP server for this session, not inside a CANoe project file:

```
Project_Open(projectDir, workspaceDir?)        -> env: handles, tu: handles (scan of venvironment.yaml / .vtestunit.yaml)
Configuration_Create(environment, testUnits, scenario?, edition)
                                                         -> Configuration (one environment + an ordered list of test units + a scenario)
Execute_TestRun(testUnits, restrictToTestCaseIds?, excludeTestCaseIds?, runOptions?, waitSeconds)
                                                         -> builds and runs in one job - poll Job_Wait until status: "Ended"
                                                         -> testRun: {outcome, verdict, testUnits: [{testUnit, report, failures[]}], ...}
```

A test unit is still a hand-written or generated `.vtestunit.yaml` (CAPL, C# or Python), or a pre-built `.vtuexe` — SE runs either the same way, it just has no tool to author or change a `.vtuexe`; only vTESTstudio builds/changes one. A `.vtestunit.yaml`'s `test-cases`/`test-fixture` tree is exactly the shared `.vtesttree.yaml` format. What is different is the *container*: `Configuration_Create` replaces the whole configuration in one call — there is no incremental `AddTestUnit`/`RemoveTestUnit`, and creating a new configuration discards whatever the previous one's tokens and handles still addressed (its files stay on disk).

`Execute_TestRun` is the common path; *Tokens and handles* below says what it builds. For finer control (re-running an already-built test unit without rebuilding, or driving an application-model-only instance), build first with `Configuration_Build` and use `Instance_Launch` plus `Instance_StartTests`/`StopTests`/`ActivateTests`/`ListTests` and `Job_End` instead.

**Before creating or editing a `.vtestunit.yaml` or `.vtesttree.yaml`, read [test-unit-yaml.md](references/test-unit-yaml.md)** — the file format, sequential vs concurrent tests, the test tree, fixtures, parameterization, traceability and stimulation. It is language-agnostic; the per-language APIs live in the coding skills (see Limitations).

### Tokens and handles

Every target (the environment, each test unit) has a stable `env:`/`tu:` **handle** from `Project_Open`. `Execute_TestRun` takes these handles directly and always builds the configuration itself before it runs, so it needs no prior `Configuration_Build` or token and never runs a stale source file; a failing build ends the run with `outcome: "BuildFailed"` and the same `buildFailures` shape `Configuration_Build` gives. The granular `Instance_Launch` path instead takes a **token** (`built:<n>:<handle>`) minted by `Configuration_Build` each time it compiles that target successfully; a token a later build superseded is refused as `StaleToken`. Building the environment mints a new environment token each time, so rebuild the test units you still want launchable in the *same* call (or just build everything).

There is no tool that reports a session's current tokens, handles or job state — track them across the task. Don't re-open the project to resume work: re-opening discards the configuration, its build tokens and the last job result. If tokens are lost, `Configuration_Build` re-mints them for the current configuration. Re-open only if the handles themselves are lost or after authoring a new `venvironment.yaml`/`.vtestunit.yaml` (only `Project_Open` scans for them), and then call `Configuration_Create` again.

## The one rule that gates everything: build before launch (Execute_TestRun does this for you)

For the common `Execute_TestRun` path there is nothing to gate — call it with the test unit handles (see *Tokens and handles*).

For the granular `Instance_Launch` path, the gate is: **every target you intend to launch must hold a current token**, i.e. it must have been built, by this configuration, more recently than the environment's current token.

- **Before building** — change `venvironment.yaml`, a `.vtestunit.yaml`/`.vtesttree.yaml`, or a program file. `Configuration_Create` only needs to run again when the *selection itself* changes (different environment/test units/scenario), not after every edit.
- **Before launching** — `Configuration_Build({})`. `Instance_Launch` on a token a later build superseded is refused outright (`StaleToken`) — a unit that failed to compile is never silently dropped from a launch that then reports passed.
- **While an instance is up** — `Instance_Launch` answers at once while the instance is still loading; drive it with `Instance_Measurement_Start`/`Stop` and `Instance_StartTests`/`StopTests`, and end it with `Job_End` when done.

So the natural order for a one-shot run is: open, select, `Execute_TestRun`, read the report. For anything that needs a live instance (re-running tests without rebuilding, application models, manual measurement control), it is: open, select, build, launch, drive, end.

## Procedure

1. **Orient.** `Project_Open(projectDir)` to get the environment/test-unit handles — once per session; if you already hold handles from earlier in this session, reuse them (*Tokens and handles* says when to re-open, then redo step 2). `workspaceDir` is optional (default `<projectDir>/.vector/mcp`); pass one only if it lies outside the project folder — a workspace that is or contains the project folder is rejected with `InvalidArgument`. An empty or half-authored project opens fine — author the missing `venvironment.yaml`/`.vtestunit.yaml` against the schema under `installation.schemasDir` and open again.

2. **Select the configuration.** `Configuration_Create({environment, testUnits, scenario?, edition})` — `environment` and each entry of `testUnits` are `env:`/`tu:` handles, `edition` is one of `installation.editions`. Omit `scenario` only when the environment declares exactly one; otherwise name one from the candidates `Project_Open` listed. This **replaces** any previous configuration outright, even an identical one — it is not additive like `AddTestUnit`.

3. **Run.** `Execute_TestRun({testUnits, restrictToTestCaseIds?, excludeTestCaseIds?, runOptions?, waitSeconds})`. Poll `Job_Wait({job, waitSeconds})` while `status` is `"Running"`. Use `excludeTestCaseIds` to skip specific test cases or lists. Use `runOptions` for per-run command-line settings (`variantProperties` as `[{name, value}]`, `testConfigurationFile`, `venvplusFile`, `canIniFile`, `workingDir`, `remoteVtpAddress`, `connectionTimeoutSeconds`); `Instance_Launch` takes the same `runOptions`.

   **The job can stay `"Running"` well after the report is already written**, in an environment that also has other simulation nodes or application models still active (their own activity can keep the measurement — and so the job — from ending on its own, even once every test case has a verdict). If `Job_Wait` hasn't reported `"Ended"` after a generous wait, check whether the test units' report files already exist in the workspace (`<workspaceDir>/run/TestReports/`) and read them directly with the `TestReport_*` tools rather than waiting indefinitely; call `Job_End` once you have what you need — its `testRun.outcome` will read `"Cancelled"` in that case, but the report itself is already final.

4. **Read the outcome.** `testRun.outcome` is `"Executed"` (check `testRun.verdict`), `"BuildFailed"` (read `testRun.buildFailures`, same shape as `Configuration_Build`'s), `"SelectionInvalid"` (read `testRun.problems`: a named `restrictToTestCaseIds` id does not exist, or `problem: "NotSelectable"` because it names a concurrent test case, which cannot run alone — run the whole unit without `restrictToTestCaseIds` and read that case's verdict from the report with `TestReport_SearchTreeNodes`), `"Cancelled"` (a `Job_End` ended it before its tests finished, with or without `kill`; no results, though a report already written stays valid, see step 3), or `"StartFailed"`, `"InstanceLost"` or `"InternalError"` (CANoe SE did not start, the instance died, or the server failed; there are no test results, so read the answer's `step` and messages, or the `Job_Wait` answer, for the reason before retrying). Each entry in `testRun.testUnits[]` carries its own `report` path (the `.vtestreport` CANoe SE wrote) and, on a failure, `failures[]`.

5. **Inspect the report.** The overall `verdict` is CANoe SE's own summary; per-test-case detail is in the report. Query it with the `TestReport_*` tools — `TestReport_GetSummary` for a plain-text overview, `TestReport_SearchTreeNodes`/`GetTreeNode`/`GetTreeNodeChildren` to walk the tree, `TestReport_GetTreeNodeRelatedData` to follow a `<hint>`-deferred property. There is no separate export step — these tools read the report file `Execute_TestRun` already wrote. Reading a report written by an older CANoe SE version migrates it in place and keeps the original beside it as `<name>.backup.vtestreport` — expect that extra file, it is not a stray artifact.

## Diagnosing and fixing build errors

A build's `buildFailures` list (from `Configuration_Build`, or `testRun.buildFailures` from a `Execute_TestRun` that ended `"BuildFailed"`) carries one entry per failing target: `target` (the `env:`/`tu:` handle), `message` (a one-line summary only; the compile errors with file/line are in `stderrFile`), and `stdoutFile`/`stderrFile` with the tool's raw output. Fixing the source is authoring work; hand off to the matching coding skill (`canoe-medtech-se-capl-coding`, `canoe-medtech-se-capl2-coding`, `canoe-medtech-se-csharp-coding`, `canoe-medtech-se-python-coding`, `canoe-medtech-se-vcdl-coding`) with the errors from `stderrFile`, then rebuild until `outcome: "Built"`.

There is no separate "validate only" or path-encoding concern here: targets are addressed by handle/token, not by a data path built from names, and `Configuration_Build` always builds a real artifact — there is no dry-run mode to reach for instead.

## Best practices

- **Rebuild after every edit on the granular path.** `Execute_TestRun` builds for you (see *Tokens and handles*); the granular `Instance_Launch` path is different: the server never detects source changes itself — rebuild right after every edit, not just before launching, or an edited file with no new build still reports its old (now stale) token as current.
- **Build the units you need in the same call as the environment**, on the granular path — since an environment build mints a new environment token, name the test units you still want launchable alongside it in one `Configuration_Build` call instead of two.
- **Don't recreate the configuration to add one more test unit.** `Configuration_Create` replaces the whole selection and discards the previous configuration's addressability — call it only when the environment/test-unit/scenario *selection* actually changes.
- **Narrow or defer what runs with `Instance_ActivateTests`.** A launched instance starts with every test activated; call it to replace the whole activation (deactivating everything not named) or to set `startOn: "Manual"` when the first execution must wait for something outside CANoe SE — `Instance_StartTests` then runs them once that event has happened and the measurement is already up.
- **Find the `test:`/`tu:` handles an activation call needs with `Instance_ListTests`** — it lists the instance's whole test tree with each element's handle, test case id, and whether the next execution runs it.
- **`Job_Wait` and `Instance_Measurement_Wait` wait for different things.** `Job_Wait` waits up to `waitSeconds` for the whole job to end and answers `Running` if it hasn't; a launched instance's job stays `Running` for as long as the instance lives, so don't wait it out — end it with `Job_End` when done (`Job_Wait` on it is still how to learn why an instance failed to come up). `Instance_Measurement_Wait` waits for the current measurement/test-execution cycle alone (load finishing, tests running, or a measurement stop), which is what a live, multi-cycle instance needs between starts rather than waiting out the entire job.
- **Read a report before starting another test cycle** — `Instance_StartTests` overwrites each test unit's report file when it re-runs tests in a live instance.

## Completion checks

- For an execution request: `Execute_TestRun` (or the granular run) ended, the overall verdict was reported, and the report was inspected for anything the user needs test-case detail on.
- On the granular path, every target launched held a current token (`Configuration_Build` reported `outcome: "Built"`).
- No instance was left dangling: one launched via `Instance_Launch` was ended with `Job_End` once done with it.

## Limitations

- **The configuration stores no active/inactive/deselected state.** A test unit is either named in `Configuration_Create`'s `testUnits` list or it isn't. To narrow a single `Execute_TestRun`, pass a subset in its `testUnits`, or use `restrictToTestCaseIds` / `excludeTestCaseIds`. Only sequential test cases can be selected this way; concurrent test cases are always active for the whole unit run. To narrow a launched instance, use `Instance_ActivateTests` (see Best practices). Neither changes the configuration's selection.
- **Writing the test code itself is out of scope.** This skill covers the YAML file format; for the language APIs use the language reference of the matching coding skill: `references/test-units.md` of `canoe-medtech-se-capl-coding`, `canoe-medtech-se-csharp-coding` or `canoe-medtech-se-python-coding`, or `references/testing.md` of `canoe-medtech-se-capl2-coding`.
- **Detailed report analysis** lives in `canoe-medtech-se-testreport-analysis`; pass it a unit's `report` path.
