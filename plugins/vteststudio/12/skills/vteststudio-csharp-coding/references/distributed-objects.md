# distributed-objects.md

Distributed object (DO) access lives in `Vector.CANoe.Runtime`:

```csharp
using Vector.CANoe.Runtime;   // Binding, DynamicHandlers, BindingErrorsValueEntity
```

Generated DO classes (from `.vcdl` files) are available under the user-chosen namespace without a `using` directive. Never invent the canonical member path (`Ns1::Ns2::doName.member[i].subMember`). If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it to find the path and its metadata. Otherwise read the project's own vCDL files. If you cannot find a symbol, ask the user.

**From the canonical path to C#:** replace every `::` with `.`; keep the member dots and `[i]` indexes; append `.Value` for value access (omittable on .NET 8+ via implicit conversion). Example: `VehicleSystems::Powertrain::Battery::batteryMonitorDO.status.health` → `VehicleSystems.Powertrain.Battery.batteryMonitorDO.status.health.Value`. Metadata decides the value shape: a **linear** encoding means `.Value` accepts/returns the physical `double` (explicit phys/raw access: `references/value-representations.md`); a **textual/enum** encoding means `.Value` is the nullable enum type (see below); enum literals and named constants also join with `.` (`Ns.EnumType.LITERAL`, `Ns.SOME_CONST.Value`). Writing an effectively-consumed member (direction + `isReversed` from the metadata) is a compile error (`CS0272`).

> **Service-oriented communication** (SOME/IP, consumer/provider port model, service discovery) is covered in `references/service-oriented-comms.md`. This file covers the core DO infrastructure: C# binding, dynamic handler registration, and binding error handling.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| C# binding for DO members | `"Binding class distributed object"` |
| Set received value on a DO member | `"Binding ValueReceived"` |
| Set call at provider side | `"Binding CallReceived"` |
| Set returned value at consumer side | `"Binding ReturnReceived"` |
| Create call context for provider | `"Binding CreateProviderCallContext"` |
| Create call context for consumer | `"Binding CreateConsumerCallContext"` |
| Set announcement state | `"Binding AnnouncementStateReceived"` |
| Set subscription state | `"Binding SubscriptionStateReceived"` |
| Dynamic handler registration | `"DynamicHandlers class"` or `"Runtime RegisterHandlers"` |
| React to binding errors | `"BindingErrorsValueEntity"` or `"Runtime LastBindingError"` |
| DO subscription/announcement state | `"DOSubscriptionState DOAnnouncementState"` |
| Reset DO values | `"TestResetNamespaceDistObjValues"` |
| vCDL namespace/interface access | `search "vCDL distributed object interface"` |

---

## Generated DO Classes

For every distributed object defined in a `.vcdl` file, CANoe generates concrete classes under the user-chosen namespace. These provide type-safe access to members (data, events, fields, methods).

### Reading and Writing DO Member Values

```csharp
// Read a provided data member
double temp = MyDO.ProvidedTemperature.Value;

// Write a provided data member
MyDO.ProvidedTemperature.Value = 25.0;

// .NET 8+ implicit conversion (DO members only, not signals)
MyDO.ProvidedTemperature = 25.0;
```

### Reacting to DO Member Changes

**Always use `MemberIDs` string constants — not `typeof()` — for DO member event attributes.** Using `typeof(MyDO.Member)` compiles silently but the handler never fires (see `event-attributes.md` Universal Rules).

```csharp
// Attribute form — fires on value change
[OnChange(MyDO.MemberIDs.ProvidedTemperature)]
public void OnTemperatureChanged()
{
    Output.WriteLine("Temperature: " + MyDO.ProvidedTemperature.Value);
}

// Attribute form — fires on any update (same value or different)
[OnUpdate(MyDO.MemberIDs.ProvidedTemperature)]
public void OnTemperatureUpdated() { }

// Event subscription form
MyDO.ProvidedTemperature.OnChange += OnTemperatureChanged;
```

---

## Binding Class

