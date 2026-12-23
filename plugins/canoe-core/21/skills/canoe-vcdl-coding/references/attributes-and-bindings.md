# Attributes and Bindings

Attributes attach extra metadata to vCDL artifacts — most importantly the **binding** that tells CANoe how a distributed object maps to a concrete transport or evaluation model. They are declarative annotations, not code: they configure how the data model interprets the interfaces and members you declare. This file covers authoring them. For how interfaces and members are declared, see `interfaces-and-distributed-objects.md`; for the imports that make binding symbols available, see `file-structure.md`.

## Attribute syntax

An attribute is a name/value pair in square brackets, placed on the line **before** the artifact it annotates:

```vcdl
version 2.0;

namespace DeviceSimulation
{
    [Binding="PnDeviceEval"]
    interface IConfiguration { }
}
```

Multiple attributes can be **grouped**: each bracket may hold a single attribute *or* a comma-separated list of attributes (an "attribute group"). Whether you split them across several brackets or combine them in one is **purely cosmetic** — the grouping has no meaning and the order of attributes is irrelevant. The only rule is that each attribute may be specified **at most once** per artifact. Both of these are valid and equivalent:

```vcdl
version 2.0;

import module "PnDeviceEval";

namespace DeviceSimulation
{
    // Combined in one bracket (legal):
    [Binding="PnDeviceEval", PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleDataA { }

    // Split one-per-line (also legal):
    [Binding="PnDeviceEval"]
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleDataB { }
}
```

This skill **recommends the one-per-line style** for readability and clean diffs, but it is a convention, not a syntactic requirement — comma-separated groups are correct vCDL. (Note: the typedef encoding example in `encodings-and-enums.md` uses a single comma-separated group, which is fine.)

String values are double-quoted (`"PnDeviceEval"`). Enum-literal and numeric values are written bare (`CyclicData`, `0`, `1`), without quotes.

If an enum value must be qualified, use `EnumName.EnumValue` (dot), not `EnumName::EnumValue`.

### Attribute placement and value shorthands

Attributes are always allowed **in front of** the artifact, and many artifacts also accept them **after** the declaration, before the final `;` (the legal positions are artifact-specific; vCDL 2.0 restricted some, so leading placement is the safe default). A member with a trailing attribute is common in the docs:

```vcdl
provided data float Temperature [Unit="°C", AbstractBinding::EndpointDelay=250ms];
```

Two value shorthands exist beyond `name = value`:

- **Flag shorthand attributes** may be written as just the key (e.g. `[HasAnnounceAPI]`) and negated with a leading `!` (e.g. `[!HasAnnounceAPI]`). For **custom attributes**, this requires `FlagValue` / `InvertedFlagValue` in the attribute definition; for **predefined attributes**, use shorthand only where the documentation allows it. This is not limited to boolean-typed attributes.
- **Name-less enum attributes** (since vCDL 2.0): an enumeration-valued attribute may be written by its value alone (e.g. `[Intel]` for `[ByteOrder=Intel]`) — *provided* no other (e.g. custom) attribute shares that value name. If you do qualify, use dot notation (e.g. `ByteOrder.Intel`). The docs recommend keeping the explicit `name = value` form when the value is not self-explanatory.

## Where attributes attach

Attributes can sit on **interfaces** and on individual **interface members**:

```vcdl
version 2.0;

import module "PnDeviceEval";

namespace DeviceSimulation
{
    [Binding="PnDeviceEval"]
    interface IDeviceStatus
    {
        // member-level attribute
        [PnDeviceEvalBinding::StatusType=ProviderStatus]
        provided data uint8 providerStatusInputData;
    }
}
```

They also attach to embedded interface-typed members and to **typedefs** (typedef encoding attributes such as `Impl2Phys`, `Raw2Phys`, `RawType`, and `Unit` are covered in `encodings-and-enums.md`). The list of positions where attributes are valid is not exhaustive; if you need to attach an attribute to an artifact kind not shown here, confirm with the Vector AI Knowledge Server.

## Namespace-qualified attribute names

When an attribute is defined inside a namespace (binding attributes always are), you **must** qualify the attribute name with that defining namespace using `::`:

```vcdl
[PnDeviceEvalBinding::DeviceIndex=0]
[PnDeviceEvalBinding::Slot=1]
[PnDeviceEvalBinding::Subslot=1]
provided data array<uint8, 64> someProvidedExampleData;
```

```vcdl
// WRONG - unqualified attribute name; the defining namespace is missing
[MemberType=CyclicData]

// RIGHT - qualified with the namespace that defines the attribute
[PnDeviceEvalBinding::MemberType=CyclicData]
```

