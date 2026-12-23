# Test Unit File Format

A test unit is described by two YAML files, both **language-agnostic**: the same keys serve CAPL, CAPL 2, C# and Python. Structure, parameterization and traceability live here — not in language attributes.

- `<name>.vtestunit.yaml` — which sources belong to the unit, and whether they run as sequential tests, concurrent tests, or both.
- `<name>.vtesttree.yaml` — for sequential tests: which functions run, in which order, with which parameters.

## Glossary

| Term | What it is |
|---|---|
| **Test unit** | The executable artifact described by a `.vtestunit.yaml` or `.vtuexe`. Holds sequential tests, concurrent tests (only `.vtestunit.yaml`), or both (only `.vtestunit.yaml`). |
| **Test configuration** | The environment, scenario and ordered list of test units selected with `Configuration_Create`; the units run one after another. |
| **Sequential test** | Test cases or other elements (test sequences, test fixtures, test case lists, test sequence lists) executed one after another in the order of the test execution tree, each following the pattern stimulate → wait → check. |
| **Concurrent test** | Event handles reporting to test cases are all active at the same time, for the whole execution time of the unit. The test logic observes events, checks what it sees and reports to individual test cases. |
| **Test execution tree** | The `.vtesttree.yaml`. Determines which sequential test elements run, in which order, with which parameters. |
| **Test case** | Sequential: the smallest executable unit, a function the tree calls. Concurrent: a `handle` plus everything the test logic reports to it. Either way it has a verdict of its own. |
| **Test step** | One reported step inside a test case (sequential test). The test case verdict is derived from its steps. |
| **Test statement** | One reported statement inside a test case (concurrent test). The test case verdict is derived from its statements. |
| **Test function** | A named, reusable block of test code of a sequential test, callable from a test case, a test sequence or another test function. Every call becomes a report block with a verdict of its own. |
| **Test sequence** | Calls test cases from source code instead of from the tree, so it can compute values and keep state between them — how many cases run, which ones and with which values is decided during the measurement. |
| **Test case list / test sequence list** | One call per row or combination of a parameter table given in the tree. |
| **Test fixture** | Groups elements of the tree and runs a preparation once before and a completion once after them. |
| **Test group** | Concurrent tests only: groups test case handles for the report. No execution semantics. |

## Sequential and concurrent tests

A unit declares `sequential-tests:`, `concurrent-tests:`, or **both**.

| | Sequential | Concurrent |
|---|---|---|
| Model | test cases run one after another, in test-tree order | handlers observe events for the whole run |
| Structure from | `.vtesttree.yaml` | `test-cases:` handles in the unit file |
| Languages | CAPL, CAPL 2, C#, Python | CAPL, CAPL 2, Python — **not C#** |
| Reporting | per test step, inside the running test case | per handle, from any handler |

### How a concurrent test works

A concurrent test case is **not a function that can be called**. It is a `handle:` plus whatever the test logic reports to it: a set of event handlers stays active for the whole execution time of the unit, and any handler may report to any handle. All concurrent test cases are therefore active at the same time.

- **They can coexist with sequential tests.** In a unit with both, the concurrent test cases stay active while the sequential tests drive the system. This is the way to monitor a sequential run — a babbling node, a cycle time, a signal that must never leave its range.
- **Waiting works differently.** CAPL 1 and Python have no wait functions for concurrent tests. Use a timer instead and run the check when it expires. CAPL 2's `async` / `await` is supported in concurrent tests.
- **They cannot be run alone.** Because a concurrent test case is not callable, `Execute_TestRun`'s `restrictToTestCaseIds` cannot select it (`SelectionInvalid` with problem `NotSelectable`) — run the whole unit and read that case's verdict from the report.

CAPL and CAPL 2 share the `capl-` element keys; the language follows from the source file extension (`.can` vs `.capl`).

## Verdicts

The same rules in every language and for both test types:

- A test case's verdict is **derived from the test steps or test statements it reports**. A single failing step sets the whole test case to `fail`.
- The default verdict is **`none`**. A test case that reports nothing ends with no verdict, and a check that merely succeeds silently is not a pass — **report an explicit passing step**. This is unlike pytest or NUnit, where a case that does not throw counts as passed.
- Aggregation always takes the worst verdict: `error in test system > fail > inconclusive > pass > none`.
- A test case whose expected condition never arose is **inconclusive**, not a pass — reporting a pass hides the unchecked half of the requirement.
- **Break on fail differs by language.** C# and Python abort the test case on a failing step by default; CAPL does not, so the code after a failing step still runs.

