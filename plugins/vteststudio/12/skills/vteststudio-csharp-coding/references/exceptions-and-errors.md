# exceptions-and-errors.md

Exception classes live in `Vector.CANoe.Runtime`. All are derived from `System.Exception` unless noted.

```csharp
using Vector.CANoe.Runtime;
```

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Binding error exception | `"CSharpBindingException"` |
| Data type mismatch on value entity | `"DataTypeMismatchException"` |
| Write to read-only value entity | `"ValueEntityReadOnlyException"` |
| Value exceeds maximum size | `"ValueSizeViolationException"` |
| Dynamic runtime variable not found | `"DynamicTypeNotFoundException"` |
| Binding mismatch (SOME/IP) | `"BindingMismatchException"` |
| DO container error | `"DistributedObjectContainerException"` |
| Network stack error | `"NetworkStackException"` |
| Ethernet packet error | `"EthernetPacketException"` |
| Context not simulated | `"ContextNotSimulatedException"` |
| Invalid context selection | `"InvalidContextSelectionException"` |
| Invalid context side | `"InvalidContextSideException"` |
| Invalid call context state | `"InvalidCallContextStateException"` |
| Field feature missing | `"FieldFeatureMissingException"` |

---

## Exception Reference

### `CSharpBindingException`

Thrown when a problem occurs while using C# Binding methods (`Binding.*`).

**When thrown:** Invalid use of `Binding.ValueReceived`, `Binding.CallReceived`, `Binding.ReturnReceived`, or related methods. For example, calling these on a member not configured for C# binding, or providing an incompatible value type.

```csharp
try
{
    Binding.ValueReceived(MyDO.ConsumedField, value);
}
catch (CSharpBindingException ex)
{
    Output.WriteLine("Binding error: " + ex.Message);
}
```

---

### `DataTypeMismatchException`

Thrown when accessing a communication object value entity through a context object whose data type does not match the actual data type of the communication object.

**When thrown:** Accessing a numeric value entity with the wrong type representation via a context object. For example, using a `double` context accessor on an integer-typed CO.

---

### `ValueEntityReadOnlyException`

Thrown when attempting to write to a read-only value entity.

**When thrown:** Writing to a consumer-side field value (consumer side is read-only — only the provider can write). Common in SOME/IP scenarios where the architecture dictates write direction.

```csharp
try
{
    MyDO.ConsumedField.Value = 42; // consumer side is read-only
}
catch (ValueEntityReadOnlyException ex)
{
    Output.WriteLine("Cannot write to consumer-side field: " + ex.Message);
}
```

---

### `ValueSizeViolationException`

Thrown when a value exceeding the maximum data size is set on a value entity.

**When thrown:** Setting a byte array, string, or variable-length value that exceeds the maximum allowed size for the field.

---

### `DynamicTypeNotFoundException`

Thrown when a dynamic runtime variable is not found — i.e. the name/namespace passed to `DynamicSystemVariable`, `DynamicSignal`, or `DynamicEnvironmentVariable` does not match any configured variable.

**When thrown:**

```csharp
try
{
    var sv = new DynamicSystemVariable("WrongNamespace", "NonExistentVar");
}
catch (DynamicTypeNotFoundException ex)
{
    Output.WriteLine("Variable not found: " + ex.Message);
}
```

**Common cause:** Typo in namespace or variable name, variable not defined in any loaded `.vsysvar` file, or the namespace separator is wrong.

---

### `BindingMismatchException`

Thrown when a CO is passed into the `ServiceDiscovery` API with a binding different from SOME/IP binding.

**When thrown:** Calling `ServiceDiscovery.AddConsumer`, `ServiceDiscovery.AddProvider`, or related methods with a CO that uses a different binding (e.g. DDS, gRPC) instead of SOME/IP.

---

### `DistributedObjectContainerException`

Thrown when a problem occurs while using C# container methods for distributed object list/array types.

**When thrown:** Invalid operations on DO container types (`IDistributedObjectList<T>`, `IDistributedObjectArray<T>`). Search the docs for specific causes: `"DistributedObjectContainerException"`.

---

### `NetworkStackException`

Thrown when accessing the network stack configuration fails.

**When thrown:** Invalid access to `EthernetAdapter.StackParameters`, `NetworkStack`, or TCP/IP stack parameter accessors.

