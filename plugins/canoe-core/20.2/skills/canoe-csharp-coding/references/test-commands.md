# test-commands.md

Test command classes live in `Vector.CANoe.TFS`:

```csharp
using Vector.CANoe.TFS;   // Initialize, StateChange, InputAttribute, ExpectedAttribute
```

**Version:** .NET 4.x Test Modules and Test Units, .NET 8+ from CANoe 19.0. Search the docs for exact version entries per class.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Initialize test command | `"Initialize class test command"` |
| StateChange test command | `"StateChange class test command"` |
| Input attribute for test commands | `"Input attribute test command"` |
| Expected attribute for test commands | `"Expected attribute test command"` |
| Test command begin/end in report | `"Report TestCommandBegin TestCommandEnd"` |

---

## What Are Test Commands

Test commands are a structured way to encapsulate a stimulus + verification pair in a test case. They allow reusable, parameterized command functions that are reported as named sub-steps in the test report.

A test command function is a regular method decorated with `[Input]` and `[Expected]` attributes on its parameters, plus `Report.TestCommandBegin` / `Report.TestCommandEnd` wrapping the logic.

---

## InputAttribute

Marks a parameter of a test command function as an **input value** - a stimulus applied to the SUT.

```csharp
[SerializableAttribute]
public sealed class InputAttribute : Attribute
```

```csharp
public static void SetSpeed([Input] double targetSpeed)
{
    EngineSpeed.Value = targetSpeed;
}
```

---

## ExpectedAttribute

Marks a parameter of a test command function as an **expected value** - used to check simple value conditions within the command.

```csharp
[SerializableAttribute]
public sealed class ExpectedAttribute : Attribute
```

```csharp
public static void CheckSpeed([Expected] double expectedSpeed)
{
    if (Math.Abs(EngineSpeed.Value - expectedSpeed) < 10)
        Report.TestStepPass("Speed", "Speed within tolerance");
    else
        Report.TestStepFail("Speed", "Speed out of tolerance");
}
```

---

## Initialize Class

A built-in test command for initializing the test environment. Encapsulates setup logic that runs before the main test execution.

Search the docs for the full member list: `"Initialize class test command"`.

```csharp
// Typical usage - Initialize is used as a test command
[TestCase("My Test")]
public static void MyTest()
{
    Report.TestCommandBegin("Initialize", "Setting up test environment");
    // initialization logic
    Report.TestCommandEnd();

    // main test logic
}
```

---

## StateChange Class

A built-in test command for changing the state of the SUT. Encapsulates state transition logic.

Search the docs for the full member list: `"StateChange class test command"`.

```csharp
Report.TestCommandBegin("StateChange", "Switching to Active mode");
// state change logic
Report.TestCommandEnd();
```

---

## Full Test Command Pattern

Combine `[Input]`, `[Expected]`, `Report.TestCommandBegin`, and `Report.TestCommandEnd` to build a named, reportable command:

```csharp
[TestCase("Speed Control Test")]
public static void TestSpeedControl()
{
    SetAndVerifySpeed(100.0, 100.0);
    SetAndVerifySpeed(0.0, 0.0);
}

public static void SetAndVerifySpeed([Input] double target, [Expected] double expected)
{
    Report.TestCommandBegin("SetAndVerifySpeed",
        string.Format("Set speed to {0}, expect {1}", target, expected));

    // Stimulate
    EngineSpeed.Value = target;
    Execution.Wait(500);

    // Verify
    double actual = EngineSpeed.Value;
    if (Math.Abs(actual - expected) < 5.0)
        Report.TestStepPass("Speed", string.Format("Speed {0} within tolerance of {1}", actual, expected));
    else
        Report.TestStepFail("Speed", string.Format("Speed {0} outside tolerance of {1}", actual, expected));

    Report.TestCommandEnd();
}
```

---

## Cross-Cutting Rules

### `TestCommandBegin` / `TestCommandEnd` must be paired
Every `Report.TestCommandBegin` must have a matching `Report.TestCommandEnd`. An unpaired begin leaves the command block open in the report. Use try/finally if exceptions are possible:

```csharp
Report.TestCommandBegin("MyCommand", "Description");
try
{
    // command logic
}
finally
{
    Report.TestCommandEnd();
}
```

### `[Input]` and `[Expected]` are metadata attributes
These attributes mark parameters for reporting and tooling purposes. They do not enforce any runtime behavior by themselves - the actual stimulus and verification logic must be written explicitly.

### Test commands are reported as sub-steps
The content between `TestCommandBegin` and `TestCommandEnd` appears as a named block in the test report. The block verdict is determined by the worst `TestStep*` verdict within it, or can be forced with `TestCommandEnd(Verdict)`.

---

## Common Mistakes

**1. Unpaired `TestCommandBegin` / `TestCommandEnd`**
Leaves the command block open. Use try/finally.

**2. Relying on `[Input]` / `[Expected]` for runtime enforcement**
These are report metadata only. Write the actual check logic explicitly using `Report.TestStepPass` / `Report.TestStepFail`.

**3. Using `TestCommandEnd(Verdict)` to mask failures**
Forcing a specific verdict overrides the aggregated step verdicts. Use only when you have a deliberate reason to override.