Provides services for the C# binding of distributed objects. Used when CANoe's DO simulation side is set to C# binding — the C# code is responsible for receiving and transmitting values, calls, and returns.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 15.0 · .NET 8+ from CANoe 19.0

All methods are static.

### Setting Received Values

Use when a value arrives from an external system (e.g. gRPC, REST) and needs to be injected into the CANoe DO model:

```csharp
// Inject a received value into a DO member (multiple typed overloads)
Binding.ValueReceived(MyDO.ConsumedTemperature, 25.0);         // double
Binding.ValueReceived(MyDO.ConsumedTemperature, 25);            // int
Binding.ValueReceived(MyDO.ConsumedTemperature, 25L);           // long
Binding.ValueReceived(MyDO.ConsumedTemperature, "Active");      // string
Binding.ValueReceived(MyDO.ConsumedTemperature, MyEnum.On);     // enum
Binding.ValueReceived(MyDO.ConsumedTemperature, rawBytes);      // byte[] for structs/arrays with fixLayout

// Generic overload — async on .NET 8+, sync otherwise
Binding.ValueReceived<MyType>(MyDO.ConsumedTemperature, value);
```

The `byte[]` overload is preferred for structs and arrays with fixed layout (`fixLayout` attribute in vCDL) when the binary representation can be easily constructed — it can improve performance compared to setting members individually.

### Provider Side: Receiving a Call

Use in `[OnTransmitCall]` handlers when a call from the consumer needs to be forwarded to an external system:

```csharp
// Create a call context for the provider side
Binding.CreateProviderCallContext(MyDO.Divide, requestID,
    out MyDO_Types.Divide.BindingCallContext callContext);

using (callContext)
{
    callContext.x = inputX;
    callContext.y = inputY;
    // .NET 4.x: synchronous
    Binding.CallReceived(MyDO.Divide, callContext);
    // .NET 8+: returns a Task — await or .Wait() before disposing context
    var task = Binding.CallReceived(MyDO.Divide, callContext);
    task.Wait();
}
```

### Consumer Side: Receiving a Return

Use in `[OnTransmitReturn]` handlers when a return from an external system needs to be injected back into CANoe:

```csharp
// Create a call context for the consumer side
Binding.CreateConsumerCallContext(MyDO.Divide, requestID,
    out MyDO_Types.Divide.BindingCallContext callContext);

using (callContext)
{
    callContext.Result = returnValue;
    callContext.success = true;
    // .NET 4.x: synchronous
    Binding.ReturnReceived(MyDO.Divide, callContext);
    // .NET 8+: returns a Task
    await Binding.ReturnReceived(MyDO.Divide, callContext);
}
```

### Announcement and Subscription State

```csharp
// Set announcement state on a provided member
Binding.AnnouncementStateReceived(MyDO.ProvidedData, DOAnnouncementState.Announced);

// Set subscription state on a consumed member
Binding.SubscriptionStateReceived(MyDO.ConsumedData, DOSubscriptionState.Subscribed);
```

---

## DynamicHandlers Class

Abstract base class for helper classes that contain event handlers but are not the main module class. Deriving from `DynamicHandlers` automatically registers handlers on instantiation and unregisters them on disposal.

**Namespace:** `Vector.CANoe.Runtime`
**Implements:** `IDynamicHandlers`, `IDisposable`
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

Supported handler types in derived classes: `[OnChange]`, `[OnTimer]`, `[OnKey]`, and other `[On*]` attributes.

### Pattern: Derive and Instantiate

```csharp
// Helper class with its own event handlers
public class TemperatureMonitor : DynamicHandlers
{
    [OnChange(MyDO.MemberIDs.ProvidedTemperature)]
    public void OnTemperatureChanged()
    {
        Output.WriteLine("Temperature: " + MyDO.ProvidedTemperature.Value);
    }

    [OnTimer(1000)]
    public void PeriodicCheck()
    {
        // fires every 1000ms while this instance is alive
    }
}

// In the main class — use override Start()/Stop() (NOT [OnStart]/[OnStop] — those don't exist)
public class MySimNode : MeasurementScript
{
    private TemperatureMonitor _monitor;

    public override void Start()
    {
        _monitor = new TemperatureMonitor(); // handlers activated on construction
    }

    public override void Stop()
    {
        _monitor?.Dispose(); // handlers deactivated on disposal
    }
}
```

