# Testing

CAPL 2 test code runs in **test units**. This file OWNS test-case declaration, reporting, check/validate functions and the classic wait-function API. `await` semantics are in `async-and-waiting.md`.

## Where CAPL 2 tests live

- A CAPL 2 test file is referenced from a test unit in the **`.vtestunit.yaml`** format: put the `.capl` file where a `.can` file would go in the `.vtesttree.yaml`, and call its test cases from a sequential test.
- **Test cases exist only in this setup.** Outside a `.vtestunit.yaml` test unit there are no `testcase` declarations, and the full wait-function set is unavailable.
- vTESTstudio support is announced for a future version.
- Test units may aggregate files of several supported languages; exported functions can be called across files (see `interop.md`).
- The `TEST` preprocessor symbol is `1` when the program is part of a test unit.
- The file that declares the test cases is a **program**, so it carries **no `module` declaration**; its test cases are marked with `[TestCase]`. Shared helper code the test files have in common goes into a separate module and is `import`ed — see `program-structure-and-modules.md`.

Test units are compiled with `CompileTestUnit` on the test-unit node — see the Validation section of `SKILL.md`.

## Declaring a test case

```capl2
[TestCase]
export void Accelerate() {
  // Reset engine speed to 0rpm before starting stimulation
  if (EngineSpeed != 0rpm) {
    EngineSpeed = 0rpm;
    await signal_change EngineSpeed;         // ensure the signal has changed
  }
  WaitForEngineSpeed(2000rpm);
}
```

A test case must be `export`, not `public`: `public` compiles cleanly but the test-unit compiler then fails with `Cannot find test case with name '<Name>'`, not a compile error.

Test cases are **implicitly `async`** — no `async` keyword and no thread-switch decision. They may call `async` helper functions directly.

```capl2
async void WaitForEngineSpeed(RevolutionsPerMinute targetSpeed) {
  Stimulation = 1;
  defer { Stimulation = 0; }                 // reset even if the test aborts
  RevolutionsPerMinute? ret = await ValueMatch(EngineSpeed, targetSpeed) for 5s;
  if (ret != null) {
    TestStepPass("Engine speed reached: {targetSpeed}");
  } else {
    TestStepFail("Failed to reach target engine speed within timeout.");
  }
}
```

`defer` is the right tool for test teardown: it runs when the scope is left for **any** reason, including an exception or an abort path.

## Auto-imported testing modules

| Module | Auto-imported in |
|---|---|
| `testing` | sequential and concurrent tests |
| `testing::sequential` | sequential tests |
| `testing::concurrent` | concurrent tests |
| `testing::waitfunctions` | must be imported explicitly |

## Reporting in sequential tests — `testing::sequential`

Every reporting function has three overloads: `(ident, desc)`, `(desc)` and `()`.

| Function | Verdict contribution |
|---|---|
| `TestStep(ident, desc)` | neutral step in the report |
| `TestStepPass(...)` | executed as expected |
| `TestStepFail(...)` | failure |
| `TestStepInconclusive(...)` | neither pass nor fail |
| `TestStepWarning(...)` | no error, but potentially problematic |
| `TestStepErrorInTestSystem(...)` | the test system itself failed |
| `TestStepBegin(ident, desc)` | opens a step within a test case |

### Validate functions — check *and* report in one call

```capl2
ValidateValueMatch("Speed reached", EngineSpeed, 2000rpm);
ValidateValueInRange("Level in range", Sys::Level, 10..<20);
ValidateValueOutsideRange("Level outside", Sys::Level, 10..<20);
```

Each has overloads for system variables (raw), system variables with units (phys), signals (phys) and unit-typed signals. They compare, log the result as a test step, and set the verdict accordingly.

Reset helpers for test setup: `ResetSysVarValue(Sysvar)`, `ResetSignalValue(Signal)`, `ResetNamespaceSysvarValues(String namespace)`, `ResetNamespaceDistObjValues(String namespace)`.

## Check functions — `testing`

`CheckValueMatch` and `CheckValueInRange` return a `bool` and **do not write to the report**. Use them when the outcome drives control flow rather than a verdict.

```capl2
if (!CheckValueInRange(Sys::Level, 10..<20)) {
  TestStepFail("Level out of range");
  return;
}
```

Same overload families as the `Validate*` functions: sysvar raw, sysvar phys, signal phys, unit-typed signal phys.

## Concurrent tests — `testing::concurrent`

Concurrent test cases report through a `TestCaseHandle` that identifies which test case a statement belongs to.

