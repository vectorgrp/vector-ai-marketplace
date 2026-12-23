# Simulation Values: System Variables, Signals, Distributed Objects, CAN Frames

A CAPL 2 program interacts with the simulated system through **simulation values**: system variables, signals from a database, and members of distributed objects (DOs) — plus raw bus frames. This file OWNS how to read, write and observe them.

> **Resolve symbols before you write code.** Namespace and member paths come from the data model, not from guesswork. Get the canonical fully qualified path and the metadata (direction, encoding, data type) of every DO member and system variable you reference. If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it. Otherwise read the project's own vCDL, DBC and ARXML files. If you cannot find a symbol, ask the user.

## The value model: `Value`, `Phys`, `Raw`

Every simulation object exposes a `Value` property; what hangs off it depends on whether the object has a unit or a linear encoding.

| Access | Meaning | Available on |
|---|---|---|
| `Value.Raw` | raw / implementation value, unit-free | objects with and without encoding |
| `Value.Phys` | physical value **with unit type** (`DegreeCelsius`, `RevolutionsPerMinute`, …) | objects with a unit or an encoding |
| `Value.PhysAsDouble` | physical value **without** unit information | objects with a unit or an encoding |

Simulation values also convert implicitly in many expressions, but the selected value depends on the node type: tests use the physical value, while simulation uses the raw / implementation value. Thus `if (EngineSpeed != 0rpm)` works without spelling out `.Value.Phys` in a test. Be explicit whenever the intended value or portability across contexts matters.

```capl2
on sysvar_update Environment::RoomTemperature {
    var limitToStartFan = 23.0°C;
    if (this.Value.Phys > limitToStartFan) {
        FanControl::PrimaryFan.State = 1;      // write a DO member
    }
}
```

## System variables

The `sysvar` module is auto-imported. A system variable is referenced by its **namespace-qualified path**: `Environment::RoomTemperature`. With `using namespace Environment;` the short name suffices.

### Events

```capl2
on sysvar_update MyNamespace::MySysvar {           // every write, even the same value
  Write("updated: {this.Value}");
}
on sysvar_change MyNamespace::MySysvar {           // only on an actual change
  Write("changed: {this.Value}");
}
on sysvar MyNamespace::MySysvar { }                // synonym for sysvar_change
```

`this` is the `sysvar::Sysvar` object.

### Types

`Sysvar` is the base value class. The concrete types differ by value kind and by whether the variable is writable and encoded: `SysvarWithoutEncoding` / `SysvarWithEncoding`, `SysvarString`, `SysvarLegacyArray*`, plus a `Readonly...` variant of each and aliases `SysvarInt32`, `SysvarUint32`, `SysvarInt64`, `SysvarUint64`, `SysvarDouble`. Numeric system variables also offer `Min()` and `Max()`.

`Sysvar` values can be compared for identity with `Matches(Sysvar other)`. `OriginalTimestamp` (from `application_layer`) returns the timestamp of the last update before time synchronization.

### Lookup and reset

From the `application_layer` module:

| Function | Purpose |
|---|---|
| `LookupSysvar(String path)` / `LookupSysvar(String namespace, String name)` | find a system variable by name → `Sysvar?` |
| `ResetSysvarValue(Sysvar)` | reset one variable to its initial value |
| `ResetSysvarValues(String namespace)` | reset all variables in a namespace |
| `ResetDistObjValues(String target)` | reset DO values |
| `LookupSignal(String signalName)` | find a signal → `Signal?` |
| `GetSignalDescriptionForValue(Signal, rawValue)` | value description from the database |
| `GetSignalValueForDescription(signal, description)` | raw value for a value description |

The `testing::sequential` module adds `ResetSysVarValue`, `ResetSignalValue`, `ResetNamespaceSysvarValues` and `ResetNamespaceDistObjValues` for test setup.

## Signals

The `signal` module must be imported (`import signal;`). A signal is a value from a bus database.

```capl2
on signal_change LightState { /* value changed */ }
on signal_update LightState { /* value written, even if unchanged */ }
on signal LightState { }                    // alias for signal_change
```

`Signal` exposes `Value` (physical value without unit), `Name` and `Definition` (the `SignalDefinition` from the database). `SignalWithRawAndPhys<RawTy, PhysTy>` adds `Value.Raw` and `Value.Phys`, where `PhysTy` is the unit type (or `double` if the signal has no unit).

