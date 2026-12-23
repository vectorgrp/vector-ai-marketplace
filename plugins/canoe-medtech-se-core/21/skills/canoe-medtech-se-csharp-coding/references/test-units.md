# Test Units

Writing C# test code. The `.vtestunit.yaml` / `.vtesttree.yaml` format — structure, parameterization, traceability — is language-agnostic. Invoke the **`canoe-medtech-se-tests`** skill and read its `references/test-unit-yaml.md` before wiring anything up; this file covers only the C# side.

```csharp
using Vector.CANoe.TFS;         // TestClass, TestCase, Export, Report, Verdict, Check, ValueCheck<T>, CheckType
using Vector.CANoe.Threading;   // Execution.Wait
```

**C# runs sequential tests only.** Concurrent test logic accepts CAPL, CAPL 2 and Python but not `.cs`.

**Version:** TFS attributes and `Report` are available in test units from CANoe 8.1 SP2 on .NET Framework 4.x, and from CANoe 19.0 on .NET 8+.

> **Structure comes from the YAML, never from code.** The test unit execution order comes from the `.vtesttree.yaml`. A test unit has no `Main()` override.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Mark a class as holding test cases | `"TestClass attribute"` |
| Declare / export a test case | `"TestCase attribute"` or `"Export attribute test unit"` |
| Reusable helper, sequence, group | `"TestFunction attribute"`, `"TestSequence attribute"`, `"TestGroup attribute"` |
| Guard a test case | `"Precondition class Check"` |
| Report a step / verdict | `"Report TestStepPass TestStepFail"` |
| Verdict enum and aggregation | `"Verdict enum test unit"` |
| Group steps in the report | `"Report TestCommandBegin TestCommandEnd"` |
| Test command input/expected parameters | `"Input attribute test command"` or `"Expected attribute test command"` |
| Enrich the report header | `"Report SetEngineerInfo SetSUTInfo"` |
| Ask the tester to confirm something | `"Validation ValidateTesterAction"` |
| Value / DLC / cycle-time checks | `"ValueCheck class"`, `"DlcCheck class"`, `"AbsoluteCycleTimeCheck constructor"` |
| Check reporting mode | `"CheckType Condition Constraint Observation"` |
| Activate a check across test cases | `"check global scope test unit"` |

## Sequential test cases

Any class holding test cases or event handlers must be marked `[TestClass]` — without it the test cases are not found and handlers are silently never activated. Pair `[TestCase]` with `[Export]`: `[Export]` is what makes the method referenceable from the test tree. Neither omission produces a compile error.

```csharp
[TestClass]
public class EngineTests
{
    [Export]
    [TestCase("Engine starts", "Verifies the engine reaches idle speed")]
    public static void TestEngineStarts() { }

    [OnChange(typeof(EngineSpeed))]
    public void OnSpeedChanged() { }
}
```

A test case must be `public static`, and return either `void` or `async void` — `static` is **mandatory**, not idiomatic: an instance method (even `public`) or a `static async Task` method both compile cleanly but fail at test-unit build time with `Cannot find test case with name '<Name>'`, not a compile error. An **event handler** (`[OnChange]`, `[OnUpdate]`, `[OnTimer]`, ...) follows the opposite rule — it must be a `public` **instance** method; on .NET 10 (CANoe 20) a `static` handler compiles but silently never fires; on older .NET versions it may be a compile error. See `references/event-attributes.md`.

`[TestCase]` has four constructor forms:

```csharp
[TestCase]                                        // title set via Report.TestCaseTitle
[TestCase("My Title")]
[TestCase("My Title", "Detailed description")]
[TestCase("TC_001", "My Title", "Description")]   // with identifier
```

| Attribute | Purpose |
|---|---|
| `[Export]` | Required on anything the test tree references |
| `[TestFunction(...)]` | Reusable helper; appears in the report, sets no verdict itself |
| `[TestSequence(...)]` | Groups test cases and functions in code |
| `[TestGroup(...)]` | Groups test cases whose execution sequence is dynamic |
| `[BreakOnFail]` | Stops execution if this test case or sequence fails |
| `[TraceItem("REQ-001")]` | Links the case to a trace item |

`dotnet-preparation` / `dotnet-completion` functions of a fixture are declared the same way.

`Precondition` guards a test case. It must be the **first thing the case does**, before any stimulation or reporting, and the callback returns `bool` without setting a verdict:

```csharp
[TestCase("Fan Speed Check")]
public static void TestFanSpeed()
{
    new Precondition(() => Measurement.IsRunning).Check();
}
```

### Parameterization

Declare ordinary method parameters — **argument values come from the test tree**, via `params:` per entry or `param-values` / `param-vectors` on a `dotnet-test-case-list`:

```csharp
[Export]
[TestCase("Speed Check")]
public static void CheckSpeed(double threshold)
{
    Report.TestCaseComment("threshold = " + threshold);
}
```

