# event-attributes.md

Before writing any event handler, call the Vector AI Knowledge Server to verify the exact method signature for the attribute you are using. This file tells you what to search for, what version traps exist, and what the docs will not tell you.

---

## How to Search for Event Attributes

Use the Vector AI Knowledge Server with these patterns:

| Task | Suggested search terms |
|---|---|
| Signal / sysvar / env var change handler | `"OnChange attribute"` |
| Signal / sysvar update handler | `"OnUpdate attribute"` |
| Any DO interface value change | `"OnAnyChange attribute distributed object"` |
| Any DO interface value update | `"OnAnyUpdate attribute distributed object"` |
| CAN frame handler (specific frame) | `"OnCANFrame attribute"` |
| CAN frame handler (any frame) | `"OnAnyCANFrame attribute"` |
| Ethernet packet handler | `"OnEthernetPacket attribute"` |
| Ethernet packet error handler | `"OnEthernetPacketError attribute"` |
| Ethernet status handler | `"OnEthernetStatus attribute"` |
| J1939 frame handler | `"OnJ1939Frame attribute"` |
| ARINC 429 message handler | `"OnA429Message attribute"` |
| Cyclic timer | `"OnTimer attribute"` |
| Key press handler | `"OnKey attribute"` |
| DO method simulation (provider) | `"OnCall attribute distributed object"` |
| DO method called (observer) | `"OnCalled OnCalling attribute"` |
| DO method returned (observer) | `"OnReturned OnReturning attribute"` |
| Any DO method simulation | `"OnAnyCall attribute"` |
| Any DO method observer | `"OnAnyCalled OnAnyCalling attribute"` |
| C# binding transmit (single member) | `"OnTransmitValue OnTransmitCall OnTransmitReturn attribute binding"` |
| C# binding transmit (any member) | `"OnTransmitAnyValue OnTransmitAnyCall attribute binding"` |
| Service discovery | `"OnProviderDiscovered OnConsumerDiscovered OnServiceDiscovery attribute"` |
| IP address change | `"OnIpAddressAdded OnIpAddressRemoved attribute"` |
| Enable wait API in handler | `"WaitingHandler attribute"` |

---

## Universal Rules

Every event handler method must be:
- `public` instance method — never `static`
- `void` return type — exceptions are noted in version traps below
- In the main class for static activation, or registered via `DynamicHandlers` for dynamic activation

A method may be decorated with **multiple instances** of the same attribute.

Two constructor families exist for most attributes — **they are mutually exclusive:**
- `(Type)` — Communication Object usage: `typeof(SignalOrVariableType)`
- `(String)` — Distributed Object usage: pass a `MemberIDs` constant from below the DO namespace

**This is the most common mistake with DO event attributes.** Using `typeof(MyDO.SomeMember)` when the target is a DO compiles but the handler **never fires**. Always use the `MemberIDs` string constant for DO members:

```csharp
// ✗ WRONG for a DO member — compiles silently, handler never fires
[OnUpdate(typeof(RobotControlParticipantLib.RobotParticipant.CommandMessageReader))]

// ✓ CORRECT for a DO member — use the MemberIDs string constant
[OnUpdate(RobotControlParticipantLib.RobotParticipant.MemberIDs.CommandMessageReader)]
public void OnCommandReceived() { }
```

The `MemberIDs` nested class is generated alongside every DO instance and contains a string constant for every member. It lives at `<Namespace>.<Instance>.MemberIDs.<MemberName>`.

Passing a DO member ID string to a CO attribute or vice versa will not compile correctly.

---

### `[OnKey]` is unsupported in Server Edition

SE is headless — there is no keyboard to generate the event. `[OnKey]` compiles but the handler never fires. Use `[OnChange]`/`[OnUpdate]` on a system variable or distributed object member as the trigger instead.

---

## Version Traps

These are not obvious from the docs and cause silent misbehavior or compile errors.

### `[OnUpdate]` on signals
- **Framework 4.x:** works only for distributed objects and system variables. Does **not** work for bus signals — no error, just never fires.
- **.NET 8+:** works for signals as well.
- Search: `"OnUpdate attribute signal version"`

### `[OnTimer]` return type
- **Framework 4.x:** method must return `void`. A `bool` return type is a compile error.
- **.NET 8+:** method may return `bool`. Return `false` to stop the cyclic timer. Return `true` or use `void` to keep it running.

### `[WaitingHandler]` in application models
- Any event procedure in an **application model or simulation node** that calls `Execution.Wait*` must be marked `[WaitingHandler]`. Without it, the call will fail at runtime with no compile error.
- On **.NET 8+:** mark the method `async` instead. Both work on .NET 8+ but `async` is preferred.
- Search: `"WaitingHandler attribute application model"`