### Alternative: Runtime.RegisterHandlers / UnregisterHandlers

For classes that do not derive from `DynamicHandlers`, use `Runtime.RegisterHandlers` and `Runtime.UnregisterHandlers` directly:

```csharp
MyHelperClass helper = new MyHelperClass();
Runtime.RegisterHandlers(helper);     // activate handlers

// later:
Runtime.UnregisterHandlers(helper);   // deactivate — do NOT call from a finalizer
```

**Do not call `Runtime.UnregisterHandlers` from a finalizer.** The remarks on `UnregisterHandlers` state this explicitly.

---

## BindingErrorsValueEntity Class

Provides access to the last DO binding error. Accessed via `Runtime.LastBindingError`.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 8+ from CANoe 19.0 only — **not available on Framework 4.x**

**Key properties:**

| Property | Description |
|---|---|
| `BindingType` | Identifies the binding type (e.g. SOME/IP, gRPC) |
| `ErrorCode` | Binding-specific error code |
| `SubErrorCode` | Binding-specific sub-error code |
| `ErrorMessage` | Human-readable error description |
| `ErrorObject` | Identifies the DO member where the error occurred |
| `Timestamp` | Timestamp of the last update |
| `TimestampOriginal` | Timestamp before synchronization |

**Events:**

| Event | Description |
|---|---|
| `OnChange` | Fires when a new binding error occurs (value changed) |
| `OnUpdate` | Fires on every binding error update |

### Subscribing to Binding Errors

```csharp
// React to every new binding error
Runtime.LastBindingError.OnUpdate += () =>
{
    Output.WriteLine(
        $"Error in {Runtime.LastBindingError.BindingType} binding: " +
        $"{Runtime.LastBindingError.ErrorMessage} " +
        $"(error code {Runtime.LastBindingError.ErrorCode}," +
        $"{Runtime.LastBindingError.SubErrorCode}) " +
        $"at object {Runtime.LastBindingError.ErrorObject}");
};
```

Alternatively, use the `[OnUpdate]` attribute:

```csharp
[OnUpdate(typeof(BindingErrorsValueEntity))]
public void OnBindingError()
{
    Output.WriteLine("Binding error: " + Runtime.LastBindingError.ErrorMessage);
}
```

---

## TestResetNamespaceDistObjValues Class (TFS)

Available in `Vector.CANoe.TFS`. Allows resetting a DO object, namespace, or member to its default state from within a test unit. Search the docs for exact usage: `"TestResetNamespaceDistObjValues"`.

---

## Cross-Cutting Rules

### C# binding vs standard DO access
Standard DO access (reading/writing `.Value` directly) works when CANoe's simulation handles the DO. C# binding (`Binding.*`) is needed only when the C# code is configured as the binding implementation — i.e. when the `.vcdl` declares `[Binding="C#"]`. Do not use `Binding.*` methods for DO members that are not configured for C# binding.

### `DynamicHandlers` registration is automatic on construction
When you instantiate a class derived from `DynamicHandlers`, the handlers are registered immediately. You do not need to call `Runtime.RegisterHandlers` explicitly. This is different from a plain helper class where you must call `Runtime.RegisterHandlers` manually.

### `DynamicHandlers` disposal deactivates all handlers
Disposing a `DynamicHandlers`-derived instance unregisters all its handlers. This is the clean way to scope handler lifetimes.

### `CallReceived` context must not be disposed too early (.NET 8+)
On .NET 8+, `Binding.CallReceived` returns a `Task`. The call context must not be disposed before the task completes. Always call `.Wait()` on the task or `await` it before the `using` block exits.

