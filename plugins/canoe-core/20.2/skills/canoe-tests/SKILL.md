---
name: canoe-tests
description: 'Manage and run CANoe Test configurations via the vector-canoe MCP server. Use this skill whenever the user wants to work with the Test node: create or remove a test configuration, add or remove test units, compile test units (incremental/clean, sequential/parallel), or start/stop test execution. Trigger it even when the user only says things like "run my tests", "compile the test units", "add this .vtestunit", or "start the test configuration" without naming the Test node explicitly.'
argument-hint: 'What should I do in the CANoe Test node (create config, add/remove units, compile, start/stop)?'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Test Execution

Use this skill to drive the **Test** node of a loaded CANoe configuration through the vector-canoe MCP server: building a test configuration, populating it with test units, compiling them, and running the test execution.

## Mental model

The Test node is a small, dynamic tree. Functions live at specific paths — call `CANoe_Configuration_GetFunctions` on a path to see what is callable there.

```
Test                                         AddTestConfiguration(name), RemoveTestConfiguration(name)
└── TestConfigurations
    └── <ConfigName>                         AddTestUnit(file), RemoveTestUnit(name), ManageTestExecution(action)
        └── TestUnits                        CompileTestUnits(clean, parallel)
```

A **test configuration** is a named container that executes one or more **test units** (`.vtestunit.yaml` or `.vtuexe` files authored in vTESTstudio) sequentially. Both configurations and units expose properties readable via `CANoe_Configuration_GetDetails`.

### Key properties

**Test configuration** (`CANoe_Configuration_GetDetails("Test/TestConfigurations/*")`):
- `active` / `inactive` — an inactive configuration is skipped entirely when tests run; none of its units compile or execute.
- `IsRunning` — whether execution is currently in progress.
- `Execution Mode`, `Debug Mode`, and report paths.

**Test unit** (`CANoe_Configuration_GetDetails("Test/TestConfigurations/<ConfigName>/TestUnits/*")`): each unit reports one of three states:
- **active** — compiled and executed normally.
- **inactive** — excluded from both compilation and execution. The unit remains in the configuration but is completely bypassed at build time and run time.
- **deselected** — compiled but not selected to run in the current execution. Toggling deselection does not invalidate the build cache or require a recompile.

### Inspecting dynamic instances: always fan out with `/*`

`CANoe_Configuration_GetDetails` on a **container** path returns only that node's own properties — and containers like `TestConfigurations` and `TestUnits` have none, so they come back as an empty `{}`. That empty result does **not** mean "no children"; it means you queried the wrong level. To enumerate the dynamic instances inside a container, append `/*` so the query fans out across every child and returns each one's properties:

- `CANoe_Configuration_GetDetails("Test/TestConfigurations/*")` → every configuration with its properties ✅
- `CANoe_Configuration_GetDetails("Test/TestConfigurations/<ConfigName>/TestUnits/*")` → every test unit instance with its properties ✅

The same `/*` fan-out applies to `CANoe_Configuration_GetFunctions`. When a `CANoe_Configuration_GetDetails` call returns `{}`, your first instinct should be to add or move the `/*` one level deeper, not to conclude the container is empty.

## The one rule that gates everything: measurement state

CANoe splits these actions by whether a measurement is running. This is the single most common source of failure, so check the measurement state first with `CANoe_Measurement_Manage(action: GetStatus)`.

- **Measurement stopped** — required for *building* the setup: `AddTestConfiguration`, `RemoveTestConfiguration`, `AddTestUnit`, `RemoveTestUnit`, `CompileTestUnits`.
- **Measurement running** — required for *executing* via `ManageTestExecution`: `action: "startTest"` only works while the measurement is running and the configuration is not already running; `action: "stopTest"` aborts a running execution.

The two read-only actions of `ManageTestExecution` — `action: "getStatus"` (running state per test unit) and `action: "getVerdict"` (verdict per test unit) — are for inspection and are most meaningful during or after a run.

So the natural order is: build and compile everything while stopped, then start the measurement, then start the test. Trying to start a test without a running measurement will fail — start the measurement first rather than reporting an error back to the user.

## Procedure

1. **Orient.** Call `CANoe_Configuration_GetDetails("Test/TestConfigurations/*")` to list existing configurations and their state — note the `/*`, which fans out across all configurations; without it you'd get the empty container node. To inspect a configuration's units (including their active/inactive/deselected state), use `CANoe_Configuration_GetDetails("Test/TestConfigurations/<ConfigName>/TestUnits/*")`. Call `CANoe_Measurement_Manage(action: GetStatus)` to know which actions are currently legal.

2. **Create or select a configuration.** To create one, `CANoe_Configuration_Execute` `AddTestConfiguration` at path `Test` with a `name` (empty name auto-generates a unique one). Re-running with an existing name is rejected, so reuse the existing configuration instead of recreating it.