### `[OnAnyCANFrame]` parameter type
- Parameter must be `CANFrame` — not a generated subclass. Using a generated subclass compiles but the handler will never fire.

### `[OnCANFrame]` frame type identification
- Two ways to specify the target frame — they are not equivalent:
  - Parameter is a generated subclass → CANoe infers the filter from the type.
  - Parameter is `CANFrame` → you must supply channel and ID in the constructor.
  Mixing these up (generated subclass + constructor args, or `CANFrame` + no constructor args) compiles but filters incorrectly.

### DO vs CO constructor family
- `OnCallAttribute(String)` — DO usage only
- `OnCallAttribute(Type)` — CO usage only
- Same pattern applies to `OnCalled`, `OnCalling`, `OnReturned`, `OnReturning`, `OnChange`, `OnUpdate`
- Passing the wrong type compiles but the handler never fires

---

## Cross-Cutting Rules

These apply across all event attributes and are not stated on any single attribute doc page.

### Activation scope
- Handlers in the **main class** (derived from `MeasurementScript`) or in a `[TestClass]`: activated automatically at measurement start / test unit activation.
- Handlers in **other classes**: require explicit `DynamicHandlers` registration. Without registration, the handler silently never fires.
- Search: `"DynamicHandlers activate deactivate"`

### Multiple attribute instances
The following attributes support multiple instances on a single method (the method fires for any matching event):
`[OnChange]`, `[OnUpdate]`, `[OnCANFrame]`, `[OnCalled]`, `[OnCalling]`, `[OnReturned]`, `[OnReturning]`, `[OnCall]`, `[OnTransmitValue]`, `[OnTransmitSubscribe]`, `[OnTransmitUnsubscribe]`, `[OnTransmitAnnounce]`, `[OnTransmitUnannounce]`, `[OnTransmitCall]`, `[OnTransmitReturn]`, `[OnConsumerDiscovered]`, `[OnConnectionRequested]`, `[OnProviderDiscovered]`, `[OnServiceDiscovery]`, `[OnKey]`

### `[OnChange]` vs `[OnUpdate]`
- `[OnChange]` — fires only when the value is **different** from the previous value.
- `[OnUpdate]` — fires on **every reception**, regardless of whether the value changed.
- Choosing the wrong one is a logic bug, not a compile error.

### C# binding transmit attributes: single vs any
- `[OnTransmitValue]`, `[OnTransmitCall]`, etc. — target a **specific member** of a specific DO object. Method takes no parameters (or `TransientCallContext` for call/return variants).
- `[OnTransmitAnyValue]`, `[OnTransmitAnyCall]`, etc. — target **any matching member** of a DO interface. Method takes one interface type parameter (plus `TransientCallContext` for call/return variants).
- Mixing these up compiles but the wrong handler fires.

### `OnTransmitCall` / `OnTransmitReturn` method signature
- These are **not** no-parameter methods like `OnTransmitValue`.
- They require a `TransientCallContext` parameter of the matching method type.
- Search: `"OnTransmitCall TransientCallContext"` to get the exact context type for your method.

---

## Common Mistakes

**1. Using `[OnUpdate]` on a signal with Framework 4.x**
Compiles and runs. Handler never fires. Use `[OnChange]` instead on Framework 4.x.

**2. Forgetting `[WaitingHandler]` in an application model**
Calling `Execution.Wait` inside an event handler without `[WaitingHandler]` fails at runtime. The compile step passes.

**3. Using a generated subclass as parameter with `[OnAnyCANFrame]`**
Use `CANFrame` as the parameter. Check `frame.ID` inside the handler to identify the frame type.

**4. Wrong constructor family for DO vs CO — the most common DO mistake**
Using `typeof(MyDO.Member)` for a DO member attribute. This compiles silently and the handler **never fires**. Use `MyDO.MemberIDs.Member` (the string constant) for all DO attributes. Example:
```csharp
// Wrong — typeof on a DO member:
[OnUpdate(typeof(RobotControlParticipantLib.RobotParticipant.CommandMessageReader))]
// Correct — MemberIDs string for a DO member:
[OnUpdate(RobotControlParticipantLib.RobotParticipant.MemberIDs.CommandMessageReader)]
```

**5. Static method**
All event handler methods must be instance methods. On .NET 10 (CANoe 20), marking a handler as `static` compiles without error but the handler silently never fires at runtime. On older .NET versions this may be a compile error. Always use instance methods for event handlers.

**6. `[OnTimer]` returning `bool` on Framework 4.x**
`bool` return is `.NET 8+` only. On Framework 4.x this is a compile error.
