# version-compatibility.md

Use this file when a task involves a version constraint, when a feature may not be available on the target .NET version, or when porting code between Framework 4.x and .NET 8+. Always verify with the documentation search MCP tool for features not listed here.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Feature availability by version | `"<feature name> version"` |
| C# language version per CANoe version | `"C# language version CANoe"` |
| .NET version project configuration | `".NET version project configuration"` |
| Linux support | `"Linux .NET CANoe"` |
| Visual Studio version requirements | `"Visual Studio version CANoe .NET"` |

---

## .NET Version × CANoe Version × C# Language Version

| CANoe version | .NET 10 | .NET 8 | Framework 4.7 | Framework 4.0 |
|---|---|---|---|---|
| 20 | C# 14 | - | - | - |
| 19 | - | C# 12 | C# 7 | C# 5 |
| 13.0 SP2 | - | - | C# 7 | C# 5 |
| 13.0 | - | - | C# 5 | C# 5 |

**Visual Studio requirements:**
- .NET 10: Visual Studio 2026+
- .NET 8: Visual Studio 2022 17.8+
- Framework 4.7: Visual Studio 2017+
- Framework 4.0: Visual Studio 2010+

**Linux:** requires .NET 8+. Framework 4.x is Windows-only.

---

## Feature Availability by Area

### Event Attributes

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `[OnChange]` on signals |  from CANoe 7.0 |  from CANoe 19.0 |
| `[OnUpdate]` on signals |  silently never fires |  from CANoe 19.0 |
| `[OnUpdate]` on sysvars / DOs |  from CANoe 10.0 |  from CANoe 19.0 |
| `[OnCANFrame]` |  from CANoe 7.1 |  from CANoe 19.0 |
| `[OnAnyCANFrame]` |  from CANoe 7.1 |  from CANoe 19.0 |
| `[OnEthernetPacket]` |  from CANoe 7.6 |  from CANoe 19.2 |
| `[OnJ1939Frame]` |  from CANoe 12.0 SP3 | - |
| `[OnA429Message]` |  from CANoe 18.0 | - |
| `[OnTimer]` `bool` return |  compile error |  from CANoe 19.0 |
| `[WaitingHandler]` |  all versions |  all versions |
| C# binding attributes (`[OnTransmit*]`) |  from CANoe 15.0 |  from CANoe 19.0 |

### Wait Points (`Vector.CANoe.Threading`)

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `Execution.Wait(int)` |  from CANoe 7.0 |  from CANoe 19.0 |
| `Execution.WaitFor*` family |  from CANoe 7.0 |  from CANoe 19.0 |
| `RuntimeValue.*` (await) |  does not exist |  from CANoe 19.0 |
| `SimulationTime.AddOffset` (await) |  does not exist |  from CANoe 19.0 |
| `UserInteraction.*` (await) |  does not exist |  from CANoe 19.0 |
| `async` event procedures |  use `[WaitingHandler]` |  preferred |

### Signals, Frames, System Variables

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `.Value` read/write |  |  |
| Implicit `.Value` omission (sysvar / DO) |  compile error |  |
| Implicit `.Value` omission (signals) |  |  never supported |
| `DynamicSignal` |  from CANoe 7.5 |  from CANoe 19.0 |
| `DynamicSystemVariable` |  from CANoe 7.5 |  from CANoe 19.0 |
| `DynamicEnvironmentVariable` |  from CANoe 7.5 |  not available |
| `ISystemVariableStatic` |  |  from CANoe 19.0 |
| `Runtime.GetValue` / `SetValue` |  from CANoe 7.2 |  from CANoe 19.0 |

### Test Module Structure

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `TestModule` |  from CANoe 7.0 |  from CANoe 19.0 |
| `StructuredTestModule` |  |  not supported |
| Test Units (`[TestClass]`) |  from CANoe 8.1 SP2 |  from CANoe 19.0 |

### Distributed Objects and Binding

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `Binding` class |  from CANoe 15.0 |  from CANoe 19.0 |
| `DynamicHandlers` |  from CANoe 7.0 |  from CANoe 19.0 |
| `BindingErrorsValueEntity` |  does not exist |  from CANoe 19.0 |
| `Runtime.LastBindingError` |  does not exist |  from CANoe 19.0 |
| `Runtime.BindingErrorsOccurred` event | - |  from CANoe 19.0 |

