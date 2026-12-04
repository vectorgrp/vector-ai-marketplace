# main-classes.md

Before writing any main class or handler registration code, call the documentation search MCP tool to verify base class APIs. This file tells you what to search for, what the rules are, and what the docs will not tell you.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Application model / simulation node base class | `"MeasurementScript class"` |
| Test module base class | `"TestModule class"` |
| Structured test module | `"StructuredTestModule class"` |
| Test unit class marker | `"TestClass attribute"` |
| Dynamic handler activation | `"DynamicHandlers class"` |
| Measurement lifecycle events | `"MeasurementScript Start Stop override"` |

---

## Base Class Selection Table

| Program type | Required base class | Notes |
|---|---|---|
| Application model / simulation node | `Vector.CANoe.Runtime.MeasurementScript` | Parameterless public constructor required |
| Test module | `Vector.CANoe.TFS.TestModule` | Parameterless public constructor required |
| Structured test module | `Vector.CANoe.TFS.StructuredTestModule` | **Not supported on .NET 8+** |
| Test unit (class with event handlers) | Any class marked `[Vector.CANoe.TFS.TestClass]` | No specific base class required |

---

## Measurement Lifecycle in Application Models (`MeasurementScript`)

**`[OnStart]` and `[OnStop]` attributes do not exist.** There is no such attribute in `Vector.CANoe.Runtime`. Attempting to use them produces a compile error (`OnStartAttribute could not be found`).

Use one of these patterns instead:

### Pattern 1 — Constructor for initialisation (preferred)
CANoe instantiates the `MeasurementScript` class at measurement start. Use the constructor for one-time setup (e.g. creating a `Timer` object). The timer will not fire until explicitly started.

```csharp
public class MyNode : MeasurementScript
{
    private readonly Timer _timer;
    private bool _active = false;

    public MyNode()
    {
        // Safe to create the Timer here — it does not fire until Start() is called
        _timer = new Timer(TimeSpan.FromMilliseconds(100), OnTimerElapsed);
    }
}
```

### Pattern 2 — Override `Start()` / `Stop()` on `MeasurementScript`
`MeasurementScript` provides overridable methods `Start()` and `Stop()` that are called at measurement start and stop respectively:

```csharp
public override void Start()
{
    // Called at measurement start — safe to access bus values and start timers here
}

public override void Stop()
{
    // Called at measurement stop — clean up resources (e.g. dispose timers) here
}
```

Search: `"MeasurementScript Start Stop override"` to confirm the exact signatures.

> **Note:** `Measurement.Start` (from `Vector.Tools`) is a COM method that **starts** the measurement — it is not a C# subscribable event. Do not use `Measurement.Start +=` to hook lifecycle callbacks.

---

## Cross-Cutting Rules

### Parameterless public constructor is mandatory
Every main class must have a `public` constructor that takes no parameters. CANoe instantiates it automatically at measurement start. A missing parameterless constructor causes a runtime failure, not a compile error.

### Multiple `MeasurementScript` classes (CANoe 18+)
Since CANoe 18, multiple public classes derived from `MeasurementScript` in the same assembly are all instantiated and their event procedures are all activated. In earlier versions only one was supported.

### Static event procedures only in the main class
Event procedures decorated with `[On*]` attributes are only automatically activated when they are in the main class. Event procedures in any other class are ignored unless explicitly registered via `DynamicHandlers`.

### `DynamicHandlers` for non-main classes
To activate event procedures in a helper class, derive it from `Vector.CANoe.Runtime.DynamicHandlers` (or implement `IDynamicHandlers`) and register/deregister it explicitly. Search: `"DynamicHandlers activate"`.

---

## Version Traps

### `StructuredTestModule` is not supported on .NET 8+
Using `StructuredTestModule` as a base class on .NET 8+ causes a runtime error. Use `TestModule` instead and structure the test tree programmatically if needed.

### `[TestClass]` attribute is required in test units
In test units, any class containing event handlers or a test tree must be marked with `[Vector.CANoe.TFS.TestClass]`. Without the attribute, event handlers in the class are not activated.

---

## Common Mistakes

**1. Missing parameterless constructor**
Adding only a parameterised constructor and forgetting the no-arg one. CANoe cannot instantiate the class. Fails at measurement start.

**2. Placing event handlers in a helper class without `DynamicHandlers`**
Event handlers in non-main classes are silently ignored. No error, no warning.

**3. Using `StructuredTestModule` with .NET 8+**
Compile succeeds. Runtime fails. Use `TestModule`.

**4. Expecting only one `MeasurementScript` class to be instantiated**
On CANoe 18+ all public `MeasurementScript` subclasses are instantiated. If you have multiple and expect only one, all will run.

**5. Using `[OnStart]` or `[OnStop]` attributes**
These attributes do not exist in `Vector.CANoe.Runtime`. Using them produces `CS0246: OnStartAttribute could not be found`. Use the constructor for initialisation, or override `Start()` / `Stop()` on `MeasurementScript` for lifecycle hooks. Do not use `Measurement.Start +=` — `Measurement.Start` is a COM method that *starts* the measurement, not a subscribable C# event.