3. **Populate test units.** At path `Test/TestConfigurations/<ConfigName>`:
   - `AddTestUnit(file)` — `file` is the **absolute** path to a `.vtestunit.yaml` or `.vtuexe`. Confirm the file exists before adding. The call returns the assigned **instance name**, which is derived from the file but disambiguated (e.g. adding `simple.vtestunit.yaml` yields instance `simple_1`). That instance name — not the file name — is the handle for everything else.
   - `RemoveTestUnit(name)` — `name` is the instance name from the step above, not the file path. When in doubt, read the current instance names from `CANoe_Configuration_GetDetails("Test/TestConfigurations/<ConfigName>/TestUnits/*")` (keep the trailing `/*` — the path without it returns the empty container node) rather than guessing.

4. **Compile (optional, on demand).** Compiling is **not** a required prerequisite for running — CANoe automatically compiles or recompiles any out-of-date test units when the test starts. Only call `CompileTestUnits(clean, parallel)` at `Test/TestConfigurations/<ConfigName>/TestUnits` when the user explicitly asks to compile, or when you want to surface compiler errors/warnings *before* a run rather than discovering them at start time. Choose the mode deliberately (see table below) and read the returned errors/warnings. When the user just asks to start/run the tests, skip this step and go straight to step 5.

5. **Run.** Start the measurement with `CANoe_Measurement_Manage(action: Start)`, then `CANoe_Configuration_Execute` `ManageTestExecution` with `action: "startTest"` at `Test/TestConfigurations/<ConfigName>`. There is no need to compile first — CANoe handles any necessary (re)compile as part of starting. While it runs, poll `ManageTestExecution` with `action: "getStatus"` to see the running state per test unit. Use `action: "stopTest"` to abort. Stop the measurement with `CANoe_Measurement_Manage(action: Stop)` when finished if you started it for this run.

6. **Report the outcome.** After a run, call `ManageTestExecution` with `action: "getVerdict"` to retrieve the verdict per test unit, and re-read `CANoe_Configuration_GetDetails` for the configuration to surface `IsRunning` and the `Latest Created TestReport Path`. An aborted test (via `action: "stopTest"`) yields an inconclusive verdict — make that clear rather than implying success.

## Compile mode selection

CANoe compiles automatically when a test starts, so reach for `CompileTestUnits` only when compiling is the explicit goal or you want errors up-front. When you do call it, it takes two booleans — pick based on intent, not habit.

| Parameter | `false` (default choice) | `true` |
|---|---|---|
| `clean` | Incremental — skips unchanged units, fast. Use for normal iteration. | Full recompile from scratch. Reserve for when results look stale or inconsistent. |
| `parallel` | Sequential — returns **per-unit** results, so you can pinpoint which unit failed. Prefer when diagnosing errors. | Batch parallel — one combined summary, faster for many known-good units. |

When a compile fails and you need to find the culprit, prefer `parallel: false` so the failure is attributed to a specific test unit.

## Diagnosing and fixing compile errors

When compile fails, use `CompileTestUnits(clean=false, parallel=false)` — sequential mode attributes each error to a specific unit with file and line, no need to remove other units to isolate. Fixing the source is authoring work; hand off to the CAPL / vTESTstudio coding skills with the exact error details. After each fix, recompile incrementally (`clean=false`) until `issues.errors` is empty; treat remaining warnings as non-blocking.

## Path encoding

Configuration names can contain characters that are special in data paths (`/ % * " \`). When a name contains one of these, percent-encode that segment (`/`→`%2F`, `%`→`%25`, `*`→`%2A`, `"`→`%22`, `\`→`%5C`), e.g. `Test/TestConfigurations/Smoke %2F Regression`.

## Best practices

- **Check measurement state before every action**, not just once — a long session may cross a start/stop boundary, and the legal action set flips with it.
- **Batch independent build steps with `CANoe_Configuration_BatchExecute`.** Adding several test units to one configuration is a natural batch. Keep `ManageTestExecution` and `CompileTestUnits` as standalone calls since you need their individual results.
- **Don't recreate what exists.** Adding a configuration or unit that already exists is rejected; inspect first, then only add what's missing.

## Completion checks

- The intended configuration exists and contains exactly the expected test units.
- For an execution request: the measurement was running, the test started, and the final verdict / report path was reported back.
- Any temporary state you created for exploration (throwaway configs) has been cleaned up.

## Limitations

- **Changing active/inactive/deselected state is not yet supported.** These properties are readable via `CANoe_Configuration_GetDetails` but cannot be set through the MCP tools — change them in CANoe directly.
- **Authoring test units is out of scope.** This skill wires up and runs existing `.vtestunit.yaml` / `.vtuexe` files; it does not write test cases (see the CAPL/vTESTstudio authoring skills for that).
- **Detailed report analysis is out of scope.** This skill surfaces the verdict and report path; deep parsing of the `.vtestreport` belongs to the test-report tooling.
