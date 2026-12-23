# wait-points.md

All wait functionality lives in `Vector.CANoe.Threading`. Add this `using` directive to any file that uses wait points:

```csharp
using Vector.CANoe.Threading;
```

Two parallel APIs exist - `Execution.*` (Framework 4.x and .NET 8+) and `await`-based methods on `RuntimeValue`, `SimulationTime`, and `UserInteraction` (.NET 8+ only). They are not interchangeable within the same call site, but both are valid in a .NET 8+ project.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Simple timeout | `"Execution Wait timeout"` |
| Wait for signal / sysvar value | `"Execution Wait signal"` or `"RuntimeValue Equal"` |
| Wait for value relation (greater, less) | `"Execution Wait Relation"` or `"RuntimeValue Greater Less"` |
| Wait for CAN frame | `"Execution WaitForCANFrame"` or `"Execution WaitForAnyCANFrame"` |
| Wait for J1939 frame | `"Execution WaitForJ1939Frame"` |
| Wait for value change | `"Execution WaitForChange"` or `"RuntimeValue Changed"` |
| Wait for value update | `"Execution WaitForUpdate"` or `"RuntimeValue Updated"` |
| Wait for update/change count | `"Execution WaitForUpdateCountGreater"` or `"RuntimeValue UpdateCountGreater"` |
| Wait for user confirmation | `"Execution WaitForConfirmation"` or `"UserInteraction Confirmation"` |
| Wait for user input | `"Execution WaitForInput"` or `"UserInteraction StringInput"` |
| Wait for network function call answer | `"Execution WaitForAnswer"` or `"Execution WaitForAllAnswers"` |
| Wait for DO function call | `"Execution WaitForNextCall"` |
| Wait for task in separate thread | `"Execution WaitForTask"` |
| Wait for value propagation (fence) | `"Execution WaitForValuePropagation"` |
| await-based timeout | `"SimulationTime AddOffset"` |
| Wait until measurement ends | `"Execution WaitUntilEnd"` |
| Wait result constants | `"WAIT_TIMEOUT WAIT_ABORTED"` |
| Enable wait in application model | `"WaitingHandler attribute"` |

---

## Execution Class - Framework 4.x and .NET 8+

`Execution` is a static class. All methods are static. It is available automatically in test units. In application models and simulation nodes, any event procedure that calls `Execution.Wait*` must be marked `[WaitingHandler]` (Framework 4.x) or `async` (.NET 8+).

### Wait Result Constants

Every `Execution.Wait*` method returns an `int`. Always check the return value in test code.

| Constant | Value | Meaning |
|---|---|---|
| `Execution.WAIT_TIMEOUT` | negative | Wait timed out before condition was met |
| `Execution.WAIT_ABORTED` | negative | Measurement was stopped during wait |
| `Execution.WAIT_NOT_ALLOWED` | negative | Called from non-test, non-snippet, non-WaitingHandler code |
| `Execution.WAIT_VALUE_STATE_RESET` | negative | Value status was reset during wait |
| `Execution.WAIT_EXCEPTION` | negative | `WaitForTask` was interrupted by an exception |
| `Execution.WAIT_ILLEGAL_RESULTVALUE` | negative | `WaitForTask` returned an invalid value |
| `Execution.WAIT_EMPTY_CALL_LIST` | negative | `WaitForAllAnswers`/`WaitForAnyAnswer` received empty list |
| positive value | > 0 | Wait succeeded |

A return value `> 0` always means success. Any negative value means failure. Pattern:

```csharp
int result = Execution.Wait(2000);
if (result == Execution.WAIT_TIMEOUT)
{
    Report.TestStepFail("Timeout", "Condition not met within 2000ms");
}
```

---

### Simple Timeout

```csharp
// Wait 500ms unconditionally
Execution.Wait(500);

// Silent wait - does not write to the TFS report
Execution.WaitSilent(/* timespan */);
```

---

### Wait for Signal / System Variable Value

The generic `Wait<T>` family waits for a bus signal, environment variable, or system variable to reach a value or fulfill a relation.