### `BindingErrorsValueEntity` is .NET 8+ only
`Runtime.LastBindingError` and `BindingErrorsValueEntity` do not exist on Framework 4.x. On Framework 4.x, use `Runtime.BindingErrorsOccurred` event (check if available) or search the docs for the Framework 4.x binding error pattern.

### `DOSubscriptionState` and `DOAnnouncementState` enumerations
Used with `Binding.SubscriptionStateReceived` and `Binding.AnnouncementStateReceived`. Search the docs for the full enum values: `"DOSubscriptionState enumeration"` and `"DOAnnouncementState enumeration"`.

### Type library XML: `Impl` / `Symb` annotation and `.Value` return type for enum members

When reading the generated type library XML (`.xml` file alongside the `.dll`), enum-typed DO struct fields show two annotations:

```xml
<br/>Impl: <see cref="T:System.Int64"/> command
<br/>Symb: <see cref="T:MyNamespace.MyEnum"/> command
```

- **`Impl:`** — the underlying integer storage type (e.g. `Int64`).
- **`Symb:`** — the symbolic enum type exposed via `.Value`.

**`.Value` returns the `Symb` type** (the enum), **not** the `Impl` type (the integer). Attempting to assign `.Value` to `long` produces `CS0266: Cannot implicitly convert type 'MyEnum?' to 'long'`.

The returned enum type is **nullable** (`MyEnum?`) because the field may be unset. Use nullable comparison or `HasValue`:

```csharp
// Wrong - command.Value is CommandKind?, not long
long command = RobotParticipant.CommandMessageReader.command.Value;

// Correct - compare nullable enum directly (null-safe in C#)
types.RobotControl.CommandKind? command =
    RobotParticipant.CommandMessageReader.command.Value;
if (command == types.RobotControl.CommandKind.MOVE) { ... }

// Also correct - explicit null check
if (command.HasValue && command.Value == types.RobotControl.CommandKind.MOVE) { ... }
```

---

## Version Traps

### `Binding` class available from CANoe 15.0
Not available in older CANoe versions. If the project targets CANoe < 15.0 on Framework 4.x, C# binding is not available.

### `BindingErrorsValueEntity` is .NET 8+ only
Framework 4.x has no `Runtime.LastBindingError`. The `Runtime.BindingErrorsOccurred` event may be the Framework 4.x equivalent — search the docs.

### `EthernetPort` and `EthernetNetwork` from CANoe 13.0 SP2
Port-based network access via `EthernetPort` and `EthernetNetwork.HardwarePorts` is not available before CANoe 13.0 SP2.

---

## Common Mistakes

**1. Using `Binding.*` on a DO member not configured for C# binding**
`Binding.ValueReceived` and related methods only work when the DO member has `[Binding="C#"]` in the vCDL. Using them on non-binding members has no effect or throws at runtime.

**2. Disposing a `CallReceived` context before the task completes (.NET 8+)**
On .NET 8+, `Binding.CallReceived` returns a `Task`. If you dispose the context before the task finishes, the call context is released too early. Always `await` or `.Wait()` before the `using` block exits.

**3. Forgetting to dispose `DynamicHandlers`-derived instances**
The handlers remain registered and keep firing. Always dispose when the monitoring period ends.

**4. Calling `Runtime.UnregisterHandlers` from a finalizer**
Explicitly forbidden in the docs. Use `IDisposable.Dispose()` patterns instead.

**5. Using `Runtime.LastBindingError` on Framework 4.x**
Property does not exist. Compile error on Framework 4.x.

**6. Not calling `.Wait()` on `CallReceived` task before `using` block exits (.NET 8+)**
Context is disposed before CANoe finishes processing the call. Results in a runtime error or silent failure.

**7. Treating enum DO members as `long` based on the `Impl` annotation in the type library XML**
The type library XML shows `Impl: Int64` for enum-typed fields, which looks like `.Value` returns a `long`. It does not — `.Value` returns the `Symb` type (the enum, nullable). Assigning to `long` causes `CS0266`. Use the enum type directly. See the Cross-Cutting Rule on `Impl`/`Symb` annotations above.