The parameter count must match the tree entry. A mismatch fails the build with *"a test case named 'X' was found, but it is called with a different number of parameters"*. Enum parameters must be written fully qualified in the tree (`EngineStateEnum.Running`).

`[Values]`, `[Range]`, `[Combinatorial]`, `[Pairwise]` and `[Sequential]` belong to programmatically generated test trees (vTESTstudio) and are **not** evaluated for a `dotnet-test-case` in a hand-written `.vtesttree.yaml` — adding them without `params` produces exactly the error above. The tree's `combinatorics: sequential | pairwise | combinatorial` is the equivalent.

## Reporting and verdicts

```csharp
public enum Verdict { Passed, Failed, None, Inconclusive, ErrorInTestSystem }
```

A test case verdict is the **worst** of its steps; the unit verdict the worst of its cases: `ErrorInTestSystem > Failed > Inconclusive > Warning > Passed`. The default is `None`, so a successful check must be reported with an explicit `Report.TestStepPass` — a test case that simply does not fail is *not* a pass. C# **breaks on fail by default**: a failing test step aborts the test case. The language-agnostic rules are under *Verdicts* in the `canoe-medtech-se-tests` skill's `references/test-unit-yaml.md`.

Note that `Warning` appears in that ordering but is **not** a `Verdict` member: `Report.TestStepWarning` annotates the report and outranks a `Passed` step without ever making the case's `Verdict` anything but `Passed`. There is no way to end a test case *at* warning.

Each method below has `(title)`, `(title, description)` and `(title, description, int level)` overloads. Higher levels can be filtered out in the report filter — use them consistently.

| Method | Effect on the verdict |
|---|---|
| `Report.TestStep(...)` | none — informational |
| `Report.TestStepPass(...)` | pass |
| `Report.TestStepWarning(...)` | warning; does not fail |
| `Report.TestStepInconclusive(...)` | inconclusive |
| `Report.TestStepFail(...)` | fail |
| `Report.TestStepErrorInTestSystem(...)` | error in test system |

`Report.TestCaseComment(...)` is narrative and also sets no verdict.

```csharp
Report.TestCaseTitle("Title", "Optional subtitle");
Report.TestCaseDescription("Full description");
Report.TestCaseMeasuredValue("RPM", 3000.0, "rpm");     // measured values table
Report.TestCaseSkipped("Reason");                        // unit verdict unaffected

// Context
string  tcID        = Report.CurrentTestCaseID;
Verdict lastVerdict = Report.VerdictLastTestCase;
Report.VerdictTestunit = Verdict.Failed;   // overrides worst-case aggregation — use with care

// Header and enrichment
Report.SetEngineerInfo("Name", "Alice");
Report.SetSetupInfo("Hardware", "Vector VN1640");
Report.SetSUTInfo("ECU", "BodyControl_v2.3");
Report.AddImage("screenshot.png", "Panel state");
Report.AddWindowCapture("MyPanel", "At failure");   // not in standalone mode, not in CANoe SE
Report.FileName("MyCustomReport");                  // must be the first report call of the run
```

`Report.FileName` has no effect once any other report call has happened. In CANoe Desktop Edition it sets the report's file name *and* its path. The two-string overload `Report.TestCaseSkipped(id, reason)` is **not** valid inside a test case (runtime error).

`Report.TestCommandBegin` / `TestCommandEnd` (and `TestPatternBegin` / `TestPatternEnd`) group steps into named sub-blocks. A **test command** is that pairing applied to a reusable stimulus-plus-verification helper, whose parameters carry `[Input]` (a stimulus applied to the SUT) and `[Expected]` (the value it is checked against) so the report shows both; the `Initialize` and `StateChange` classes in `Vector.CANoe.TFS` are the prebuilt ones. Available in test units on .NET 4.x, and from CANoe 19.0 on .NET 8+ — query the Vector AI Knowledge Server for the signatures.

Every `Begin` must be closed, including on the exception path:

```csharp
Report.TestCommandBegin("SetSpeed", "Set speed to 100");
try
{
    EngineSpeed.Value = 100.0;
    Execution.Wait(500);
    Report.TestStepPass("Speed", "Speed applied");
}
finally
{
    Report.TestCommandEnd();     // or TestCommandEnd(Verdict.Passed) to force one
}
```

`Validation.ValidateTesterAction(instruction, criterion, trigger, timeout)` asks a human to confirm something. It is not allowed in standalone mode — in unattended runs it yields an error-in-test-system or fail verdict, so keep it out of automated suites.

## Waiting and checking

Wait with `Execution.Wait*` — see `references/wait-points.md` for the overloads and the rule that `await Task.Delay` is forbidden.

For evaluation, prefer a **check** over a spot measurement whenever the condition must hold over a period: a check observes continuously while active. All check classes implement `ICheck` and `IDisposable`, and offer `Activate()`, `Activate(string title)`, `Deactivate()`, `Dispose()`.