```csharp
// Wait for signal or sysvar to equal a value (no timeout - waits indefinitely)
Execution.Wait<EngineRunning>(1.0);

// Wait with timeout (milliseconds)
int result = Execution.Wait<EngineRunning>(1.0, 2000);
if (result == Execution.WAIT_TIMEOUT)
    Report.TestStepFail("EngineRunning", "Did not reach 1 within 2000ms");

// Wait for a relation
Execution.Wait<EngineSpeed>(Relation.Greater, 1000.0);
Execution.Wait<EngineSpeed>(Relation.Greater, 1000.0, 5000);

// Prefer a relation over the equality overload for a continuously changing value:
// "reaches 3000" written as Wait<T>(3000.0, timeout) can miss a signal that steps
// past 3000 between samples. Use Relation.GreaterOrEqual instead.
// Relation (Vector.CANoe.Threading): Less, LessOrEqual, Equal, UnEqual,
// GreaterOrEqual, Greater. Note the spelling UnEqual on the enum.

// Wait for system variable with non-double value (e.g. string, object)
Execution.Wait<MyNameSpace.MyStringVar>(someObject);
Execution.Wait<MyNameSpace.MyStringVar>(someObject, 2000);
```

---

### Wait for Value Entity (IValueEntityBase)

When you have a direct reference to a value entity (e.g. a DO member or a subscription state), use the non-generic overloads:

```csharp
// Wait for value entity to equal a value
Execution.Wait(someValueEntity, targetValue);
Execution.Wait(someValueEntity, targetValue, 2000);

// Wait for relation
Execution.Wait(someValueEntity, Relation.Greater, targetValue);
Execution.Wait(someValueEntity, Relation.Greater, targetValue, 2000);
```

Real-world example from a DO subscription check:

```csharp
int result = Execution.WaitForUpdateCountGreater(consumerStates[i], 1, 5000);
if (result <= 0)
    Report.TestStepFail("Subscription", "WaitForUpdateCountGreater did not return successfully");
```

---

### Wait for Change / Update

```csharp
// Wait for a signal or sysvar to change its value (generic)
Execution.WaitForChange<EngineSpeed>();
Execution.WaitForChange<EngineSpeed>(2000);

// Wait for a value entity to change (non-generic)
Execution.WaitForChange(someValueEntity);
Execution.WaitForChange(someValueEntity, 2000);

// Wait for update (fires even if value did not change)
Execution.WaitForUpdate<EngineSpeed>();
Execution.WaitForUpdate<EngineSpeed>(2000);
Execution.WaitForUpdate(someValueEntity);
Execution.WaitForUpdate(someValueEntity, 2000);

// Wait for change/update counter to exceed a value
Execution.WaitForChangeCountGreater(someValueEntity, 5UL);
Execution.WaitForChangeCountGreater(someValueEntity, 5UL, 2000);
Execution.WaitForUpdateCountGreater(someValueEntity, 5UL);
Execution.WaitForUpdateCountGreater(someValueEntity, 5UL, 2000);

// Wait for change/update flag to be set
Execution.WaitForChangeFlag(someValueEntity);
Execution.WaitForChangeFlag(someValueEntity, 2000);
Execution.WaitForUpdateFlag(someValueEntity);
Execution.WaitForUpdateFlag(someValueEntity, 2000);
```

**Change vs Update:**
- `WaitForChange` - fires only when the value is **different** from the previous value.
- `WaitForUpdate` - fires on every reception regardless of whether the value changed.

---

### Wait for CAN Frames

```csharp
// Wait for a specific typed CAN frame
CANFrame frame = new LightState();
int result = Execution.WaitForCANFrame(frame);
int result = Execution.WaitForCANFrame(frame, 2000);

// Wait for any CAN frame (any channel)
CANFrame anyFrame = new CANFrame();
Execution.WaitForAnyCANFrame(anyFrame);
Execution.WaitForAnyCANFrame(anyFrame, 2000);

// Wait for any CAN frame on a specific channel
Execution.WaitForAnyCANFrame(1, anyFrame);
Execution.WaitForAnyCANFrame(1, anyFrame, 2000);
```

After the wait, the frame object contains the received frame data.

---

### Wait for J1939 Frames

```csharp
J1939Frame frame = new MyJ1939Frame();
Execution.WaitForJ1939Frame(frame);
Execution.WaitForJ1939Frame(frame, 2000);
```

---

### Wait for Network Function Call Answers