The qualifier can be a multi-level namespace path (`Namespace::Subnamespace::Attribute = Value`). All **predefined** attributes (`Binding`, `Serialization`, `Unit`, the typedef encoding attributes, the common DO attributes below, …) are defined at root level and therefore need no prefix. Alternatively, instead of fully qualifying a namespaced attribute on every use, you can bring its namespace into scope once with a `using` directive.

## Inheritance and the member-override rule

An attribute on an interface applies to **all members of that interface** — members inherit it. If the **same** attribute is also set on an individual member, the member's value **wins** for that member (the same way a subclass overrides a base value in OOP). Members without their own value keep the inherited one.

```vcdl
version 2.0;

import module "PnDeviceEval";

namespace DeviceSimulation
{
    [Binding="PnDeviceEval"]
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleData
    {
        // inherits MemberType = CyclicData from the interface
        provided data array<uint8, 64> someProvidedExampleData;

        // overrides MemberType for THIS member only
        [PnDeviceEvalBinding::MemberType=Records]
        consumed data array<uint8, 64> someConsumedExampleData;
    }
}
```

Here `someProvidedExampleData` has `MemberType = CyclicData` (inherited) and `someConsumedExampleData` has `MemberType = Records` (overridden); the interface-level value is unchanged for every other member.

## The `Binding` attribute

The `Binding` attribute names the binding that drives a distributed object. Its value is a quoted string:

```vcdl
[Binding="PnDeviceEval"]
interface IConfiguration { }
```

A binding identifies the concrete model that backs the interface's members (for example a PROFINET device-evaluation binding). The special value `"Abstract"` selects the **abstract binding** — pure, network-independent simulation with no concrete transport. The Abstract binding still needs its module imported (`import module "Abstract";`) and its attributes live in `AbstractBinding::`:

```vcdl
version 2.0;

import module "Abstract";

namespace MyNamespace
{
    [Binding="Abstract"]
    interface MyInterface
    {
        consumed field int64 myValue;
        provided field array<int64, 5> myArray;
    }

    MyInterface myObject;   // an Abstract-binding interface IS instantiable
}
```

> Do not confuse `[Binding="Abstract"]` (the abstract *binding*, shown here — the interface stays instantiable) with the `abstract` *keyword* (`abstract interface X { }`, which makes the interface non-instantiable). They are independent; see `interfaces-and-distributed-objects.md`.

`Binding` cannot be changed at runtime. It can be set on a member, on an interface, on a distributed-object instance, or on a virtual network. A binding such as `"PnDeviceEval"` usually defines its own namespace of binding-specific attributes (here `PnDeviceEvalBinding::...`), which you then qualify and attach as shown above; the binding module usually has the **same name** as the binding itself (`[Binding="WebSocket"]` ↔ `import module "WebSocket";`). Bindings usually follow this pattern.

> A `Binding` attribute only configures *how* a member communicates — it does **not** by itself connect two DOs. Communication flows from a `provided` member on one DO to a `consumed` member on **another**, so a working model instantiates one side from the interface and the other from `reverse<>` of it, both bound. This is a frequent mistake — see **Connecting two DOs** in `interfaces-and-distributed-objects.md`.

## Bindings must be imported

A binding referenced by a `Binding` attribute — and the namespace of binding attributes it provides — only becomes available when the file **imports the binding module**:

```vcdl
import module "PnDeviceEval";
```

This is `import module "Name";` (a module/binding), distinct from `import "File.vcdl";` (another vCDL file). Without the `import module` line, any use of `[Binding="PnDeviceEval"]` or `[PnDeviceEvalBinding::...]` is unresolved and fails validation.

```vcdl
// WRONG - binding attributes used, but the binding module is never imported
version 2.0;

namespace DeviceSimulation
{
    [Binding="PnDeviceEval"]
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleData { }
}
```

```vcdl
// RIGHT - import the binding module before using its symbols
version 2.0;

import module "PnDeviceEval";

namespace DeviceSimulation
{
    [Binding="PnDeviceEval"]
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleData { }
}
```

In split/multi-file models, **every** file that uses binding symbols must carry its own `import module "...";` — do not rely on another file having imported it. See `file-structure.md` for import discipline and relative paths.

## Available bindings (beyond `Abstract`)

A binding determines **which protocol, network, and parameters** carry a member's data — it is the bridge between CANoe's simulation world and the real world (e.g. a real ECU). `Abstract` (covered above and in `interfaces-and-distributed-objects.md`) is the pure-simulation binding; the others bridge to a concrete transport. Each binding has its **own attribute namespace** (`<Name>Binding::...`) with its own required parameters, and each needs `import module "<Name>";`.

The most relevant for vCDL authoring:

| Binding | Carries data via | Example binding-specific attributes |
|---|---|---|
| `Abstract` | Pure simulation between two DO members in the same virtual network | `AbstractBinding::ID`, `AbstractBinding::Delay` |
| `MQTT` | MQTT broker (Connectivity) | topic / broker config |
| `DDS` | DDS protocol (Connectivity; ROS2 interop) | topic / participant / QoS config. For any DDS modeling, use the `canoe-dds-modeling` skill: it has the binding's rules and where its attribute declarations are |
| `SOME/IP` | Automotive-Ethernet SOME/IP service-oriented comms | service & serialization config (global SOME/IP binding statement) |
| `WebSocket` / `AMQP` / `gRPC` / `HTTP` | Their respective protocols (Connectivity) | endpoint URI, e.g. `WebSocketBinding::Client::URI`, `AMQPBinding::Open::URI` |
| `SilKit` | TCP/IP via the SIL Adapter (talk to software under test) — use `[Binding="SilKit"]` and `import module "SilKit";` | `Serialization` = `Default` / `GoogleProtobuf` |
| `CAPL` / `C#` / `Python` | A program you write that sends/receives the value | — |
| `ASAMXIL` | ASAM XIL Model Access Port | — |
| `FDX` / `Mapping` | FDX protocol (HIL) / linking to other symbols (VT System sysvars, XCP) | — |

This list is **not exhaustive** (others include ADAS, Smart Charging CCS/CHAdeMO/OCPP, IoT Enabler, Distributed Debugging, and more — several gated by CANoe options). For the complete, current set and the exact attributes each binding requires, **search the documentation** with the Vector AI Knowledge Server (queries like `binding`, `MQTT`, `SOME/IP`, `DDS`): the *Communication Concept → Binding* page lists them, and each binding has its own *Distributed Objects (DOs)* page with its attribute table. Do not invent a binding's attribute names — confirm them from its page and validate.

## The `Serialization` attribute

`Serialization` selects how a distributed object's data is serialized on the wire. CANoe integrates `Plain`, `JSON`, and `Google Protobuf`. The value is written bare (it is enum-like):

```vcdl
version 2.0;

import module "WebSocket";

namespace Demo
{
    [Binding="WebSocket"]
    [Serialization=Plain]
    interface IClient
    {
        consumed data string Receiver;
        provided data string Sender;
    }
}
```

With `Serialization = Plain`, `string` data members are sent as UTF-8 and `bytes` members are sent unchanged; other types are unsupported. `Serialization` participates in inheritance/propagation (it can be inherited). Serialization can be shaped further with predefined attributes: `optional` (`[Optional]`) on struct members marks nullable fields that are omitted on transmission when set to `null`; attributes in the `SerializationAttributes::...` namespace (for example `SerializationAttributes::Name` and `SerializationAttributes::GoogleProtobuf::MessageFieldIndex`) require `import module "SerializationAttributes";`.

## Scope-wide defaults: the `using attribute` directive

Beyond inheriting an attribute from an interface, vCDL 2.0 offers `using attribute [...]`, which applies default attributes to **every artifact in a scope** where they are allowed — as if each attribute were copied onto each artifact:

```vcdl
namespace Demo
{
    using attribute [DispatchToAnalysis=MonitoredOnly];
    // every eligible artifact in Demo gets this default
}
```

## Custom attributes (the `attribute` keyword)

Besides consuming predefined and binding attributes, you can **define your own** with the `attribute` keyword. The definition states where the attribute may be used (`Target`/`Targets`) and may set meta-attributes such as `Mutable` (changeable during measurement, default `false`), `FlagValue`, and `InvertedFlagValue`:

```vcdl
[Target=distobj.instance]
attribute int32 ValueAttribute;
```

A custom attribute that shares a name with a built-in enum value shadows the name-less enum shorthand — another reason to prefer explicit `name = value` notation.

## Common predefined distributed-object attributes

Distributed objects share a set of predefined (non-binding-namespaced) attributes loaded dynamically into the parser. Anything allowed on a DO instance/member may also be attached to its interface/members. The most common, with their defaults:

| Attribute | Type | Default | Notes |
|---|---|---|---|
| `Binding` | string | empty | The binding for a member; not changeable at runtime. |
| `CommunicationPattern` | `SharedMemory` / `PublishSubscribe` / `SendReceive` | `PublishSubscribe` | Hints the communication style. |
| `Ownership` | `Exclusive` / `Shared` | `Exclusive` | One vs. many providers (Publish/Subscribe, SharedMemory). |
| `AutoConnect` | bool | `True` | Auto-connect the member. |
| `VirtualNetwork` / `VirtualNetworks` | VN ref / list | — | Attach to one / several virtual networks. |

