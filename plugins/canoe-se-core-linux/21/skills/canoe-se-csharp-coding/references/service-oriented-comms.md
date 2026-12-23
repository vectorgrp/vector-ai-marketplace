# service-oriented-comms.md

Service-oriented communication (SOME/IP and similar) lives in `Vector.CANoe.Runtime`:

```csharp
using Vector.CANoe.Runtime;   // ServiceDiscovery, IConsumedFieldRef, IProvidedFieldRef, etc.
```

Generated service port classes (from vCDL or ARXML service definitions) are available under the user-chosen namespace.

**Version:** Most service-oriented APIs available from CANoe 11.0 on .NET 4.x. .NET 8+ from CANoe 19.0. `ServiceDiscovery` is .NET 4.x only — no .NET 8+ entry.

> **Scope of this file:** Core port model, service discovery, field/event/method port references, and service-oriented event attributes. For C# binding of DO members, see `references/distributed-objects.md`. For Ethernet packet-level access, see `references/ethernet.md`.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Service discovery (low level) | `"ServiceDiscovery class"` |
| Announce a provider | `"ServiceDiscovery AnnounceProvider"` |
| Connect consumer to provider | `"ServiceDiscovery ConnectAsync"` |
| Discover providers for a consumer | `"ServiceDiscovery DiscoverProviders"` |
| Add/remove consumer or provider dynamically | `"ServiceDiscovery AddConsumer AddProvider"` |
| Set address for consumer or provider | `"ServiceDiscovery SetAddress"` |
| Get address of consumer or provider | `"ServiceDiscovery GetAddress"` |
| Field port reference (consumer side) | `"IConsumedFieldRef"` |
| Field port reference (provider side) | `"IProvidedFieldRef"` |
| Event port reference | `"IConsumedEventRef IProvidedEventRef"` |
| Method port reference | `"IConsumedMethodRef IProvidedMethodRef"` |
| Service port reference | `"IConsumedServiceRef IProvidedServiceRef"` |
| Subscription state | `"DOSubscriptionState SubscriptionState"` |
| React to provider discovered | `"OnProviderDiscovered attribute"` |
| React to consumer discovered | `"OnConsumerDiscovered attribute"` |
| React to connection request | `"OnConnectionRequested attribute"` |
| React to service discovery started | `"OnServiceDiscovery attribute"` |
| Subscription state manipulation | `"ServiceDiscovery SetSubscriptionStateIsolated"` |
| SOME/IP protocol fields in packets | `"EthernetPacket SOMEIP"` |

---

## The Port Model

Service-oriented communication in CANoe uses a consumer/provider port model. The key concepts:

| Concept | Description |
|---|---|
| **Service** | A logical grouping of fields, events, and methods |
| **Provider** | The side that offers a service (publishes fields/events, implements methods) |
| **Consumer** | The side that uses a service (subscribes to fields/events, calls methods) |
| **Field** | A value with subscribe/notify semantics — both sides have read access, provider writes |
| **Event** | A one-way notification from provider to subscribed consumers |
| **Method** | A request/response interaction — consumer calls, provider implements |
| **Port** | A connection point for a service, field, event, or method |
| **End point** | A specific participant's port instance |
| **Reference** (`IConsumedFieldRef`, `IProvidedFieldRef`, etc.) | A handle that selects a specific consumer/provider pairing for a port |

### Port Reference Interfaces

Port references allow selecting and switching consumer/provider context for a given port:

| Interface | Description |
|---|---|
| `IConsumedFieldRef` | Consumer side field port reference |
| `IProvidedFieldRef` | Provider side field port reference |
| `IConsumedEventRef` | Consumer side event port reference |
| `IProvidedEventRef` | Provider side event port reference |
| `IConsumedMethodRef` | Consumer side method port reference |
| `IProvidedMethodRef` | Provider side method port reference |
| `IConsumedServiceRef` | Consumer side service port reference |
| `IProvidedServiceRef` | Provider side service port reference |

All reference interfaces implement `IDisposable` — dispose them when done.

### Key Properties on Port References

| Property | Description |
|---|---|
| `IsValid` | The selection is consistent and the end-point is simulated |
| `IsConsistent` | The selection uniquely identifies an end-point or port |
| `Name` | Name of the port |
| `Path` | Full path of the port |
| `Consumer` | Provides access to the consumer of the port |
| `Provider` | Provides access to the provider of the port |
| `SubscriptionState` | Current subscription state (fields and events) |

### Navigating Between Reference Types

```csharp
// From a field reference, get the service reference
IConsumedServiceRef serviceRef = consumedFieldRef.GetConsumedServiceRef();

// From a field reference, get the consumer end-point reference
IFieldConsumerRef consumerRef = consumedFieldRef.GetFieldConsumer();

// From a field reference, get the provider end-point reference
IFieldProviderRef providerRef = consumedFieldRef.GetFieldProvider();
```