```csharp
// Wait for a single answer
Execution.WaitForAnswer(callHandle, 2000);
Execution.WaitForAnswer(portRef, callHandle, 2000);

// Wait for all answers in a list
Execution.WaitForAllAnswers(callHandles, 2000);
Execution.WaitForAllAnswers(portRef, callHandles, 2000);

// Wait for any answer in a list
Execution.WaitForAnyAnswer(callHandles, 2000);
Execution.WaitForAnyAnswer(portRef, callHandles, 2000);
```

---

### Wait for DO Function Call

```csharp
Execution.WaitForNextCall<PortType, CallType>(/* parameters */);
```

---

### Wait for Custom Criterion

Use when the wait condition is complex and cannot be expressed as a simple value comparison. Mark the criterion method with `[Criterion]`.

```csharp
// Criterion via delegate
Execution.Wait(MyCriterionMethod);
Execution.Wait(MyCriterionMethod, 2000);

// Criterion via ICriterion implementation
Execution.Wait(myCriterionObject);
Execution.Wait(myCriterionObject, 2000);

// Frame-based criterion
Execution.Wait<LightState>(MyFrameCriterion);
Execution.Wait<LightState>(MyFrameCriterion, 2000);
```

---

### Wait for Task in Separate Thread

```csharp
// Run a task without blocking the simulation thread
Execution.WaitForTask(/* task delegate, optional timeout */);
```

Return value follows the same convention - positive = success, negative constant = failure.

---

### User Interaction Waits

```csharp
// Show Yes/No confirmation dialog
int result = Execution.WaitForConfirmation("Is the LED on?");
int result = Execution.WaitForConfirmation("Is the LED on?", 10000); // with timeout

// With unclear button option
int result = Execution.WaitForConfirmation("Is the LED on?", true, 10000);

// With image
int result = Execution.WaitForConfirmation("Is the LED on?", true, 10000,
    "imagePath", "Yes", "No");

// User input dialogs
double dVal = Execution.WaitForInput("Enter threshold:", 0.0);
long   iVal = Execution.WaitForInput("Enter count:", 0L);
string sVal = Execution.WaitForInput("Enter name:", "");

// With timeout
double dVal = Execution.WaitForInput("Enter threshold:", 5000, 0.0);
long   iVal = Execution.WaitForInput("Enter count:", 5000, 0L);
string sVal = Execution.WaitForInput("Enter name:", 5000, "");
```

**Note:** `WaitForConfirmation` and `WaitForInput` are not allowed in standalone mode. They are reported as an error in test system or fail in 2-valued verdict configurations.

---

### Infrastructure Waits

```csharp
// Fence: ensure system variable / value entity values are propagated
Execution.WaitForValuePropagation();

// Sync user files in distributed environment
Execution.WaitForUserFileSync();

// Run external application and wait for it to exit
Execution.WaitForSyscall("myapp.exe", workingDir, expectedExitCode);
Execution.WaitForSyscall("myapp.exe", workingDir, expectedExitCode, 10000);

// Wait until measurement ends (use as final command to keep monitors active)
Execution.WaitUntilEnd();
Execution.WaitUntilEnd(maxTimeout);
```

---

## RuntimeValue Class - .NET 8+ Only

`RuntimeValue` provides `await`-compatible operations. All methods return an awaitable. Must be used with `await`. Available from CANoe 19.0 / .NET 8+.

The `RuntimeValue` methods are the `.NET 8+` counterparts to `Execution.WaitForChange`, `Execution.WaitForUpdate`, and the `Execution.Wait<T>` value comparison family.

### Value Comparisons

```csharp
// Equal
await RuntimeValue.Equal<EngineRunning>(1.0);
await RuntimeValue.Equal<EngineRunning>(1.0, 2000);          // with timeout (ms)
await RuntimeValue.Equal(someValueEntity, targetValue);
await RuntimeValue.Equal(someValueEntity, targetValue, 2000);

// Not equal
await RuntimeValue.Unequal<EngineSpeed>(0.0);
await RuntimeValue.Unequal<EngineSpeed>(0.0, 2000);

// Greater / GreaterOrEqual / Less / LessOrEqual
await RuntimeValue.Greater<EngineSpeed>(1000.0);
await RuntimeValue.Greater<EngineSpeed>(1000.0, 5000);
await RuntimeValue.GreaterOrEqual<EngineSpeed>(1000.0, 5000);
await RuntimeValue.Less<EngineSpeed>(500.0, 5000);
await RuntimeValue.LessOrEqual<EngineSpeed>(500.0, 5000);

// Arbitrary relation
await RuntimeValue.RelationFulfilled<EngineSpeed>(Relation.Greater, 1000.0);
await RuntimeValue.RelationFulfilled<EngineSpeed>(Relation.Greater, 1000.0, 5000);
```