Others include `HasAnnounceAPI`, `AutoSubscribe`, `AutoAnnounce`, `TxTrigger`, `TxCycleTime`, `TxValueRepresentation`, `ValueAssignmentEvents`, and `DistributionType`. Consult the Vector AI Knowledge Server for the full table and each attribute's `Target` (where it may be placed) when you need one not listed here.

## Quick checklist

- Comma-separated attribute groups in one bracket are legal (grouping is cosmetic, order irrelevant, each attribute at most once); one-per-line is this skill's recommended *style*, not a requirement.
- Qualify attribute names defined in a namespace: `[BindingNs::Attr=Value]`.
- Quote string values (`"PnDeviceEval"`, `"Abstract"`); write enum/number values bare.
- Interface attributes are inherited by all members; a member-level value of the same attribute overrides it for that member only.
- `import module "Name";` in every file that references the binding `"Name"` or its attribute namespace.
- For typedef encoding attributes (`Impl2Phys`, `Raw2Phys`, `RawType`, `Unit`), see `encodings-and-enums.md`. For the underlying data types attributes annotate, see `data-types.md`.
- If you are unsure whether an attribute is valid in a given position, do not guess — query the Vector AI Knowledge Server or validate a minimal example with `ValidateAndImport` (`validateOnly: true`) and read the errors.

## Common Mistakes

### Missing `import module "..."` for binding symbols

When you reference binding symbols (for example a namespace-qualified attribute like `PnDeviceEvalBinding::MemberType = CyclicData`), the binding module must be imported with `import module "..."`. A file import (`import "...vcdl"`) does not bring in binding symbols.

```vcdl
// WRONG: uses PnDeviceEvalBinding without importing the module
version 2.0;
namespace Cfg
{
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleData { }
}
```

```vcdl
// RIGHT
version 2.0;
import module "PnDeviceEval";
namespace Cfg
{
    [PnDeviceEvalBinding::MemberType=CyclicData]
    interface ISubmoduleData { }
}
```

Every file that uses binding symbols must carry its own `import module "...";` — a sibling file having imported it does not help. See `file-structure.md` for import discipline.

### Treating comma-separated attribute groups as illegal

Multiple attributes in one bracket (`[A=1, B=2]`) are valid vCDL — grouping is cosmetic and order-irrelevant (each attribute at most once). One-attribute-per-line is a readability convention, not a requirement, so do not "fix" a comma-separated group as if it were a syntax error.

```vcdl
// WRONG (agent behavior): splitting the group — unnecessary churn
[Binding="Abstract"]
[MaxSubscriber=10]
interface ISensor { provided data int32 temp; }
```

```vcdl
// RIGHT: comma-grouped attributes are valid vCDL — leave them alone
[Binding="Abstract", MaxSubscriber=10]
interface ISensor { provided data int32 temp; }
```

### Using `::` to qualify enum values instead of `.`

Enum values in attribute expressions must be qualified with a dot (`.`), not the namespace separator (`::`). Using `::` for an enum value is a syntax error.

```vcdl
// WRONG: double-colon used to qualify an enum value
[ByteOrder::Intel]
provided data uint32 counter;
```

```vcdl
// RIGHT: dot notation for enum values
[ByteOrder.Intel]
provided data uint32 counter;
```

Namespace-qualified *attribute names* (such as `PnDeviceEvalBinding::MemberType`) still use `::`. The rule applies specifically to the *value* side of an attribute.

### Forgetting that member-level attributes override interface-level ones

An attribute set on an interface is inherited by all its members. If you also set the same attribute on a specific member, the member's value silently overrides the inherited one for that member only — the interface-level value is not changed. Accidentally setting a conflicting attribute on a member without realising the interface already defines it is a common source of subtle misconfiguration.

```vcdl
// WRONG: developer expects MemberType=CyclicData for all members, but the
// override on someConsumedExampleData silently changes it to Records
[Binding="PnDeviceEval"]
[PnDeviceEvalBinding::MemberType=CyclicData]
interface ISubmoduleData
{
    provided data array<uint8, 64> someProvidedExampleData;
    [PnDeviceEvalBinding::MemberType=Records]      // overrides for this member only
    consumed data array<uint8, 64> someConsumedExampleData;
}
```

```vcdl
// RIGHT: intentional override — document why the member differs from the interface default
[Binding="PnDeviceEval"]
[PnDeviceEvalBinding::MemberType=CyclicData]
interface ISubmoduleData
{
    provided data array<uint8, 64> someProvidedExampleData;  // inherits CyclicData
    [PnDeviceEvalBinding::MemberType=Records]  // intentional: acyclic record transfer
    consumed data array<uint8, 64> someConsumedExampleData;
}
```