### Selecting Consumer/Provider

```csharp
// Select by participant
ref.SetConsumer(myParticipant);
ref.SetProvider(myParticipant);

// Select by name
ref.SetConsumer("MyConsumerName");
ref.SetProvider("MyProviderName");

// Select by index
ref.SetConsumer(0u);
ref.SetProvider(0u);
```

---

## Service Discovery Attributes

These attributes react to service discovery lifecycle events. All require a public instance method with the specified parameter. Multiple attribute instances are allowed on a single method.

### `[OnProviderDiscovered]`

Fires when a new provider has first announced itself globally or to a specific consumer.

```csharp
[OnProviderDiscovered]
public void OnNewProvider(IAddressHandle address)
{
    Output.WriteLine("New provider at: " + address);
    // associate provider with a consumer or configure routing
}
```

**Version:** .NET 4.x from CANoe 11.0

### `[OnConsumerDiscovered]`

Fires when a new consumer has first contacted the tool or a specific provider.

```csharp
[OnConsumerDiscovered]
public void OnNewConsumer(IAddressHandle address)
{
    Output.WriteLine("New consumer at: " + address);
}
```

**Version:** .NET 4.x from CANoe 11.0

### `[OnConnectionRequested]`

Fires when a provider receives a connection request from a consumer.

```csharp
[OnConnectionRequested]
public void OnConnectionRequest(IServiceConsumer consumer)
{
    // decide whether to accept the connection
    ServiceDiscovery.AnnounceProvider(myProvider);
}
```

**Version:** .NET 4.x from CANoe 11.0

### `[OnServiceDiscovery]`

Fires when a consumer has started service discovery.

```csharp
[OnServiceDiscovery]
public void OnServiceDiscoveryStarted(IServiceConsumer consumer)
{
    // respond to service discovery request
    ServiceDiscovery.AnnounceProvider(myProvider);
}
```

**Version:** .NET 4.x from CANoe 11.0

---

## ServiceDiscovery Class (Low Level API)

`ServiceDiscovery` is a static class providing low-level control over the service discovery process. The first parameter of every method identifies the object to operate on.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 11.0 — **no .NET 8+ entry**

> For .NET 8+ service discovery, search the docs: `"service discovery .NET 8"`.

### Provider Announcement

```csharp
// Unspecific announcement - provider announces itself to all consumers
ServiceDiscovery.AnnounceProvider(myProvider);

// Targeted announcement - respond to a specific consumer's discovery request
// (called inside [OnServiceDiscovery] handler)
ServiceDiscovery.AnnounceProvider(myConsumedServiceShortcut);

// Stop announcement - provider switches to Unavailable state
ServiceDiscovery.UnannounceProvider(myProvider);
```

### Consumer Discovery

```csharp
// Trigger logical service discovery for a consumer end point
ServiceDiscovery.DiscoverProviders(myConsumerEndPoint);
```

### Connection Management

```csharp
// Establish connection (async - callbacks invoked on result)
ServiceDiscovery.ConnectAsync(
    myConsumedServiceShortcut,
    onConnected,    // ServiceDiscovery.ConnectionEstablishedCallback
    onFailed        // ServiceDiscovery.ConnectionFailedCallback
);

ServiceDiscovery.ConnectAsync(
    myProvidedServiceShortcut,
    onConnected,
    onFailed
);

// Tear down connection
ServiceDiscovery.Disconnect(myConsumedServiceShortcut);
ServiceDiscovery.Disconnect(myProvidedServiceShortcut);
```

### Dynamic Consumer/Provider Management

```csharp
// Add consumer with known address
ServiceDiscovery.AddConsumer(myServiceCO, addressHandle, myConsumer);

// Add consumer without known address (address assigned later)
ServiceDiscovery.AddConsumer(myServiceCO, participantName, isSimulated, myConsumer);

// Add provider with known address
ServiceDiscovery.AddProvider(myServiceCO, addressHandle, myProvider);

// Add provider without known address
ServiceDiscovery.AddProvider(myServiceCO, participantName, isSimulated, myProvider);

// Remove dynamically added consumer/provider
ServiceDiscovery.RemoveConsumer(myConsumer);
ServiceDiscovery.RemoveProvider(myProvider);

// Retrieve dynamically added consumer/provider
var consumer = ServiceDiscovery.GetConsumer(myServiceCO, participantName);
var provider = ServiceDiscovery.GetProvider(myServiceCO, participantName);

// Get all consumers/providers of a service
foreach (var c in ServiceDiscovery.GetConsumers(myServiceCO)) { }
foreach (var p in ServiceDiscovery.GetProviders(myServiceCO)) { }
```

### Address Management