For system variables with non-double values, use the `Object` overloads:

```csharp
await RuntimeValue.Equal<MyNameSpace.MyStringVar>(someObject);
await RuntimeValue.Equal<MyNameSpace.MyStringVar>(someObject, 2000);
await RuntimeValue.Unequal<MyNameSpace.MyStringVar>(someObject, 2000);
```

### Change / Update

```csharp
// Wait for value to change (generic)
await RuntimeValue.Changed<EngineSpeed>();
await RuntimeValue.Changed<EngineSpeed>(2000);

// Wait for value to change (value entity)
await RuntimeValue.Changed(someValueEntity);
await RuntimeValue.Changed(someValueEntity, 2000);

// Wait for update (fires even if value did not change)
await RuntimeValue.Updated<EngineSpeed>();
await RuntimeValue.Updated<EngineSpeed>(2000);
await RuntimeValue.Updated(someValueEntity);
await RuntimeValue.Updated(someValueEntity, 2000);

// Wait for change/update counter
await RuntimeValue.ChangeCountGreater(someValueEntity, 5UL);
await RuntimeValue.ChangeCountGreater(someValueEntity, 5UL, 2000);
await RuntimeValue.UpdateCountGreater(someValueEntity, 5UL);
await RuntimeValue.UpdateCountGreater(someValueEntity, 5UL, 2000);

// Wait for change/update flag
await RuntimeValue.ChangeFlagSet(someValueEntity);
await RuntimeValue.ChangeFlagSet(someValueEntity, 2000);
await RuntimeValue.UpdateFlagSet(someValueEntity);
await RuntimeValue.UpdateFlagSet(someValueEntity, 2000);
```

---

## SimulationTime Class - .NET 8+ Only

Provides await-compatible timeout. Available from CANoe 19.0 / .NET 8+.

```csharp
// Wait for a time offset in milliseconds
await SimulationTime.AddOffset(500, false);      // relativeToLastEvent = false
await SimulationTime.AddOffset(500, true);       // relativeToLastEvent = true

// Wait for a time offset as TimeSpan
await SimulationTime.AddOffset(TimeSpan.FromMilliseconds(500), false);
await SimulationTime.AddOffset(TimeSpan.FromSeconds(1), true);
```

The `bool` parameter (`relativeToLastEvent`) controls whether the offset is relative to the current simulation time (`false`) or to the time of the last event that triggered the current handler (`true`).

---

## UserInteraction Class - .NET 8+ Only

Provides await-compatible user dialogs. Available from CANoe 19.0 / .NET 8+. Not allowed in standalone mode.

```csharp
// Confirmation dialog (Yes/No)
var result = await UserInteraction.Confirmation("Is the LED on?", 10000);
var result = await UserInteraction.Confirmation("Is the LED on?",
    TimeSpan.FromSeconds(10));

// With unclear button
var result = await UserInteraction.Confirmation("Is the LED on?", true, 10000);

// With image and custom button labels
var result = await UserInteraction.Confirmation("Is the LED on?", true,
    "imagePath", "Yes", "No", 10000);

// String input
string name = await UserInteraction.StringInput("Enter tester name:", 10000);
string name = await UserInteraction.StringInput("Enter tester name:",
    TimeSpan.FromSeconds(10));

// Double input
double threshold = await UserInteraction.DoubleInput("Enter threshold:", 10000);

// Integer input
long count = await UserInteraction.Int64Input("Enter count:", 10000);
```

---

## Wait Points in Application Models

Wait points in application models and simulation nodes require the event procedure to opt in explicitly. Without this, calling any `Execution.Wait*` method at runtime will fail with `WAIT_NOT_ALLOWED`.

**Framework 4.x - mark with `[WaitingHandler]`:**

```csharp
[OnChange(typeof(EngineRunning))]
[WaitingHandler]
public void OnEngineRunningChanged()
{
    int result = Execution.Wait<GearSelected>(1.0, 2000);
    if (result == Execution.WAIT_TIMEOUT)
        Output.WriteLine("Timeout waiting for gear");
}
```