---

### `EthernetPacketException`

Thrown when accessing the contents of an `EthernetPacket` fails.

**When thrown:** Accessing protocol fields that are not present, malformed packet data, or attempting to access a protocol on a packet type that does not contain it without checking `IsAvailable()` first.

```csharp
try
{
    // Always check IsAvailable() first to avoid this exception
    if (packet.IPv6.IsAvailable())
    {
        var src = packet.IPv6.SourceAddress;
    }
}
catch (EthernetPacketException ex)
{
    Output.WriteLine("Packet error: " + ex.Message);
}
```

---

### `ContextNotSimulatedException`

Thrown when an API call does not match the currently selected simulation side.

**When thrown:** Calling a provider-side API when the context is set to consumer side, or vice versa. Occurs in service-oriented communication when the context side is wrong.

---

### `InvalidContextSelectionException`

Thrown when the called CO currently has no valid participant or end-point selection.

**When thrown:** Calling methods on a port reference (`IConsumedFieldRef`, `IProvidedFieldRef`, etc.) when `IsValid` is `false` — i.e. the selection does not refer to a simulated end-point.

```csharp
if (!myFieldRef.IsValid)
{
    // do not call methods — would throw InvalidContextSelectionException
    return;
}
```

---

### `InvalidContextSideException`

Thrown when the called API does not match the currently selected side (consumer vs provider).

**When thrown:** Similar to `ContextNotSimulatedException` but specifically for side mismatch in context selection.

---

### `InvalidCallContextStateException`

Thrown when a call context property is accessed with the wrong call state.

**When thrown:** Accessing properties of a `TransientCallContext` or `BindingCallContext` at an inappropriate point in the call lifecycle — e.g. reading output parameters before the call has returned.

---

### `ContextSelectionFailedException`

Thrown when end-point selection fails.

**When thrown:** Attempting to select a consumer or provider end-point that does not exist or cannot be uniquely identified. Check `IsConsistent` and `IsValid` on port references before accessing them.

---

### `FieldFeatureMissingException`

Thrown when a selected field is missing a setter, getter, or notification required for the accessed functionality.

**When thrown:** Accessing a field operation (read, write, or subscribe) that is not supported by the field's definition in the vCDL. For example, trying to subscribe to a field that does not have a notification defined.

---

## Cross-Cutting Rules

### Always check `IsValid` before accessing port references
`InvalidContextSelectionException` is thrown when `IsValid` is `false`. Check `myRef.IsValid` before any operation on a port reference. See `references/service-oriented-comms.md`.

### Always check `IsAvailable()` before accessing Ethernet protocol fields
`EthernetPacketException` is thrown when accessing a protocol not present in the packet. Always call `packet.IPv6.IsAvailable()` before accessing IPv6 fields, etc. See `references/ethernet.md`.

### `DynamicTypeNotFoundException` always means a name/namespace error
If this is thrown at runtime, verify the exact spelling of the namespace and variable name. The most common cause is a typo, a missing namespace, or a variable that is not loaded in the current configuration.

### `ValueEntityReadOnlyException` indicates wrong direction
On consumer-side fields in SOME/IP, the consumer cannot write — only read and subscribe. The provider writes. If this exception occurs, check whether you are writing to a consumer-side or provider-side field.

---

## Common Mistakes

**1. Not checking `IsValid` before using a port reference**
Throws `InvalidContextSelectionException`. Always check before calling methods on port references.

**2. Not checking `IsAvailable()` before accessing Ethernet protocol fields**
Throws `EthernetPacketException`. Always check before accessing protocol-specific fields.

**3. Writing to a consumer-side field value**
Throws `ValueEntityReadOnlyException`. Consumer-side fields are read-only. Write via the provider-side reference.

**4. Passing a wrong namespace to `DynamicSystemVariable`**
Throws `DynamicTypeNotFoundException` at runtime. No compile error. Verify namespace and variable name spelling exactly.

**5. Accessing `TransientCallContext` properties at the wrong lifecycle point**
Throws `InvalidCallContextStateException`. Access output parameters only after the call has returned.

**6. Using `ServiceDiscovery` with a non-SOME/IP binding**
Throws `BindingMismatchException`. `ServiceDiscovery` is SOME/IP specific.
