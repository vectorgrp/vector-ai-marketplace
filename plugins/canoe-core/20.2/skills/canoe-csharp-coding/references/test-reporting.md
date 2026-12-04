# test-reporting.md

All reporting functionality lives in `Vector.CANoe.TFS`:

```csharp
using Vector.CANoe.TFS;   // Report, Validation, Verdict
```

`Report` is a static class - all methods are called directly as `Report.TestStepPass(...)` etc.

**Version:** Available in both Test Modules and Test Units on all supported .NET versions.
- .NET 4.x Test Modules: from CANoe 7.0
- .NET 4.x Test Units: from CANoe 8.1 SP2
- .NET 8+ Test Modules and Units: from CANoe 19.0

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Write a passing test step | `"Report TestStepPass"` |
| Write a failing test step | `"Report TestStepFail"` |
| Write a neutral comment | `"Report TestCaseComment"` |
| Write a warning step | `"Report TestStepWarning"` |
| Mark test as inconclusive | `"Report TestStepInconclusive"` |
| Mark test as error in test system | `"Report TestStepErrorInTestSystem"` |
| Log a measured value | `"Report TestCaseMeasuredValue"` |
| Skip a test case | `"Report TestCaseSkipped"` |
| Add image to report | `"Report AddImage"` |
| Add misc info block | `"Report AddMiscInfoBlock"` |
| Add window capture | `"Report AddWindowCapture"` |
| Set engineer / setup / SUT info | `"Report SetEngineerInfo SetSetupInfo SetSUTInfo"` |
| Get current test case info | `"Report CurrentTestCaseID CurrentTestCaseTitle"` |
| Get/set verdict | `"Report VerdictTestunit VerdictLastTestCase"` |
| Tester action validation | `"Validation ValidateTesterAction"` |

---

## Verdict Enum

```csharp
public enum Verdict
{
    Passed,
    Failed,
    None,           // Test unit only
    Inconclusive,   // Test unit only
    ErrorInTestSystem  // Test unit only
}
```

The verdict of a test case or test unit is determined by the worst verdict of its test steps:
`ErrorInTestSystem` > `Failed` > `Inconclusive` > `Warning` > `Passed`

---

## Test Step Methods

These are the core reporting methods. Each has three overloads: title only, title + description, and title + description + level.

The `level` parameter (default 0) works with the report filter in the test configuration dialog to suppress lower-priority steps from the report.

### TestStepPass

```csharp
Report.TestStepPass("Step title");
Report.TestStepPass("Step title", "Step description");
Report.TestStepPass("Step title", "Step description", 1); // level 1
```

Marks the test step as **passed**. Does not set a negative verdict on the test case.

### TestStepFail

```csharp
Report.TestStepFail("Step title");
Report.TestStepFail("Step title", "Step description");
Report.TestStepFail("Step title", "Step description", 1);
```

Marks the test step as **failed**. Sets the test case verdict to Failed.

### TestStepWarning

```csharp
Report.TestStepWarning("Step title");
Report.TestStepWarning("Step title", "Step description");
Report.TestStepWarning("Step title", "Step description", 1);
```

Marks the test step as **warning**. Does not set a failing verdict on the test case.

### TestStepInconclusive

```csharp
Report.TestStepInconclusive("Step title");
Report.TestStepInconclusive("Step title", "Step description");
Report.TestStepInconclusive("Step title", "Step description", 1);
```

Marks the test step as **inconclusive**.

### TestStepErrorInTestSystem

```csharp
Report.TestStepErrorInTestSystem("Step title");
Report.TestStepErrorInTestSystem("Step title", "Step description");
Report.TestStepErrorInTestSystem("Step title", "Step description", 1);
```

Marks the test step as **error in test system** - the most severe verdict level. Use when the test infrastructure itself has failed rather than the SUT.

### TestStep (neutral, no verdict impact)

```csharp
Report.TestStep("Step title");
Report.TestStep("Step title", "Step description");
Report.TestStep("Step title", "Step description", 1);
```

Writes a neutral informational step. Does not affect the verdict.

---

## Test Case Metadata Methods