```csharp
// Get current address of a consumer or provider
IAddressHandle addr = ServiceDiscovery.GetAddress(myConsumer);
IAddressHandle addr = ServiceDiscovery.GetAddress(myProvider);

// Associate address with consumer or provider
ServiceDiscovery.SetAddress(myConsumer, addressHandle);
ServiceDiscovery.SetAddress(myProvider, addressHandle);

// Associate at specific simulated end point
ServiceDiscovery.SetAddress(myConsumer, addressHandle, myProvider);
ServiceDiscovery.SetAddress(myProvider, addressHandle, myConsumer);
```

### Subscription State Manipulation

Manipulates subscription state without invoking the actual subscription mechanism (useful for testing):

```csharp
// Set field subscription state without triggering subscription callbacks
ServiceDiscovery.SetSubscriptionStateIsolated(myEventPort, true);   // subscribed
ServiceDiscovery.SetSubscriptionStateIsolated(myFieldPort, false);  // unsubscribed
ServiceDiscovery.SetSubscriptionStateIsolated(myPduPort, true);
```

---

## Subscription State

The subscription state of fields and events is exposed via the `SubscriptionState` property on port references and DO member access classes:

```csharp
// Check subscription state on a consumed field
DOSubscriptionState state = MyDO.ConsumedField.SubscriptionState.Value;
if (state == DOSubscriptionState.Subscribed)
{
    // field is subscribed
}

// Wait for subscription using Execution.WaitForUpdateCountGreater
int result = Execution.WaitForUpdateCountGreater(
    MyDO.ConsumedField.SubscriptionState, 1, 5000);
```

Search the docs for the full `DOSubscriptionState` and `DOAnnouncementState` enum values: `"DOSubscriptionState enumeration"`.

---

## Cross-Cutting Rules

### `ServiceDiscovery` is .NET 4.x only
`ServiceDiscovery` has no .NET 8+ version entry. On .NET 8+ projects, search the docs for the current service discovery API: `"service discovery .NET 8"`.

### Port references implement `IDisposable`
All `IConsumedFieldRef`, `IProvidedFieldRef`, `IConsumedEventRef`, etc. implement `IDisposable`. Always dispose port reference objects when done.

### `IsValid` vs `IsConsistent`
- `IsConsistent` — the selection uniquely identifies an end-point or port (structural check).
- `IsValid` — the selection is consistent AND the end-point is simulated (runtime check).
- Always check `IsValid` before accessing port data at runtime. A reference that is `IsConsistent` but not `IsValid` refers to a non-simulated end-point.

### `SetSubscriptionStateIsolated` bypasses subscription callbacks
This method manipulates state directly without invoking actual subscription. Use only for testing subscription-state-dependent behavior in isolation.

### Service discovery attributes fire on the main class
`[OnProviderDiscovered]`, `[OnConsumerDiscovered]`, `[OnConnectionRequested]`, `[OnServiceDiscovery]` are static handlers — they must be in the main class or registered via `DynamicHandlers`. They are not activated automatically in helper classes.

### The low-level API is identified by its first parameter
As stated in the `ServiceDiscovery` remarks: *"All low level API functions have a first parameter identifying the object to which the functionality shall be applied."* The first parameter is always the service communication object (CO) or end-point being operated on.

---

## Version Traps

### `ServiceDiscovery` is not available on .NET 8+
No .NET 8+ version entry exists. Using `ServiceDiscovery` in a .NET 8+ project will cause a compile error or runtime failure. Search the docs for the .NET 8+ equivalent.

### All service-oriented APIs require CANoe 11.0+
`IConsumedFieldRef`, `IProvidedFieldRef`, service discovery attributes, and `ServiceDiscovery` all require CANoe 11.0 minimum on Framework 4.x.

### `ConnectAsync` callbacks run asynchronously
`ConnectionEstablishedCallback` and `ConnectionFailedCallback` are invoked asynchronously. Do not assume they run before the next line of code after `ConnectAsync`.

---

## Common Mistakes

**1. Using `ServiceDiscovery` on .NET 8+**
No .NET 8+ support. Compile error or runtime failure.

**2. Not disposing port reference objects**
Port references implement `IDisposable`. Not disposing them is a resource leak.

**3. Checking `IsConsistent` instead of `IsValid` before accessing port data**
`IsConsistent` only confirms the structural selection. `IsValid` confirms the end-point is actually simulated. Use `IsValid` for runtime checks.

**4. Expecting `SetSubscriptionStateIsolated` to trigger subscription callbacks**
It bypasses callbacks. Use only when you need to test subscription-state-dependent logic in isolation.

**5. Placing service discovery attribute handlers in non-main helper classes without `DynamicHandlers`**
Handlers in helper classes are silently not activated unless the class derives from `DynamicHandlers` or `Runtime.RegisterHandlers` is called.

**6. Assuming `ConnectAsync` has completed before the next statement**
The callbacks are asynchronous. Treat the connection result only inside the callback.
