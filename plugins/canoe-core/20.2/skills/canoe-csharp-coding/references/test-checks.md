# test-checks.md

Check classes live in `Vector.CANoe.TFS`:

```csharp
using Vector.CANoe.TFS;   // Check, ValueCheck<T>, UserCheck, DlcCheck<T>, ICheck, CheckType
```

All check classes implement `ICheck` and `IDisposable`. Checks must be disposed when no longer needed.

**Version:** .NET 4.x Test Modules from CANoe 7.0, Test Units from CANoe 8.1 SP2. .NET 8+ from CANoe 19.0.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Check based on custom criterion | `"Check class criterion"` |
| Check a signal/sysvar value | `"ValueCheck class"` |
| User-defined check function | `"UserCheck class"` |
| DLC check | `"DlcCheck class"` |
| Cycle time check (absolute) | `"AbsoluteCycleTimeCheck class"` |
| Cycle time check (relative) | `"RelativeCycleTimeCheck class"` |
| Occurrence time check | `"OccurenceTimeCheck class"` |
| Occurrence count check | `"OccurrenceCountCheck class"` |
| Check type (Condition/Constraint/Observation) | `"CheckType enumeration"` |
| Activate / deactivate a check | `"ICheck Activate Deactivate"` |

---

## CheckType Enumeration

Every check has a type that determines how it is reported and how it affects the test verdict:

| CheckType | Meaning |
|---|---|
| `CheckType.Condition` | **Default.** The check is evaluated while active. A failed condition marks the test as failed. |
| `CheckType.Constraint` | Like Condition, but more strict - intended for timing/protocol constraints. |
| `CheckType.Observation` | The check is evaluated but a failure only results in a warning, not a fail verdict. |

---

## ICheck Interface

All check classes implement `ICheck`. Key methods:

| Method | Description |
|---|---|
| `Activate()` | Activates the check using the default title. Assigns it as Condition/Constraint/Observation until deactivated. |
| `Activate(string title)` | Activates with a custom title used in the report. |
| `Deactivate()` | Removes the check. |
| `Dispose()` | Frees resources. **Must be called.** |

---

## Check Class (Custom Criterion)

Use when the condition cannot be expressed as a simple value comparison.

```csharp
public sealed class Check : ICheck, IDisposable
```

### Constructors

| Constructor | Description |
|---|---|
| `Check(CriterionDelegate)` | Default type (Condition) with a delegate |
| `Check(ICriterion)` | Default type (Condition) with an ICriterion implementation |
| `Check(CheckType, CriterionDelegate)` | Explicit type with a delegate |
| `Check(CheckType, ICriterion)` | Explicit type with an ICriterion implementation |

```csharp
// Custom criterion via delegate
[Criterion]
private bool IsEngineRunning()
{
    return EngineRunning.Value > 0;
}

[TestCase("Engine Running Check")]
public static void TestEngineRunning()
{
    using (Check engineCheck = new Check(CheckType.Condition, IsEngineRunning))
    {
        engineCheck.Activate("Engine must be running");
        Execution.Wait(2000);
        engineCheck.Deactivate();
    }
}
```

---

## ValueCheck\<T\> Class (Signal / Sysvar / EnvVar Value)

Use when the check is simply "this runtime value must equal this value".

```csharp
public sealed class ValueCheck<T> : ICheck, IDisposable
    where T : class
```

`ValueCheck<T>` has no public constructors listed in the docs - it is constructed via the `ICheck` interface factory. In practice it is used as shown in the Vector example:

```csharp
[TestCase]
public static void LightsAreOn()
{
    // Check that LightSwitch.OnOff equals 1 (a Condition)
    ICheck lightsOnCondition = new ValueCheck<OnOff>(CheckType.Condition, 1);
    lightsOnCondition.Activate();

    // ... do something while check is active ...
    Execution.Wait(1000);

    lightsOnCondition.Deactivate();
    lightsOnCondition.Dispose();
}
```

```csharp
// As an Observation (failure = warning, not fail)
ICheck speedObservation = new ValueCheck<EngineSpeed>(CheckType.Observation, 3000.0);
speedObservation.Activate("Engine speed observation");
Execution.Wait(5000);
speedObservation.Deactivate();
speedObservation.Dispose();
```

---

## UserCheck Class (Custom Check Function)

Use when the check logic is complex and expressed as a user-defined function.

```csharp
public sealed class UserCheck : ICheck, IDisposable
```

Search the docs for constructor signatures: `"UserCheck class constructor"`.

```csharp
// Typical usage pattern
UserCheck myCheck = new UserCheck(CheckType.Condition, MyCheckFunction, triggerSignal);
myCheck.Activate("My custom check");
Execution.Wait(2000);
myCheck.Deactivate();
myCheck.Dispose();
```

---

## DlcCheck\<T\> Class

Monitors whether the DLC of a received message matches the value defined in the network database. Not available for user-defined (non-database) frames.