```csharp
// Set title and description from inside a test case
// (use when not set via [TestCase] attribute constructor)
Report.TestCaseTitle("My Test Case Title");
Report.TestCaseTitle("My Test Case Title", "Optional subtitle");
Report.TestCaseDescription("Full description of this test case");

// Insert a comment - does not affect verdict
Report.TestCaseComment("Waiting for ECU to stabilize...");
Report.TestCaseComment("Note", "Additional detail here");

// Log a measured value into the measured values table
Report.TestCaseMeasuredValue("RPM", 3000.0);
Report.TestCaseMeasuredValue("RPM", 3000.0, "rpm");          // with unit
Report.TestCaseMeasuredValue("State", "Active");
Report.TestCaseMeasuredValue("Count", 42);
Report.TestCaseMeasuredValue<NetworkDB.LightSwitch.OnOff>("LightState");
Report.TestCaseMeasuredValue<NetworkDB.LightSwitch.OnOff>("LightState", "enum");

// Set function title (for [TestFunction] methods)
Report.TestFunctionTitle("My Test Function Title");

// Set sequence title
Report.TestSequenceTitle("My Sequence Title");
```

---

## Skipping Test Cases and Sequences

```csharp
// Mark a test case as skipped - verdict of test unit not affected
Report.TestCaseSkipped("Reason for skipping");
Report.TestCaseSkipped("TC_001", "Not applicable for this configuration");
// Note: the two-string overload may only be called in the context of the MainTest function

// Mark a test sequence as skipped
Report.TestSequenceSkipped("Reason for skipping");
```

---

## Test Command and Pattern Blocks

Used to group test steps into named sub-blocks within a test case:

```csharp
// Test command block
Report.TestCommandBegin("CommandName", "Description");
// ... test steps ...
Report.TestCommandEnd();                    // verdict = result of steps
Report.TestCommandEnd(Verdict.Passed);     // force a specific verdict

// Test pattern block
Report.TestPatternBegin("PatternName", "Description");
// ... test steps ...
Report.TestPatternEnd();
Report.TestPatternEnd(Verdict.Failed);
```

---

## Report Properties

```csharp
// Read current test context
int    cycle    = Report.CurrentCycle;
string tcID     = Report.CurrentTestCaseID;
string tcTitle  = Report.CurrentTestCaseTitle;
string cfgName  = Report.TestConfigurationName;
string unitName = Report.TestUnitName;

// Read verdict of the last completed test case
Verdict lastVerdict = Report.VerdictLastTestCase;

// Read or set the current test unit verdict
Verdict unitVerdict    = Report.VerdictTestunit;
Report.VerdictTestunit = Verdict.Failed;  // force verdict
```

---

## Report Metadata Methods

Use these to populate the report header with engineer, setup, and SUT information:

```csharp
// Test engineer info (appears in TestEngineer area of report)
Report.SetEngineerInfo("Name", "Alice");
Report.SetEngineerInfo("Email", "alice@example.com");

// Test setup info (appears in TestSetUp area)
Report.SetSetupInfo("Hardware", "Vector VN1640");
Report.SetSetupInfo("CANoe Version", "19.0");

// SUT info (appears in SUT area)
Report.SetSUTInfo("ECU", "BodyControl_v2.3");
Report.SetSUTInfo("SW Version", "2.3.1");
```

---

## Report Enrichment Methods

```csharp
// Add an image to the report (path to image file)
Report.AddImage("screenshot.png", "Screenshot of panel state");

// Add an external reference (URL or file path)
Report.AddExternalRef("https://jira.example.com/TC-001", "Jira ticket");

// Add extended info (raw XML or structured data - not processed by CANoe)
Report.AddExtendedInfo("<custom>data</custom>");

// Add a misc info block (key-value pairs)
Report.MiscInfoList info = new Report.MiscInfoList();
info.Add("Key1", "Value1");
info.Add("Key2", "Value2");
Report.AddMiscInfoBlock("Block Title", info);

// Add a custom info block to the report overview
Report.AddReportInfoBlock("Block Title", info);

// Capture a window screenshot (Graphics, Statistics, Data, Trace, Panel)
// Not allowed in standalone mode; errors reported as warnings
Report.AddWindowCapture("MyPanel", "Panel state at failure");

// Set the report file name
// Must be called before any other reporting function
Report.FileName("MyCustomReport");
```