Related types: `SignalDefinition`, `MessageSlice` / `MessageSignal` / `ReadonlyMessageSignal` (signals inside a frame), `BusType`, `ByteOrder`, `SignalCastError`.

## Distributed objects

The `distobj` module is auto-imported. DOs are declared in vCDL (see the `vteststudio-vcdl-coding` skill) and consumed here.

### Member values

Member access is `Namespace::Object.Member`, then the value model above.

```capl2
on value_change MyNamespace::MyObject.MyMember {
  Write("new value {this.Value}");
}
on value_update MyNamespace::MyObject.MyMember { }
```

Member handle types encode the direction and mutability, which is why writing to a consumed member is a compile error:

| Type | Direction | Value |
|---|---|---|
| `ProvidedValueMember<T, Kind>` | provided | mutable |
| `ConsumedValueMember<T, Kind>` | consumed | read-only |
| `InternalValueMember<T, Kind>` | internal | mutable |

`Kind` distinguishes data / event / field members. A provided or internal **event** member of type `void` additionally has `Trigger()`.

> A value of struct or array type is always updated as a whole: the handlers of *all* its members fire even if only one member changed. Prefer one handler on the complex value over many handlers on its members.

`value_change` / `value_update` also work on built-in members such as `ISubscribableMember.SubscriptionState`, `MethodMember.LatestCall` and `ProvidedMethodMember.AutoAnswerMode`.

```capl2
on value_update MyNamespace::MyObject.MyMethod.LatestCall {
  Write("MyMethod was called with parameter {this.MyParam}");
}
```

### Object-level operations

`IObject` gives `IsValid`, `Name`, `Path`. `ITransmittedObject` adds `Connect()`, `ConnectTo(VirtualNetwork)`, `Disconnect()`, `DisconnectFrom(...)`, `IsConnected()`, `IsConnectedTo(...)` and `AllMembersHaveValidBinding`. `ValueHandle` offers `ResetValueState()` and `BeginValueBulkUpdate()`.

### Calling DO methods

| Member kind | How to call |
|---|---|
| **consumed** | `CallAsync(...)` — asynchronous only (the call crosses a network) |
| **internal** | `Call(...)` — synchronous; `CallAsync(...)` also available |
| **provided** | you *implement* it, with `on fct_called` etc. |

Asynchronous call with a callback (works in any handler):

```capl2
on key 'm' {
  Methods::Client.Method1.CallAsync("Test", (Methods::IMethods::Types::Method1::CallContext cco) => {
    Write("Method1 returned with result {cco.Result}.");
  });
  Methods::Client.Method2.CallAsync("Hello", (Methods::IMethods::Types::Method2::CallContext cco) => {
    Write("Method2 returned with {cco.Result} and out parameter {cco.arg2}.");
  });
}
```

Asynchronous call with `await` (only in an `async` handler or a test case — usually the clearer form):

```capl2
async on key 'n' {
  var ret = await Methods::Client.Method1.CallAsync("Test");
  Write("Method1 returned with result {ret.Result}.");

  var future = Methods::Client.Method2.CallAsync("Hello");
  var ret2 = await future for 500ms;
  if (ret2 is null) Write("Method2 call timed out.");
  else Write("result {ret2!.Result}, out parameter {ret2!.arg2}");
}
```

Synchronous call of an **internal** method:

```capl2
on key 'i' {
  var ret = Methods::Internals.Method1.Call("Test");
  Write("Return value is {ret}.");
}

on start {
  int64 inOut = 123;
  var result = MyObject.MyMethod.Call(456, inout inOut, out var outVal);
}
```

If a parameter or the return type has an `Impl2Phys` encoding, the `Call_ImplValues` / `CallAsync_ImplValues` variants take implementation-encoded rather than physical values.

### Implementing a method call

| Event | Side | State of the call context |
|---|---|---|
| `on fct_calling` | provider, before server processing | `in` parameters **mutable**; `out` and result inaccessible |
| `on fct_called` | provider, after input processing | `in` read-only; `out` and result **mutable** |
| `on fct_returning` | provider, while returning | `in` read-only; `out` and result still **mutable** |
| `on fct_returned` | consumer, after return | everything read-only |

`this` is the call context; parameters and the result are its members.

```capl2
on fct_called Methods::Server.Method2 {
  String arg1 = this.arg1;
  this.arg2 = arg1.CharCount();
  this.Result = arg1 + ", CAPL 2!";
}
```