**.NET 8+ - mark as `async`:**

```csharp
[OnChange(typeof(EngineRunning))]
public async void OnEngineRunningChanged()
{
    await RuntimeValue.Equal<GearSelected>(1.0, 2000);
}
```

Both approaches cause the event procedure to execute **asynchronously** - there is a small additional latency between the event occurrence and the start of the procedure.

---

## Cross-Cutting Rules

### Execution.Wait vs RuntimeValue / SimulationTime
- `Execution.Wait*` - available on both Framework 4.x and .NET 8+. Blocking call, returns `int`.
- `RuntimeValue.*`, `SimulationTime.*`, `UserInteraction.*` - **.NET 8+ only**. Must be used with `await`. Do not call without `await`.

### Never await standard .NET tasks
Only `await` methods from `Vector.CANoe.Threading`. These will silently break simulation timing or throw at runtime:

```csharp
await Task.Delay(500);            // WRONG
await httpClient.GetAsync(url);   // WRONG
```

### Timeout parameter is optional - but dangerous when omitted in tests
Without a timeout, the wait can block indefinitely if the condition is never met. Always supply a timeout in test code.

### Return value must be checked in test code
Ignoring the return value of `Execution.Wait*` means timeouts and aborts are silently swallowed:

```csharp
Execution.Wait<EngineRunning>(1.0, 2000); // WRONG in test code - result ignored
int r = Execution.Wait<EngineRunning>(1.0, 2000);
if (r == Execution.WAIT_TIMEOUT) Report.TestStepFail(...); // CORRECT
```

### WaitForConfirmation / WaitForInput not allowed in standalone mode
These show UI dialogs. They are reported as errors in automated test system execution or as fail in 2-valued verdict configurations. Do not use them in unattended test runs.

### WaitForValuePropagation as a fence
After writing to system variables or value entities and before reading back values that depend on them, call `Execution.WaitForValuePropagation()` to ensure the values have been propagated through the simulation.

---

## Version Traps

### `RuntimeValue`, `SimulationTime`, `UserInteraction` are .NET 8+ only
These classes do not exist on Framework 4.x. Using them causes a compile error.

### `SimulationTime.AddOffset` bool parameter is required
Both overloads require the `bool relativeToLastEvent` parameter - there is no single-argument overload. Omitting it is a compile error.

### `WaitingHandler` in application models (Framework 4.x)
Calling `Execution.Wait*` in a regular event procedure in an application model returns `WAIT_NOT_ALLOWED` at runtime. No compile error. Must mark with `[WaitingHandler]`.

### `async` event procedures have latency
Both `[WaitingHandler]` and `async` event procedures execute asynchronously. Do not assume the procedure starts immediately when the event fires.

---

## Common Mistakes

**1. Omitting the `using Vector.CANoe.Threading;` directive**
`Execution`, `RuntimeValue`, `SimulationTime`, and `UserInteraction` all live in `Vector.CANoe.Threading`. Without the `using` directive, none of them resolve. This is a compile error but easy to miss.

**2. Calling `Execution.Wait` in an application model without `[WaitingHandler]`**
Returns `WAIT_NOT_ALLOWED` at runtime. No compile error.

**3. Not checking the return value**
A timeout returns a negative constant. If unchecked, the test continues as if the condition was met.

**4. Using `await Task.Delay` instead of `await SimulationTime.AddOffset`**
Compiles. Disrupts simulation timing or throws at runtime.

**5. Using `RuntimeValue` / `SimulationTime` on Framework 4.x**
Compile error - these classes do not exist on Framework 4.x.

**6. Calling `RuntimeValue.*` without `await`**
Returns an awaitable object but does not wait. The wait never happens. No compile error if the return value is discarded.

**7. Omitting timeout in test code**
Wait hangs indefinitely if the condition is never met. Always supply a timeout in test code.

**8. Using `WaitForConfirmation` / `WaitForInput` in automated runs**
These require a human to interact with a dialog. In automated or standalone execution they are reported as errors or failures.

**9. Not calling `WaitForValuePropagation` before reading dependent values**
After writing to system variables or value entities, values may not have propagated yet. Use `Execution.WaitForValuePropagation()` as a fence when timing matters.