## Version trap

Both files declare a `version:`, **independently** — never copy the unit's version into the tree. CANoe MedTech Server Edition 21 uses `3.1.0` for the unit and `2.5.0` for the tree.

Two generations of the test unit file exist, and the keys of one do not exist in the other:

| Unit file `version:` | Sequential tests | Concurrent tests |
|---|---|---|
| `< 3.0.0` | sources under `test-unit-implementation:` | not available |
| `>= 3.0.0` | sources under `sequential-tests:` | `concurrent-tests:` |

**Read an existing file's `version:` before editing it.** When a key you expect is not accepted, check the format's changelog page in the help.

## `.vtestunit.yaml` — sequential

`sequential-tests:` is a flat list. Include the test tree as one of the entries:

```yaml
version: 3.1.0

test-unit-information:
  caption: Engine tests
  description: Checks engine start/stop behaviour

sequential-tests:
  - source-file-path: EngineTests.vtesttree.yaml
  - source-file-path: EngineTest.can
  - source-file-path: EngineTest.cs
  - source-file-path: EngineTest.py
  - python-package-path: ./Libraries/PythonPackage
  - capl-library-path: ./Libraries/capldll.dll
  - dotnet-assembly-path: ./Libraries/TfsCsDll.dll
  - modeling-library-path: ./Libraries/CANStress_NL.vmodule
```

Accepted `source-file-path` types: `.can`, `.capl`, `.canencr`, `.cs`, `.py`, `.vtesttree.yaml`, `.vtt`, `.vparam`, `.vct`, `.vwf`. Relative paths resolve against the `.vtestunit.yaml`.

## `.vtesttree.yaml` — the sequential test tree

Every element type exists for every language: replace `capl-` with `dotnet-` or `python-`.

```yaml
version: 2.5.0

test-tree:
  - capl-test-case: TestEngineStarts
    id: TC-001
    title: Engine reaches idle speed
    description: Longer explanation for the report
    trace-items: [REQ-4711]

  - python-test-case: check_threshold
    title: Low threshold
    params: [50.0]
  - python-test-case: check_threshold
    title: High threshold
    params: [150.0]

  # fixtures are nestable
  - test-fixture: Engine start
    description: Start-up behaviour
    capl-preparation: prepareEngine
    python-completion: cleanup_engine
    elements:
      - capl-test-case: TestEngineStops
      - dotnet-test-case: CSharpCheck

  # sequences group test cases in code rather than in the tree
  - capl-test-sequence: EngineSequence
```

A test fixture groups elements and runs its preparation **once** before them and its completion **once** after them — not once per element.

`*-preparation` / `*-completion` may be written in a different language than the elements they wrap, and **cannot take parameters**. "Nestable" means a fixture's `elements:` may hold test cases, test case lists, test sequences, test sequence lists and further test fixtures.

`variant-dependencies:` on any element makes its execution conditional on a variant property declared in the unit file, using only `==`, `!=` and `||`:

```yaml
# .vtestunit.yaml — declare the property and its possible values
variant-properties:
  - name: SUT
    value-table: [ECU, GW, VSM]
```

```yaml
# .vtesttree.yaml — make an element conditional
  - capl-test-case: TestGatewayRouting
    variant-dependencies: SUT == GW || SUT == VSM
```

Which value is active is set per run, not in the YAML: pass `runOptions.variantProperties: [{name: SUT, value: GW}]` to `Execute_TestRun` (or `Instance_Launch`). An element whose dependency is not met is skipped.

### Parameters

