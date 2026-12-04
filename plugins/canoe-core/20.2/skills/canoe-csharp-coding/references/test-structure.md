# test-structure.md

Test structure attributes and classes live in `Vector.CANoe.TFS`:

```csharp
using Vector.CANoe.TFS;   // TestCase, TestFunction, TestGroup, TestSequence, TestFactory, etc.
```

**Version:** All attributes below are available in Test Modules from CANoe 7.0 and Test Units from CANoe 8.1 SP2, and on .NET 8+ from CANoe 19.0, unless noted otherwise.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Define a test case | `"TestCase attribute"` |
| Define a test function | `"TestFunction attribute"` |
| Define a test group | `"TestGroup attribute"` |
| Define a test sequence | `"TestSequence attribute"` |
| Build a test tree programmatically | `"TestFactory attribute"` |
| Parameterized test cases | `"Values attribute Range attribute"` |
| Combinatorial / pairwise test trees | `"Combinatorial Pairwise Sequential attribute"` |
| Break on fail | `"BreakOnFail attribute"` |
| Precondition | `"Precondition class"` |
| Export a function as interface | `"Export attribute"` |
| Assign trace item ID | `"TraceItem attribute"` |
| Test unit class marker | `"TestClass attribute"` |
| Structured test module | `"StructuredTestModule class"` |
| TestModule Main method | `"TestModule Main"` |

---

## Program Structure

### TestModule

Derive from `TestModule` and override `Main`. The `Main` method is the test flow control entry point - call test cases from here.

```csharp
public class MyTestModule 
{
    public override void Main()
    {
        // Call test cases here
        TCCheckSpeed();
        TCCheckLights();
    }

    [Export]
    [TestCase("Check Speed", "Verifies engine speed")]
    public static void TCCheckSpeed()
    {
        // test logic
    }
}
```

`TestModule` properties:

| Property | Description |
|---|---|
| `Description` | Sets the description written to the test report |
| `Title` | Sets the title written to the test report |
| `Verdict` | Returns the current verdict of the test module |
| `VerdictLastTestCase` | Returns the verdict of the last completed test case |
| `VerdictModule` | Gets or sets the current verdict of the test module |

Test group methods on `TestModule`:

```csharp
this.TestGroupBegin("GroupName", "Description");
// ... test cases ...
this.TestGroupEnd();

// Three-argument overload with identifier
this.TestGroupBegin("TC_GROUP_001", "GroupName", "Description");
this.TestGroupEnd();
```

---

## Test Case Attribute

Mark a method as a test case. The method must be `public static void` or `public void`.

```csharp
// No title - set title inside via Report API
[TestCase]
public static void MyTestCase() { }

// With title
[TestCase("My Title")]
public static void MyTestCase() { }

// With title and description
[TestCase("My Title", "Detailed description of what this tests")]
public static void MyTestCase() { }

// With identifier, title, and description
[TestCase("TC_001", "My Title", "Description")]
public static void MyTestCase() { }
```

**Test cases can have parameters** - used with `[Values]` or `[Range]` for parameterized execution:

```csharp
[TestCase("Speed Threshold Check")]
[Values(typeof(double), 50.0, 100.0, 150.0)]  // parameter values
public static void CheckSpeed(double threshold)
{
    // threshold takes each value in a separate run
}
```

---

## TestFunction Attribute

Marks a method as a test function - a reusable helper that can be called from multiple test cases. Test functions appear in the report but do not directly set the test case verdict.

```csharp
[TestFunction("My Test Function", "Description")]
public static void MyHelper(int param)
{
    // reusable test logic
    Report.TestFunctionTitle("My Test Function");
}
```

---

## TestGroup Attribute

Marks a method as a test group. Test cases called within the group are not individually disabled in structured test modules. Use when the execution sequence is dynamic.

```csharp
[TestGroup("My Group", "Description")]
public static void MyTestGroup()
{
    TCCheckSpeed();
    TCCheckLights();
}
```

---

## TestSequence Attribute

Marks a method as a test sequence - a higher-level grouping that can contain test cases and test functions.

```csharp
[TestSequence("My Sequence", "Description")]
public static void MySequence()
{
    TCCheckSpeed();
    TCCheckLights();
}
```

---

## TestFactory and TestFactory Attribute

Used to build the test tree programmatically at runtime. The method marked with `[TestFactory]` is called to set up the tree. Multiple `[TestFactory]` methods are allowed.

```csharp
[TestFactory]
public void BuildTestTree()
{
    TestFactory.Add(new _void(TCCheckSpeed), "Check Speed", "Description");
    TestFactory.Add(new FctDel_double(CheckSpeedThreshold), "Speed Threshold", "Description");
}
```

`ITestTree` methods:
- `TestFactory.Add(delegate, title, description)` - adds a single test element
- `TestFactory.AddRange(...)` - adds a range of parameterized elements

Predefined delegate types for common signatures:

| Delegate | Signature |
|---|---|
| `_void` | `void()` |
| `FctDel_double` | `void(double)` |
| `FctDel_int` | `void(int)` |
| `FctDel_string` | `void(string)` |
| `FctDel_bool` | `void(bool)` |
| `FctDel_double_double` | `void(double, double)` |
| `FctDel_int_string` | `void(int, string)` |
| (and many more combinations) | see TFS namespace |

---

## Parameterized Tests

Use `[Values]` or `[Range]` on parameters to generate a test tree list:

```csharp
// Values: explicit list
[TestCase("Speed Check")]
[Values(typeof(double), 50.0, 100.0, 150.0)]
public static void CheckSpeed(double threshold) { }

// Range: min to max with step
[TestCase("Speed Range Check")]
[Range(typeof(double), 50.0, 150.0, 25.0)]  // 50, 75, 100, 125, 150
public static void CheckSpeedRange(double threshold) { }
```

For multiple parameters, control how combinations are built:

```csharp
[TestCase("Multi-param Check")]
[Combinatorial]   // all combinations (default)
[Values(typeof(double), 10.0, 20.0)]
[Values(typeof(int), 1, 2, 3)]
public static void CheckMulti(double speed, int gear) { }

[TestCase("Pairwise Check")]
[Pairwise]        // pairwise combinations (fewer runs)
[Values(typeof(double), 10.0, 20.0, 30.0)]
[Values(typeof(int), 1, 2, 3)]
public static void CheckPairwise(double speed, int gear) { }

[TestCase("Sequential Check")]
[Sequential]      // first value of each parameter together, then second, etc.
[Values(typeof(double), 10.0, 20.0)]
[Values(typeof(int), 1, 2)]
public static void CheckSequential(double speed, int gear) { }
```

---

## BreakOnFail Attribute

Stops test execution if the test case or sequence fails. Apply to a test case or test sequence method.

```csharp
[TestCase("Critical Check")]
[BreakOnFail]
public static void CriticalCheck()
{
    // if this fails, execution stops
}
```

---

## Precondition Class

Sets a precondition that must be fulfilled before the test case proceeds. Must be called at the beginning of the test case. The precondition callback must return `bool` and must not set a verdict.

```csharp
[TestCase("Fan Speed Check")]
public static void TestFanSpeed()
{
    new Precondition(() => Measurement.IsRunning).Check();
    // test proceeds only if Measurement.IsRunning is true
}
```

---

## TestClass Attribute

Required for any class in a Test Unit that contains event handlers or a test tree. Without it, event handlers in the class are not activated.

```csharp
[TestClass]
public class MyTestClass
{
    [TestCase("My Test")]
    public static void MyTest() { }

    [OnChange(typeof(EngineSpeed))]
    public void OnSpeedChanged() { }
}
```

---

## Export Attribute

Marks a function as an interface function - callable from outside the test module/unit.

```csharp
[Export]
[TestCase("My Test", "Description")]
public static void MyExportedTest() { }
```

---

## TraceItemAttribute

Assigns a unique trace item ID to a test case for external traceability (e.g. requirements management).

```csharp
[TestCase("Speed Check")]
[TraceItem("REQ-001")]
public static void CheckSpeed() { }
```

---

## StructuredTestModule

Derive from `StructuredTestModule` instead of `TestModule` when you want the test structure to be visible in the CANoe execution dialog, allowing individual test cases and groups to be enabled/disabled before the run.

```csharp
public class MyStructuredModule : StructuredTestModule
{
    public override void Main()
    {
        TCCheckSpeed();
    }

    [TestCase("Check Speed", "Verifies engine speed")]
    public static void TCCheckSpeed() { }
}
```

**Not supported on .NET 8+.** Use `TestModule` instead.

---

## Cross-Cutting Rules

### Test cases must be `public static void` or `public void`
Test case methods cannot have return values and must be public. A non-void return type compiles but the method will not be recognized as a test case.

### `[TestClass]` is required in Test Units
In test units, any class containing event handlers or a test tree must be marked `[TestClass]`. Without it, handlers are silently not activated and test cases are not found.

### `[TestGroup]` disables individual test case toggling
In structured test modules, test cases inside a `[TestGroup]` method cannot be individually disabled in the execution dialog. Use `[TestGroup]` only when the execution sequence is dynamic. Use `TestGroupBegin`/`TestGroupEnd` for static groups where individual toggling is desired.

### `Precondition` must be called at the beginning of a test case
The precondition callback must not set a verdict. Call it before any stimulation or reporting.

### Parameters require `[Values]` or `[Range]`
A test case method with parameters will not be callable without the corresponding `[Values]` or `[Range]` attribute defining the parameter values. Without them the test case does not appear in the test tree.

---

## Version Traps

### `StructuredTestModule` not supported on .NET 8+
Compile succeeds but runtime fails. Use `TestModule` on .NET 8+.

### Test Units available from CANoe 8.1 SP2 (Framework 4.x)
All TFS attributes work in Test Modules from CANoe 7.0 but in Test Units only from CANoe 8.1 SP2 on Framework 4.x.

---

## Common Mistakes

**1. Non-static test case method when the class is used as a Test Unit**
Test case methods should be `public static void`. A non-static method may still work but is non-idiomatic and can cause issues with `[TestClass]` usage.

**2. Missing `[TestClass]` on a Test Unit class**
Event handlers and test cases in the class are silently ignored. No compile error.

**3. Using `[TestGroup]` when individual test case toggling is needed**
Test cases inside `[TestGroup]` cannot be individually disabled. Use `TestGroupBegin`/`TestGroupEnd` instead.

**4. Parameters without `[Values]` or `[Range]`**
The test case does not appear in the test tree. No compile error.

**5. Using `StructuredTestModule` on .NET 8+**
Runtime error. Use `TestModule`.

**6. Calling `Precondition` after test stimulation has started**
The precondition must be checked at the very beginning of the test case before any other actions.