---

## Validation Class

Provides interactive validation with a tester. Not allowed in standalone mode.

```csharp
Validation.ValidateTesterAction(
    "Please verify the LED is green",   // instruction shown to tester
    criterion,                           // ICriterion or CriterionDelegate
    trigger,                             // when to re-evaluate criterion
    timeout                              // milliseconds
);
```

**Note:** `ValidateTesterAction` is not allowed in standalone mode. In automated/unattended execution it is reported as an error in test system or fail in 2-valued verdict configurations.

**Version:** .NET 4.x and .NET 8+ from CANoe 9.0 SP5

---

## Complete Test Case Example

```csharp
[TestCase("Fan Speed Check", "Verifies fan speed exceeds threshold when temperature rises")]
public static void TestFanSpeedCheck()
{
    // Log setup state
    Report.TestCaseComment("Initial temperature: " + TemperatureSensor.Value);

    // Stimulate SUT
    TemperatureSensor.Value = 80.0;
    Execution.Wait(600);

    // Log measured value
    double fanSpeed = Fan1.RotationSpeed.Value;
    Report.TestCaseMeasuredValue("Fan Speed", fanSpeed, "rpm");

    // Evaluate
    if (fanSpeed > 500)
    {
        Report.TestStepPass("Fan Speed", "Fan speed " + fanSpeed + " exceeds threshold of 500 rpm");
    }
    else
    {
        Report.TestStepFail("Fan Speed", "Fan speed " + fanSpeed + " does not exceed threshold of 500 rpm");
    }
}
```

---

## Cross-Cutting Rules

### `TestStepPass` / `TestStepFail` vs `TestStep`
- `TestStepPass` and `TestStepFail` affect the test case verdict.
- `TestStep` (without Pass/Fail/Warning suffix) writes an informational entry that does **not** affect the verdict.
- `TestCaseComment` also does not affect the verdict and is intended for inline narrative, not evaluation results.

### Verdict propagation
The test case verdict is the worst of all test step verdicts. The test unit verdict is the worst of all test case verdicts. Setting `Report.VerdictTestunit` directly overrides this. Use with care.

### Report level filtering
All `TestStep*` methods accept an optional `int level` parameter (default 0). Higher levels can be filtered out in the test configuration dialog report filter. Use levels consistently across your test suite.

### `Report.FileName` must be called first
If you use `Report.FileName` to set a custom report filename, it must be called before any other reporting or test function. Calling it after reporting has started has no effect.

### `TestCaseSkipped` two-string overload restriction
The `Report.TestCaseSkipped(String, String)` overload may only be called in the context of the `Main` method of a test module. Calling it inside a test case is a runtime error.

---

## Version Traps

### Test Units available from CANoe 8.1 SP2 (Framework 4.x)
`Report` is available in Test Modules from CANoe 7.0 but in Test Units only from CANoe 8.1 SP2 on Framework 4.x.

### `AddWindowCapture` not allowed in standalone mode
Reports as a warning in the test report. Do not use in unattended automated runs.

---

## Common Mistakes

**1. Using `TestStep` expecting it to set a verdict**
`Report.TestStep(...)` is purely informational. Use `TestStepPass` or `TestStepFail` to affect the verdict.

**2. Using `TestCaseComment` as a verdict step**
Comments do not affect the verdict. If you need the report to reflect a pass or fail, use the appropriate `TestStep*` method.

**3. Calling `Report.FileName` after other report functions**
Has no effect. Must be the first report-related call.

**4. Calling `TestCaseSkipped(String, String)` inside a test case**
Two-string overload is only valid in the `Main` method context. Runtime error if called inside a test case.

**5. Forcing `Report.VerdictTestunit` without understanding propagation**
Setting the verdict directly overrides the automatic worst-case aggregation from test steps. This can mask failures.

**6. Using `Validation.ValidateTesterAction` in automated runs**
Not allowed in standalone mode. Results in an error or fail verdict in automated execution.