`params:` supplies the arguments for one call. The tree is the **only** source of arguments — language-side parameterization attributes (for example the C# `[Values]` / `[Range]`) are not evaluated. Parameter counts must match the function signature; default values in the function are not permitted.

Types are declared in the code, not in the YAML. These are the types allowed as parameters:

| CAPL | Python | C# |
|---|---|---|
| `word`, `dword`, `int`, `long`, `int64`, `qword`, `float`, `double`, `char[]`, `enum` | `int`, `float`, `str`, `IntEnum` | `uint`, `int`, `double`, `string`, `enum` |

A value that is not purely numeric is treated as a string; quote a numeric value (`"42"`) to force a string. Hex is written `0x1F`. **Enum literals must be fully qualified in C# and Python** (`EngineStateEnum.Running`) but not in CAPL (`Running`, or the numeric value).

### Generating many calls

`*-test-case-list` calls one function repeatedly. Use **either** `param-values` + `combinatorics`, **or** `param-vectors` — they are mutually exclusive:

```yaml
  - capl-test-case-list: CheckCombo
    test-case-title: Combo {CallIndex} {a}-{b}
    param-values: [[1, 2], ["A", "B"]]
    combinatorics: combinatorial     # sequential (default) | pairwise | combinatorial

  - python-test-case-list: check_vectors
    param-vectors: [[3, "VecA"], [4, "VecB"]]
```

`param-vectors` holds one complete argument vector **per call**, executed top to bottom. `param-values` holds the values of each parameter **separately** and lets CANoe MedTech Server Edition generate the calls:

- `sequential` (default) — generates as many calls as the **longest** value list; shorter lists repeat from their first value.
- `pairwise` — covers every pair of values from different parameters (NUnit's all-pairs heuristic).
- `combinatorial` — every combination.

Choose by whether the values of one call depend on each other: if they do (a width, a height and the area that follows from them), use `param-vectors` — a generated combination would fail by construction. If the parameters vary independently, use `param-values`.

`test-case-title` may reference `{CallIndex}` (**0-based**) and any parameter name of the called function. `*-test-sequence-list` works the same way with `test-sequence-title`. In the report each call becomes its own test case, and the list itself is a node with its own verdict.

### Traceability

`trace-items:` appears in two places with two different meanings:

- In the **unit file** it declares the file that *defines* the trace items, typically a `.vti-tso`:

  ```yaml
  trace-items:
    - file-path: Project_v1.vti-tso
  ```

- On a **tree element** it *references* IDs from that file by their `UniqueID` — `trace-items: [REQ-4711]` in the tree example above. The reference resolves only if the unit file declares the defining file.

## `.vtestunit.yaml` — concurrent

Concurrent tests have no test tree. Test cases are **handles** declared in the unit file; handlers in the test logic report against them.

```yaml
version: 3.1.0

concurrent-tests:
  test-logic:
    - source-file-path: MyTests.can
    - source-file-path: MyTests.py
    - capl-library-path: Release/MyCaplDLL.dll

  test-cases:
    - handle: HeadLightOn
      title: Head light switches on
      id: TC-010
      trace-items: [REQ-512]
    - test-group: Timing
      elements:
        - handle: RunsLongEnough
        - handle: DoesNotRunTooLong

  stimulation:
    stimulation-sequential:
      - start-values: StartValues/TestStartValues.svc
      - timeout-ms: 1000
      - stimulation-parallel:
          - signal-generator:
              file-path: SigFiles/Stimulation1.sig
              target-do-member: Example::SUTEnvironment.inputA
          - signal-generator:
              file-path: SigFiles/Stimulation2.sig
              target-sysvar: Example::SysVar1
          - signal-generator:
              file-path: SigFiles/Stimulation3.sig
              target-signal: MyNetwork::MyDatabase::Light::LightState::HeadLight

  symbol-recordings:
    - do-member: Example::SUTEnvironment.inputA
    - sysvar: Example::SysVar1
    - signal: MyNetwork::MyDatabase::Light::LightState::HeadLight

  test-unit-end:
    delay-ms: 500
```

- Every `handle:` **is a test case**: the test logic reports to it and it gets its own verdict. A handle cannot be overwritten and must be unique within the unit.
- A handle must be a valid identifier (`[A-Za-z_][A-Za-z0-9_]*`) and must not collide with a keyword of any language the test logic is written in — a handle named `pass` cannot be addressed from Python. Without a `title:` the handle is the display name in the report.
- `test-group:` with `elements:` only **groups handles** for the report. Its elements are test cases, not test steps, and grouping implies no execution order: in the example above, `HeadLightOn`, `RunsLongEnough` and `DoesNotRunTooLong` are three equally active test cases.
- `test-logic:` accepts `.can`, `.capl`, `.canencr` and `.py`, plus `python-package-path`, `capl-library-path` and `modeling-library-path`. **No `.cs`.**
- `stimulation:` is a child of `concurrent-tests:` and drives only them — sequential tests stimulate from their own code. It nests `stimulation-sequential` and `stimulation-parallel`; leaf nodes are `signal-generator` (a `.sig` file plus exactly one `target-do-member` / `target-sysvar` / `target-signal`), `timeout-ms`, or `start-values`.
- `symbol-recordings:` adds value curves to the report for the duration of the run.
- The values of `target-do-member`, `target-sysvar`, `target-signal` and of the `do-member` / `sysvar` / `signal` entries of `symbol-recordings` are symbol names. Take each one from the `symbolName` of a `canoe-medtech-se-symbol-lookup` row. Never guess it.

### How long the unit runs

Concurrent test cases have no duration of their own, so they do not define it:

- No `test-unit-end:` — the unit ends when the last stimulation has been played, and immediately if there is no stimulation.
- `test-unit-end.delay-ms:` — delays it by that much longer. Needed so the last event still reaches the handlers before the final assertions run.
- `test-unit-end.delay-until-programmatic-trigger: true` — the test logic ends the unit itself (CAPL and CAPL 2 `TriggerTestUnitEnd()`, Python `trigger_test_unit_end()`). Without this key the trigger has no effect; if a stimulation is still running the unit waits for it. Set the trigger only once every pending check has reported — a check still waiting on a timer when the unit ends loses its result.
- With sequential tests in the same unit, the concurrent tests keep running until the sequential tests have finished.
- **In offline mode none of that applies.** The replay duration of the logging file is the execution duration: `stimulation` is ignored, `test-unit-end` has no effect and neither has the programmatic trigger. The handlers stay active, so one unit can serve both as an online test and as an automated analysis of a recording.

### Writing the test logic

Language-agnostic rules for the handlers, whichever language they are in — the per-language API is in the coding skills' `references/test-units.md`:

- **Check the initial state in the start handler.** Whatever is already true when the unit starts never arrives as an update, so a wrong starting value stays invisible to every handler that follows.
- **Report the end-of-run conclusions in the pre-stop handler** — that an expected event occurred at least once, or that a forbidden one never did (see *Verdicts* for why that is often *inconclusive* rather than a pass).
- **Keep the statement text constant.** All reports sharing one statement are grouped into a single report entry, shown as a series of markers over the run, one per report and coloured by verdict, so a failure stands out against the passes around it. Put measured values in the detail argument — a statement that interpolates them produces one entry per occurrence and loses that view.
- **Every handle needs a verdict.** A handle never reported against ends up with none.

## Common Mistakes

**1. A test case that is not named in the tree**
It compiles and is silently never executed.

**2. Forgetting the test tree in `sequential-tests`**
The `.vtesttree.yaml` is listed like any other source file. Without it, no sequential test case runs.

**3. Reading `param-values` as one list per call**
It is one list per **parameter**. Use `param-vectors` for per-call arguments.

**4. Referencing one function as both `*-test-case` and `*-test-case-list`**
Reported as a parameter-count conflict. Give the list its own function.

**5. `trace-items` without a declared `.vti-tso` file**
The IDs do not resolve.

**6. No `test-unit-end` delay in a concurrent test**
The unit stops the moment stimulation ends, so the final event may never reach the handler and the pre-stop assertions see stale values.

## Full key reference

This file covers the keys needed for typical test units. For the complete key list — including `includes:`, `multi-canoe:` and `test-case-attributes:` — query the `vector-ai-knowledge` MCP server for `vtestunit.yaml` / `vtesttree.yaml`. The schemas also ship with the product.

Locate the installation from `Project_Open`'s own answer, not an environment variable — its `installation.schemasDir` points at the schema root, so the schemas are at `<schemasDir>/vtestunit.yaml-schemas/v<schemaVersion>/` and `<schemasDir>/vtesttree.yaml-schemas/v<schemaVersion>/` (one `v<schemaVersion>` folder per version; forward slashes work on both Linux and Windows). Never hardcode an installation path and never search the file system for it.

Each format also has a changelog page in the help.