### Ethernet and Networks

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `EthernetPacket` (legacy) |  from CANoe 7.6 |  from CANoe **19.2** |
| `EthernetNetwork`, `EthernetPort` |  from CANoe 13.0 SP2 |  from CANoe **19.2** |
| `EthernetAdapter` |  from CANoe 10.0 |  from CANoe **19.2** |
| `Networks` class |  from CANoe 13.0 SP2 |  from CANoe **19.2** |
| `OnIpAddressAdded` / `OnIpAddressRemoved` |  from CANoe 13.0 SP2 |  from CANoe **19.2** |

> **Note:** All Ethernet-related classes require CANoe **19.2** on .NET 8+, not the base 19.0 release.

### Timers

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `[OnTimer]` void return |  from CANoe 7.0 |  from CANoe 19.0 |
| `[OnTimer]` bool return |  compile error |  from CANoe 19.0 |
| `Timer` object (`Vector.Tools`) |  from CANoe 7.0 |  from CANoe 19.0 |

### Diagnostics and Reporting

| Feature | Framework 4.x | .NET 8+ |
|---|---|---|
| `Report` (Test Modules) |  from CANoe 7.0 |  from CANoe 19.0 |
| `Report` (Test Units) |  from CANoe 8.1 SP2 |  from CANoe 19.0 |
| `Diagnostics.CollectEcuInformation` (Test Modules) |  from CANoe 8.0 SP3 |  from CANoe 19.0 |
| `Diagnostics.CollectEcuInformation` (Test Units) |  from CANoe 8.1 SP2 |  from CANoe 19.0 |
| `Validation.ValidateTesterAction` |  from CANoe 9.0 SP5 |  from CANoe 19.0 |

---

## Cross-Cutting Rules

### Determine the target .NET version before writing code
Check the project's `.csproj` `<TargetFramework>` element or the CANoe configuration dialog before using any .NET 8+ feature. Using a .NET 8+ feature on a Framework 4.x project is usually a compile error, but some cases (like `[OnUpdate]` on signals) compile and silently misbehave.

### The .NET version is set in the project, not in CANoe
CANoe calls MSBuild to produce the assembly. The .NET version is controlled by `<TargetFramework>` in the `.csproj`. Changing the CANoe version does not automatically change the .NET version.

### Ethernet on .NET 8+ requires CANoe 19.2
The base .NET 8+ release is CANoe 19.0. Ethernet classes (`EthernetPacket`, `EthernetNetwork`, `EthernetPort`, `EthernetAdapter`) are only available from CANoe 19.2 on .NET 8+. Do not assume they are available on a 19.0 installation.

---

## Version Traps (Summary of the Most Dangerous)

These silently compile and misbehave - they do not produce compile errors:

| Trap | Behavior |
|---|---|
| `[OnUpdate]` on a signal, Framework 4.x | Compiles. Handler silently never fires. |
| Omitting `.Value` on a signal, .NET 8+ | Compiles. Reads object reference, not the value. Always 0 or wrong. |
| `DynamicEnvironmentVariable` on .NET 8+ | Compile error - catches early. |
| `StructuredTestModule` on .NET 8+ | Compiles. Runtime error. |
| `Execution.Wait` in app model without `[WaitingHandler]` | Compiles. Returns `WAIT_NOT_ALLOWED` at runtime. |
| `await Task.Delay` instead of `await SimulationTime.AddOffset` | Compiles. Disrupts simulation timing. |
| `[OnTimer]` bool return on Framework 4.x | Compile error - catches early. |

---

## Common Mistakes

**1. Checking CANoe version but not .NET version**
A CANoe 19 project may still target Framework 4.x. The .NET version determines which features are available, not just the CANoe version.

**2. Assuming Ethernet classes are available at CANoe 19.0 on .NET 8+**
They require 19.2. A project targeting CANoe 19.0 .NET 8+ will get a compile error on `EthernetPacket`.

**3. Using `[OnUpdate]` on a signal on Framework 4.x expecting it to fire**
It silently does nothing. Use `[OnChange]` on Framework 4.x for signals.

**4. Porting Framework 4.x code to .NET 8+ without checking `DynamicEnvironmentVariable` usage**
`DynamicEnvironmentVariable` has no .NET 8+ support. Any usage must be replaced.

**5. Assuming `StructuredTestModule` works on .NET 8+**
It does not. Replace with `TestModule`.