`CheckType` decides how a violation is reported:

| CheckType | Meaning |
|---|---|
| `CheckType.Condition` | **Default.** A violation fails the test. |
| `CheckType.Constraint` | Like `Condition`, for timing/protocol constraints. |
| `CheckType.Observation` | A violation produces a **warning** only. |

| Class | Constructor | Use for |
|---|---|---|
| `ValueCheck<T>` | `(CheckType, value)` | "this runtime value must **equal** this value" — signals, system variables, environment variables |
| `Check` | `(CriterionDelegate)` or `(ICriterion)`, each also with a leading `CheckType` | any other condition, including a **range** — expressed as a `[Criterion]` delegate |
| `UserCheck` | **abstract** — derive from it; base ctor `(title, description)` or `(CheckType, title, description)` | complex logic; the subclass carries the event handlers and calls `ReportViolation(...)` |
| `DlcCheck<T>` | `()` or `(CheckType)` | received DLC must match the database definition |
| `AbsoluteCycleTimeCheck<T>` | `(minMs, maxMs)` or `(CheckType, minMs, maxMs)`, each also with a leading `IFrame` | cycle time within absolute ms limits |
| `RelativeCycleTimeCheck<T>` | `(min, max)` or `(CheckType, min, max)` — `double` | cycle time within a relative tolerance |
| `OccurenceTimeCheck<T>` | `(minRelDelay, maxRelCycle)` or `(CheckType, minRelDelay, maxRelCycle)` — `double` fractions | cycle time for messages that asynchronously restart their send cycle |
| `OccurrenceCountCheck<T>` | `(minCount, maxCount, timeoutMs)` or `(CheckType, minCount, maxCount, timeoutMs)` | occurrence count within an expected range per period |

For the frame-typed checks, `T` is the generated frame type — `<Database>.Frames.<Message>`. A check may not be held in a `static` field, but it *may* be given global scope across several test cases of a test unit.

`ValueCheck<T>` tests equality only, so a range such as "temperature stays within 60..90" needs `Check` with a `[Criterion]` method. The criterion must be `static` when the test case is:

```csharp
[Criterion]
private static bool TemperatureInRange()
{
    double t = Engine.Temperature.Value;
    return t >= 60.0 && t <= 90.0;
}

[TestCase("Temperature stays in range")]
public static void TemperatureStable()
{
    using (Check inRange = new Check(CheckType.Condition, TemperatureInRange))
    {
        inRange.Activate("Engine::Temperature within 60..90");
        Execution.Wait(3000);
        inRange.Deactivate();
    }
}
```

A violated check writes its own failing step and sets the verdict. There is no API to query a check's outcome — so do **not** add a parallel polling loop just to produce a pass step; that duplicates the check and reintroduces the spot-measurement blind spot the check exists to remove.

`DlcCheck<T>` and all cycle-time checks require **database-defined** frames; use `UserCheck` for user-defined frames.

Hold a check in a local variable or an instance field — a `static` check field is not supported. Always `Deactivate()` before disposal, which with `using` means inside the block, and with `try` / `finally` if an exception can occur between `Activate()` and `Deactivate()`:

```csharp
[TestCase("Lights are on")]
public static void LightsAreOn()
{
    using (ICheck lightsOn = new ValueCheck<OnOff>(CheckType.Condition, 1))
    {
        lightsOn.Activate("Lights must stay on");
        Execution.Wait(1000);
        lightsOn.Deactivate();   // deactivate inside the using block, before Dispose runs
    }
}
```

Global scope — a check spanning several test cases — is supported. The one hard constraint is that a check may never live in a `static` variable, so keep it in an instance field of the `[TestClass]` and activate it from a fixture's `dotnet-preparation`, deactivating in `dotnet-completion`.

## Concurrent test logic

Not available in C# (see the top of this file). One unit may declare `concurrent-tests:` alongside its `sequential-tests:`, so the usual answer is not to drop the concurrent part but to write it in CAPL or Python in the same unit (see those skills' `references/test-units.md`) — its test cases then monitor the system while the C# test cases drive it.

## Common Mistakes

Failures with no compile error and no obvious symptom:

**1. Missing `[TestClass]` or `[Export]`**
Test cases and handlers are silently ignored, or unreferenceable from the tree. Neither omission is reported.

**2. A `static` event handler**
On .NET 10 (CANoe 20) it compiles and never fires; on older .NET versions it may be a compile error. Handlers are instance methods; test cases are static.

**3. Expecting `CheckType.Observation` to fail the test**
It only warns. Use `CheckType.Condition`.

**4. `Report.FileName` after another report call**
Silently has no effect — it must be the first report call of the run.

## Exact signatures

This file covers the patterns needed for typical test units, not the full API. For the complete `Report` member list and anything not covered here, query the `vector-ai-knowledge` MCP server before writing code.
