# Test Units

Writing CAPL test code. The `.vtestunit.yaml` / `.vtesttree.yaml` format — structure, parameterization, traceability, stimulation — is language-agnostic. Invoke the **`canoe-medtech-se-tests`** skill and read its `references/test-unit-yaml.md` before wiring anything up; this file covers only the CAPL side.

CAPL appears in two different roles, with **different APIs**:

| | Sequential test | Concurrent test |
|---|---|---|
| Declaration | `export testcase Foo()` | ordinary event handlers (`on value_change`, `on timer`, ...) |
| Lifecycle | the test case body | `on testUnitStart`, `on testUnitPreStop` |
| Reporting | `TestStepPass("...")` | `testPass(testCaseHandles::Foo, "...")` |
| Waiting | `TestWaitFor*` blocks the test case | never block — react to events |

## Sequential test cases

Implement each `capl-test-case` of the test tree as an `export testcase`. **`export` is what makes the function visible to the test tree** — without it the test case is not found:

```capl
export testcase TestEngineStarts()
{
  TestCaseTitle("TC 1", "Engine reaches idle speed");
  // stimulate, wait, evaluate
}
```

Parameters come from `params:` in the test tree:

```capl
export testcase CheckUndefinedMessage(int channel)
{
}
```

Reusable helpers are `testfunction`s; they need `export` only if the test tree references them directly. `capl-preparation` / `capl-completion` functions of a fixture are declared the same way.

## Reporting and verdicts

| Function | Effect on the verdict |
|---|---|
| `TestStep(title, description)` | none — neutral report entry |
| `TestStepPass(...)` | pass |
| `TestStepWarning(...)` | verdict unchanged, warning shown in the report |
| `TestStepInconclusive(...)` | inconclusive |
| `TestStepFail(...)` | fail |
| `TestCaseFail(...)` | fails the whole test case immediately |

Verdict aggregation, the `none` default and the need to report an explicit pass are the same in every language — see *Verdicts* in the `canoe-medtech-se-tests` skill's `references/test-unit-yaml.md`. Two CAPL specifics:

- **CAPL does not break on fail.** A failing test step does not abort the test case; the code after it still runs. (C# and Python do abort by default.)
- **Prefer `TestStepFail` over `TestCaseFail`** — `TestCaseFail` carries neither a reason string nor a timestamp.

`TestStepBegin` opens a step concluded implicitly by the next `TestStep*` call. `TestCaseComment` adds narrative without affecting the verdict. `TestCaseTitle(identifier, title)` sets identifier and title from inside the case (the tree's `id:` / `title:` / `trace-items:` do the same declaratively — prefer those). Note that the test tree's `id:` property overwrites that set via attribute in CAPL. The `trace-items:` from the test tree and from the CAPL attribute, however, are both considered.

All of these take `printf`-style arguments, so always report the *actual* value next to the expectation:

```capl
TestStepFail("Speed", "Expected %d, measured %d", expected, actual);
```

## Waiting and checking

Every `TestWait*` function returns `1` on success, `0` on timeout and a negative value on error. **Always evaluate the return value.**

> **`0` means the wait timed out — it is a failure, not a success.** This is the inverse of the shell convention where `0` is the good case. Never write `if (TestWaitForSignalMatch(...) == 0)` for the good case, and never ignore the result: an unchecked wait turns a missing reaction into a silently passing test.

### State-based vs event-based — the race-condition rule

Not visible from the names, and the usual source of flaky tests:

- **State-based** — `TestWaitForSignalMatch`, `TestWaitForSignalInRange`, `TestWaitForSignalOutsideRange`. Check whether the condition *already* holds and return immediately if so. Safe to call after the stimulus.
- **Event-based** — `TestWaitForSignalUpdate`, `TestWaitForSignalChange`, `TestWaitForUpdate`, `TestWaitForChange`, and every message wait (`TestWaitForMessage` and its bus variants). Only consider events arriving *after* the call. An event landing between stimulus and wait is silently missed.

Prefer state-based when waiting for a *value*; use event-based only for "it happened again".

### Signals, system variables, environment variables

`TestWaitForSignalMatch` / `...InRange` / `...OutsideRange` are overloaded and accept a **signal, a system variable or an environment variable** — despite the "Signal" in the name. There is no `TestWaitForSysVarMatch`.

```capl
if (TestWaitForSignalMatch(EngineSpeed, 3000, 2000) != 1)
  TestStepFail("Speed", "EngineSpeed did not reach 3000 within 2 s");

TestWaitForSignalInRange(Temperature, 60.0, 90.0, 3000);
```

For "was it re-sent / did it change": `TestWaitForSignalUpdate`, `TestWaitForSignalChange`, `TestWaitForSysVar` (covers both update and change), `TestWaitForEnvVar`.

Wait functions take the **symbol itself, not its value** — the argument carries no `$`.

### Messages and distributed objects

`TestWaitForMessage` waits for a bus message, `TestGetWaitEventMsgData` retrieves its content. Bus-specific variants: `TestWaitForFrFrame`, `TestWaitForLinHeader`, `TestWaitForEthernetPacket`, `TestWaitForPDU`, `TestWaitForJ1939PG`.

For the **value** of a DO member, use the typed `TestWaitForImplValue*` / `TestWaitForPhysValue*` family — the DO equivalent of `TestWaitForSignalMatch`, and the direct way to wait for a value:

```capl
// value handle, awaited value, timeout in ms
if (TestWaitForImplValueSInt(Door::Lock.lockState, 1, 1000) != 1)
  TestStepFail("Lock", "lockState did not reach 1 within 1 s");
```

Pick the suffix by the member's type (`SInt`, `UInt`, `Float`, ...); each has `InRange` and `OutsideRange` forms, and all are state-based.

To wait for an *update* or a *change* of a DO member instead of a value, use `TestWaitForUpdate` / `TestWaitForChange`. Both are event-based, so arm them before the stimulus that should trigger them.

When arming beforehand is impractical, the counted and flag-based forms close the race instead: `TestWaitForUpdateCountGreater` / `TestWaitForChangeCountGreater` take a count read earlier from the value handle and so also cover events that arrived in between, and `TestWaitForUpdateFlag` / `TestWaitForChangeFlag` wait on a flag that stays set until it is cleared — the more robust choice under cyclic or rapid updates. Query the Vector AI Knowledge Server for their exact signatures and for how to obtain the value handle.

`TestWaitForChange` / `TestWaitForChangeFlag` additionally **require `[EnableChangeInfo]` on the Distributed Object**, otherwise they always time out. `TestWaitForNextCall` waits for a provided method call, `TestWaitForAnswer` for the response of an async `CallAsync`.

### Timeouts, joins, background checks

`TestWaitForTimeout(ms)` writes a report entry; `TestWaitForTimeoutSilent(ms)` does not — use the silent form for short technical waits.

To wait for the first (or all) of several conditions, register them and block once:

```capl
TestJoinSignalMatch(EngineSpeed, 3000);
TestJoinMessageEvent(EngineStatus);
if (TestWaitForAnyJoinedEvent(2000) != 1)
  TestStepFail("Startup", "Neither speed nor status message arrived");
```

The join family mirrors the wait family (`TestJoinSignalInRange`, `TestJoinSysVarEvent`, `TestJoinEnvVarEvent`, `TestJoinMessageEvent`, `TestJoinUpdate`, `TestJoinChange`, `TestJoinForNextCall`, `TestJoinForAnswer`, ...); block with `TestWaitForAnyJoinedEvent` or `TestWaitForAllJoinedEvents`.

A **check** observes a condition continuously rather than at one instant — cycle times, signal ranges, dead or babbling nodes, error frames. Create it with `ChkStart_*` (e.g. `ChkStart_MsgAbsCycleTimeViolation`, `ChkStart_MsgSignalValueRangeViolation`, `ChkStart_NodeDead`, `ChkStart_ErrorFramesOccured`), steer it with `ChkControl_*` (`Start`, `Stop`, `Reset`, `Destroy`, `SetTitle`), evaluate with `ChkQuery_*` (`ChkQuery_NumEvents`, `ChkQuery_EventStatus`, ...). `TestWaitForCheckQuery` blocks until a check reports; `TestAddCondition` attaches a check to the current test case so a violation affects the verdict automatically.

## Concurrent test logic

There are no test cases in code — each `handle:` from the unit file's `test-cases:` list becomes `testCaseHandles::<Handle>`, and any handler may report against it. Write ordinary event handlers and **never block**.

```capl
variables
{
  MsTimer settleTimer;
  int eventCount = 0;
}

on testUnitStart
{
  setTimer(settleTimer, 1000);
}

on value_change MyNamespace::MyObject.MyDataMember
{
  ++eventCount;
}

on testUnitPreStop
{
  if (eventCount == 5)
    testPass(testCaseHandles::EventCount, "Event count as expected", "count = %d", eventCount);
  else
    testFail(testCaseHandles::EventCount, "Event count wrong", "count = %d, expected 5", eventCount);
}
```

- `on testUnitStart` runs before the stimulation (the `stimulation:` node of the `.vtestunit.yaml`), `on testUnitPreStop` after it and after any `test-unit-end` delay — the last point at which reporting still works.
- Report with `testPass` / `testFail` / `testInconclusive` / `testWarning` / `testComment` / `testErrorInTestSystem`, all taking `(handle, statement)` plus optional `printf`-style detail arguments.
- `TriggerTestUnitEnd()` ends the unit from code.

What belongs in each handler, how to phrase a statement, and when a verdict must be inconclusive are the same in every language — see *Writing the test logic* in the `canoe-medtech-se-tests` skill's `references/test-unit-yaml.md`.

## Common Mistakes

Failures with no compile error and no obvious symptom:

**1. `testcase` without `export`**
Compiles; the test tree does not find it, so it silently never runs.

**2. Confusing update with change**
An *update* is a new transmission; a *change* means the value differs. `TestWaitForUpdate` fires even when the value is identical.

**3. Mixing the sequential and concurrent APIs**
`TestStepPass` in concurrent logic, or `testPass` / `on testUnitStart` in a sequential `testcase`. They are different worlds — see the table at the top.

**4. Building report structure in code**
In a test unit, structure comes from `test-fixture` entries in the `.vtesttree.yaml`, never from code.

## Exact signatures

This file covers the patterns needed for typical test units, not the full Test Feature Set — that surface runs to several hundred functions. For exact signatures, overloads and the complete `ChkStart_*` / `ChkQuery_*` / diagnostics families (`TestWaitForDiagResponse`, `TestWaitForDiagRequestSent`, ...), query the `vector-ai-knowledge` MCP server before writing code.