To delay the answer, call `DeferAnswer()` and later `Return()` — most naturally from an `async` handler:

```capl2
async on fct_called Methods::Server.Method1 {
  this.DeferAnswer();
  await Timeout() for 100ms;
  this.Result = 1;
  this.Return();
}
```

Provided and internal method members also carry `AutoAnswerMode`, `AutoAnswerTime`, `ParamDefaults`, `DefaultResult` and `CurrentCCO`.

## CAN frames

`import can;` provides the CAN layer.

```capl2
import can;

on can::frame MyNamespace::MyMessage {
  Write("Received {this.Name} with ID {this.ID} at {this.Time.As<Milliseconds>()}");
}

on can::every_frame {
  Write("any CAN frame, ID {this.ID}");
}
```

`can::Frame` properties: `Channel`, `Name`, `FullyQualifiedName`, `ID`, `IsExtendedFormat`, `Dir`, `RTR`, `DataLength`, `DLC`, `Time`, `SOF`, `BitCount`, `R0`, `R1`, `FDF`, `BRS`, `TxFailed`, `MaxTransmissonAttempts`, `TransmissonAttempts`, `Data`.

Methods: `LookupDefinition()` (→ `FrameDefinition?`, optionally in a given `DatabaseDefinition`), `GetMessageSlice()` and `MutGetMessageSlice()` for a (mutable) view into the frame data.

Sending:

```capl2
on key 's' {
  var f = Frame(0x100);      // Frame(Identifier id, uint16 channel = 65535, uint16 dlc = 15)
  Output(f);
}
```

`Identifier` wraps the CAN identifier (`Value`, `IsExtended`, `IdentifierExtension`, `BaseIdentifier`); the suffix `x` builds an extended identifier (`0x18DAF110x`). The parameterless `Frame()` constructor exists for **global** frame variables and cannot be passed to `Output()` directly.

## Common Mistakes

### Inventing a symbol path

```capl2
// WRONG — guessed namespace and member name
on value_change Vehicle::Engine.Speed { }
```

```capl2
// RIGHT: resolve the path first (symbol search or the project's vCDL files),
// then use the canonical fully qualified name
on value_change Powertrain::EngineStatus.EngineSpeed { }
```

Symbol paths come from the loaded data model; a plausible-looking guess produces a compile error at best and the wrong member at worst.

### Writing to a consumed DO member

```capl2
// WRONG — consumed members are read-only in this node
Methods::Client.SomeData = 42;
```

```capl2
// RIGHT — write on the providing side, or use the provided/internal member
Methods::Server.SomeData = 42;
```

Direction is part of the member's type: `ConsumedValueMember` derives from `ReadonlyValueHandle`, so the compiler rejects the assignment.

### Calling a consumed method synchronously

```capl2
// WRONG — a consumed method call crosses a network
var r = Methods::Client.Method1.Call("Test");
```

```capl2
// RIGHT — asynchronous, with a callback or await
async on key 'n' {
  var r = await Methods::Client.Method1.CallAsync("Test");
}
```

Only **internal** methods (no network transmission) offer a synchronous `Call`.

### Mixing up `update` and `change`

```capl2
// WRONG — misses cyclic re-transmissions of the same value
on value_change Sensor::Status.Heartbeat { RestartWatchdog(); }
```

```capl2
// RIGHT — a heartbeat must react to every reception
on value_update Sensor::Status.Heartbeat { RestartWatchdog(); }
```

`change` fires only on a differing value; use `update` when the fact that a value arrived is what matters.

### One handler per member of a struct value

```capl2
// WRONG — every handler fires whenever any member changes
on value_change Obj.Data.MemberA { HandleA(); }
on value_change Obj.Data.MemberB { HandleB(); }
```

```capl2
// RIGHT — one handler on the complex value
on value_change Obj.Data { HandleAll(); }
```

Struct and array values are always updated as a whole, so per-member handlers all fire together and cannot tell you which member actually changed.

### Sending a globally declared frame directly

```capl2
// WRONG — the parameterless constructor is not usable for Output()
Frame globalFrame = Frame();
on key 's' { Output(globalFrame); }
```

```capl2
// RIGHT — build a frame with an identifier, then send it
Frame globalFrame = Frame();
on key 's' {
  var f = Frame(0x100);
  globalFrame = f;
  Output(f);
}
```

`Frame()` exists so a frame can be held in a global variable; a sendable frame needs an identifier (and channel/DLC as required).