```csharp
public sealed class DlcCheck<T> : ICheck, IDisposable
```

```csharp
// Check DLC of LightState message while active
using (ICheck dlcCheck = new DlcCheck<NetworkDB.Frames.LightState>(CheckType.Condition))
{
    dlcCheck.Activate("LightState DLC check");
    Execution.Wait(2000);
    dlcCheck.Deactivate();
}
```

---

## Cycle Time Check Classes

All cycle time checks monitor whether a message's cycle time is within an expected range while the check is active. Not available for user-defined frames.

### AbsoluteCycleTimeCheck\<T\>

The range is specified in absolute terms (milliseconds).

```csharp
// Search docs for exact constructor signature: "AbsoluteCycleTimeCheck constructor"
using (ICheck cycleCheck = new AbsoluteCycleTimeCheck<NetworkDB.Frames.LightState>(
    CheckType.Condition, minMs, maxMs))
{
    cycleCheck.Activate("LightState cycle time");
    Execution.Wait(5000);
    cycleCheck.Deactivate();
}
```

### RelativeCycleTimeCheck\<T\>

The range is specified relative to the message's nominal cycle time (e.g. ±10%).

```csharp
// Search docs for exact constructor: "RelativeCycleTimeCheck constructor"
using (ICheck relCheck = new RelativeCycleTimeCheck<NetworkDB.Frames.LightState>(
    CheckType.Condition, tolerancePercent))
{
    relCheck.Activate("LightState relative cycle time");
    Execution.Wait(5000);
    relCheck.Deactivate();
}
```

### OccurenceTimeCheck\<T\>

Monitors cycle time for messages that can asynchronously restart their send cycle (calculated from message delay and cycle times).

### OccurrenceCountCheck\<T\>

Monitors whether message occurrence count is within the expected range.

For exact constructor signatures of these classes, search: `"OccurenceTimeCheck constructor"` and `"OccurrenceCountCheck constructor"`.

---

## Global vs Test Case Scope

Checks can be used in two scopes:

**Global scope** - activated at the test module/unit level, active across multiple test cases:
```csharp
// In Main() - active for the entire test run
ICheck globalCheck = new ValueCheck<EngineRunning>(CheckType.Constraint, 1);
globalCheck.Activate("Engine must always be running");
// ... run test cases ...
globalCheck.Deactivate();
globalCheck.Dispose();
```

**Test case scope** - activated and deactivated within a single test case:
```csharp
[TestCase]
public static void MyTest()
{
    using (ICheck check = new ValueCheck<OnOff>(CheckType.Condition, 1))
    {
        check.Activate();
        Execution.Wait(1000);
        check.Deactivate();
    }
}
```

---

## Cross-Cutting Rules

### Checks cannot be static variables
The docs state explicitly: *"Checks cannot be used as static variable."* Declare checks as local variables or instance fields, never as `static` class members.

### Always deactivate before disposing
Call `Deactivate()` before `Dispose()`. Disposing an active check without deactivating may leave the check in an inconsistent state.

### `using` wraps both Activate and Deactivate
When using `using` for automatic disposal, call `Deactivate()` explicitly before the `using` block exits or ensure the `Deactivate()` is inside the `using`:

```csharp
using (ICheck check = new ValueCheck<OnOff>(CheckType.Condition, 1))
{
    check.Activate();
    Execution.Wait(1000);
    check.Deactivate();  // deactivate before Dispose() is called
}
```

### `CheckType.Observation` does not fail the test
A failed Observation results in a **warning**, not a fail verdict. Use `Condition` when failure of the check must fail the test.

### Cycle time and DLC checks require database-defined frames
`DlcCheck<T>`, `AbsoluteCycleTimeCheck<T>`, `RelativeCycleTimeCheck<T>`, `OccurenceTimeCheck<T>`, and `OccurrenceCountCheck<T>` are not available for user-defined frames. Use `UserCheck` for custom frame monitoring.

---

## Version Traps

### Test Units available from CANoe 8.1 SP2 (Framework 4.x)
Check classes are available in Test Modules from CANoe 7.0 but in Test Units only from CANoe 8.1 SP2.

---

## Common Mistakes

**1. Declaring a check as a static variable**
Explicitly forbidden. Checks must not be `static` class members.

**2. Disposing without deactivating**
Always call `Deactivate()` before `Dispose()`. Use a try/finally pattern if an exception might occur between `Activate()` and `Deactivate()`.

**3. Using `CheckType.Observation` expecting it to fail the test**
Observation failures produce warnings, not fail verdicts. Use `CheckType.Condition` to fail the test.

**4. Using `DlcCheck` or cycle time checks on user-defined frames**
These check types require database-defined frames. Use `UserCheck` for user-defined frames.

**5. Not disposing checks**
Checks implement `IDisposable`. Always use `using` or call `Dispose()` explicitly.