| Function | Meaning |
|---|---|
| `TestPass(handle, statement[, detail])` | executed as expected |
| `TestFail(handle, statement[, detail])` | error |
| `TestInconclusive(handle, statement[, detail])` | neither |
| `TestWarning(handle, statement[, detail])` | executed, but potentially problematic |
| `TestErrorInTestSystem(handle, statement[, detail])` | test-system error |
| `TestComment(handle, statement[, detail])` | no influence on the verdict |
| `TriggerTestUnitEnd()` | ends the test unit when *delay-until-programmatic-trigger* is configured in the `.vtestunit.yaml` |

Events: `on test_unit_start`, `on test_unit_pre_stop`.

## Classic wait functions — `testing::waitfunctions`

A more traditional, functional API as an alternative to `await`. All of these are `async` and most `throws(TestException)`. They return an **optional**: the value on success, `null` on timeout. The `Time? timeout` parameter accepts `null` for "no timeout".

| Function | Waits for |
|---|---|
| `WaitForTimeout(Time timeout)` | the timeout to elapse |
| `WaitForMeasurementEnd(Time? timeout)` | the measurement to end |
| `WaitForSyscall(programPath, args, exitcode, timeout)` | an external program (overload with a working directory) |
| `WaitForSignalChange(Signal, Time?)` | a signal value change |
| `WaitForSignalUpdate(Signal, Time?)` | a signal write, even without a change |
| `WaitForValueMatch(sysvar\|signal, compareValue, Time?)` | the value to match |
| `WaitForValueInsideRange(sysvar\|signal, range, Time?)` | the value to enter the range |
| `WaitForValueOutsideRange(sysvar\|signal, range, Time?)` | the value to leave the range |

```capl2
import testing::waitfunctions;

[TestCase]
export void CheckSignal() {
  var v = WaitForValueMatch(EngineSpeed, 2000rpm, 5s);
  if (v == null) { TestStepFail("timeout"); return; }
  TestStepPass("reached {v!}");
}
```

Prefer `await` for new code — it composes with futures and reads better; the wait functions exist for familiarity and for cases where a plain call is simpler.

## Common Mistakes

### Declaring a test case outside a `.vtestunit.yaml` test unit

```capl2
// WRONG — test cases require a test unit in the .vtestunit.yaml format
[TestCase]
export void MyTest() { /* ... */ }
```

```capl2
// RIGHT — reference the .capl file from the .vtesttree.yaml of a test unit,
// then call the test case from a sequential test
```

Test cases and the full wait-function set are currently only available through test units in the `.vtestunit.yaml` format.

### Marking a test case `async`

```capl2
// WRONG — redundant
[TestCase]
export async void MyTest() { await Timeout() for 1s; }
```

```capl2
// RIGHT
[TestCase]
export void MyTest() { await Timeout() for 1s; }
```

Test cases are implicitly asynchronous; the marker is only needed on functions and event handlers.

### Using a `Check*` function and expecting a report entry

```capl2
// WRONG — Check* only returns a bool, the report stays silent
CheckValueMatch(EngineSpeed, 2000rpm);
```

```capl2
// RIGHT — Validate* checks and reports
ValidateValueMatch("Speed reached", EngineSpeed, 2000rpm);
```

`Check*` is for control flow, `Validate*` for verdicts; only the latter writes a test step and influences the result.

### Skipping teardown on an early return

```capl2
// WRONG — Stimulation stays active when the wait times out
async void Stimulate() {
  Stimulation = 1;
  var r = await ValueMatch(EngineSpeed, target) for 5s;
  if (r == null) { TestStepFail("timeout"); return; }   // Stimulation never reset
  Stimulation = 0;
}
```

```capl2
// RIGHT
async void Stimulate() {
  Stimulation = 1;
  defer { Stimulation = 0; }
  var r = await ValueMatch(EngineSpeed, target) for 5s;
  if (r == null) { TestStepFail("timeout"); return; }
}
```

`defer` runs on every exit path — normal return, early return, exception or abort — which is exactly what test teardown needs.

### Ignoring the optional returned by a wait function

```capl2
// WRONG — aborts the test case when the wait timed out
var v = WaitForValueMatch(EngineSpeed, 2000rpm, 5s);
TestStepPass("reached {v!}");
```

```capl2
// RIGHT
var v = WaitForValueMatch(EngineSpeed, 2000rpm, 5s);
if (v == null) { TestStepFail("timeout"); return; }
TestStepPass("reached {v!}");
```

A timeout is a normal test outcome, reported as a failure — not a reason to abort with "error in test system".
