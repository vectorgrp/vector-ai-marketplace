---
name: canoe-dds-modeling
description: Use when modeling DDS communication in CANoe with vCDL and the RTI Connext DDS binding (import module "DDS") — topics, domain participants, publishers and subscribers, data readers and writers, QoS as vCDL attributes or RTI QoS XML profiles, keys and IDL-to-vCDL type mapping, simulated-network vs real-NIC setup, the binding's consumed methods, DDS monitoring events — or when a CANoe DDS participant sends or receives nothing, reports incompatible QoS, or the vCDL import rejects a DDS attribute. Use with canoe-vcdl-coding for general vCDL syntax.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# canoe-dds-modeling

The DDS binding maps CANoe distributed objects (DOs) onto RTI Connext DDS. You describe the DDS side entirely in vCDL, and the attributes in the `DDS` namespace configure domain, topic, QoS and network. The binding builds the full DDS entity hierarchy, **including the Publisher and Subscriber layer** between the participant and its writers and readers. Unlike most other CANoe bindings, that middle layer is configurable through its own attributes (`DDS::Publisher::*`, `DDS::Subscriber::*`).

**REQUIRED BACKGROUND:** `canoe-vcdl-coding` for vCDL syntax, the data-source validate-and-import loop, and the edit conventions. This skill adds only what is DDS-specific.

## The binding's own vCDL files are the source of truth

Generic DDS knowledge produces plausible attribute names that do not exist (`DDS::QoSFile`, `DDS::Participant::…`, `DDS::Topic::TypeName`, `DDS::Writer::History::Depth`). Never guess an attribute, method or monitoring member: read it from the installed binding's system vCDL files, named `Vector.CANoe.FunctionBus.DDSXBinding.*.vcdl`. They document every declaration with its type, default, allowed targets and whether it can change at runtime.

| File | Contains |
|---|---|
| `…DDSXBinding.vcdl` | The system vCDL. It imports all the files below |
| `…DDSXBinding.Attributes.vcdl` | Every `DDS::…` attribute |
| `…DDSXBinding.Methods.vcdl` | The consumed methods (`_DDS::IParticipantMethods`) |
| `…DDSXBinding.Monitoring.vcdl` | `DDS::DDSMonitor` and its event types |
| `…DDSXBinding.BindingInfo.vcdl` / `…RTILogger.vcdl` | `DDS::DDSBindingInfo` and `DDS::RTILogger` |
| `…DDSXBinding.Template.vcdl` | A complete starter file, the best template for a new vCDL |

If only `Vector.CANoe.FunctionBus.DDSBinding.*` files (no `X`) are installed, the binding is the older Cyclone DDS-based one, and this skill does not apply.

## How vCDL maps to DDS

| vCDL | DDS entity |
|---|---|
| DO instance of a `[Binding="DDS"]` interface | DomainParticipant |
| All `provided` members of a participant | One Publisher by default. Set `DDS::Publisher::EntityName` per member to split them over several Publishers |
| All `consumed` members of a participant | One Subscriber by default. Set `DDS::Subscriber::EntityName` per member to split them |
| `provided data T m;` | DataWriter on topic `DDS::Topic::Name`, type `T` |
| `consumed data T m;` | DataReader on topic `DDS::Topic::Name`, type `T` |
| Type `T` | DDS type. Its type name is the **full vCDL path** (`Vehicle::WheelSpeed`) unless `DDS::Topic::Typename` overrides it |
| Data type attributes (`DDS::Key`, `DDS::Extensibility`, `DDS::ID`, …) | IDL annotations. See `references/types-and-idl.md` |

Partition, presentation and group data are Publisher and Subscriber QoS, so separate Publishers or Subscribers are how one participant uses several partitions. The group is also the unit for `DisconnectEntity`/`ConnectEntity` with `Kind = PUBLISHER` or `SUBSCRIBER`.

## Minimal working file

```vcdl
version 2.1;
import module "DDS";

namespace Vehicle
{
  struct WheelSpeed
  {
    uint16 wheelId;
    float speedKmh;
  }

  [CommunicationPattern=SendReceive]
  [Binding="DDS"]
  [DDS::Domain::ID=5]
  [DDS::Writer::Reliability=RELIABLE]
  interface IWheelSensor
  {
    [DDS::Topic::Name="vehicle/wheel/speed"]
    provided data WheelSpeed wheelSpeed;
  }

  [CommunicationPattern=SendReceive]
  [Binding="DDS"]
  [DDS::Domain::ID=5]
  [DDS::Reader::Reliability=RELIABLE]
  interface IDashboard
  {
    [DDS::Topic::Name="vehicle/wheel/speed"]
    consumed data WheelSpeed wheelSpeed;
  }

  IWheelSensor wheelEcu;
  IDashboard dashboard;
}
```

Each side is its own forward interface with its own QoS. For a fuller starting point, copy the binding's `…DDSXBinding.Template.vcdl`.

## Hard rules

An attribute name that does not exist fails validation. Violations of the binding's own rules do **not**: validation still returns `success: true` and lists them only as **warnings**, sometimes prefixed with `FATAL:`. The affected member then does not work. Treat every DDS warning from validation as an error and fix it before importing.

1. **`[CommunicationPattern=SendReceive]`** on every DDS interface. Any other pattern is an error.
2. **Set `DDS::Domain::ID` explicitly** to a value from 0 to 232. The default `-38` is deliberately invalid.
3. **Member types must be a struct or union.** A scalar, string, list or enum as the member type is rejected, so wrap it in a struct.
4. **Only `data` members, plus the binding's consumed methods.** `event` and `field` members are unsupported. The only supported methods are the ones in `…DDSXBinding.Methods.vcdl` (liveliness, reader status, discovery snapshot and participant data, ignoring entities, dispose/unregister of instances, and disconnecting or connecting single members, Publishers and Subscribers). Get them by inheriting `_DDS::IParticipantMethods` (`interface IMyParticipant : _DDS::IParticipantMethods`) instead of declaring them yourself; any other method is rejected.
5. **For each entity, use either a QoS XML profile or inline QoS attributes, never both.** Setting `DDS::Writer::QoSLibraryAndProfileName` and any other `DDS::Writer::*` QoS attribute on the same writer is an error ("QoS was set using QoS Profiles AND vCDL attributes"). The same applies to Reader, Topic, Publisher, Subscriber and DomainParticipant. See `references/qos.md`.
6. **`*::QoSLibraryAndProfileName` requires `DDS::Settings::QoSFilePath`**, and the `Library::Profile` must exist in that file.
7. **Set `DDS::IPConfig::Node` and `DDS::IPConfig::Network` together or not at all.** They cannot be combined with `DDS::Domain::NetworkInterface`. See `references/network-and-discovery.md`.
8. **One topic name per domain carries exactly one type.** For two structurally identical types in different namespaces, set `DDS::Topic::Typename` on both.

## Avoid `reverse<>`

Do not model the opposite side of a participant as `reverse<I>`. The member directions flip, but the QoS attributes do not: a `DDS::Writer::*` attribute on the interface keeps configuring writers and never reaches the readers of the reversed instance, which then run with the RTI defaults and often end up incompatible with the writer. Model each side as its own forward interface with its own reader or writer QoS, as in the minimal file above.

A participant that inherits `_DDS::IParticipantMethods` (or declares any consumed method) cannot be reversed at all.

## Attribute placement

| Scope | Where it goes | Attributes |
|---|---|---|
| Module (global) | Between `import module "DDS";` and `refine module "DDS";` | `DDS::Settings::DomainParticipantMonitoring`, `DisableAllEvents`, `ThreadPoolSize`, `UserQoSXMLValidation`, `EnableUnlimitedLists`, `KeyPropagation`, `RTKCreateDestroy`, `DDS::Log::*` |
| Participant | Interface or DO instance | `DDS::Domain::*`, `DDS::IPConfig::*`, `DDS::Settings::QoSFilePath`, `DDS::DomainParticipant::*` |
| Topic | Interface member (or DO instance member) | `DDS::Topic::Name`, `DDS::Topic::Typename` (members only, **not** on the interface) |
| Publisher, Subscriber, endpoint | Interface, interface member, DO instance, DO instance member | `DDS::Publisher::*`, `DDS::Subscriber::*`, `DDS::Writer::*`, `DDS::Reader::*`, `DDS::Topic::QoSLibraryAndProfileName`, `DDS::Topic::TopicData` |
| Data type | Struct or union member | `DDS::Key`, `DDS::Extensibility`, `DDS::ID`, `DDS::AutoID`, `DDS::HashID`, `DDS::DiscriminatorType`, `DDS::DiscriminatorValue` |

The normal vCDL inheritance rules apply: an attribute set on the interface applies to all members, and a member-level value wins. Put QoS that differs per instance on the DO instance, for example `OwnershipStrength` for redundant publishers.

`DDS::Writer::*` and `DDS::Publisher::*` are read only for `provided` members. `DDS::Reader::*` and `DDS::Subscriber::*` are read only for `consumed` members. An attribute on the wrong side is **ignored silently, with no error and no warning**.

## Silent defaults (no error, but wrong on the wire)

| You write | DDS gets | Fix |
|---|---|---|
| `string` (unbounded) | `string<255>` | Match the IDL bound, or relax the CANoe reader with `DDS::Reader::TypeConsistency_ignoreStringBounds=true` (see `types-and-idl.md`) |
| `list<T>` (unbounded) | `sequence<T, 100>` | `list<T, N>` matching the IDL, or `[DDS::Settings::EnableUnlimitedLists=true]` at module scope |
| `enum E : uint8 {…}` | `int32` enum (with a warning) | Declare enums `: int32` |
| `[Optional]` member | Requires XCDR2 | `DDS::Writer::DataRepresentation=XCDR2` / `DDS::Reader::DataRepresentation=XCDR2` (or `ALL`) |
| Type in `namespace types::SomeModule` | DDS type name `types::SomeModule::T` | Mirror the IDL module path in the namespaces, or set `DDS::Topic::Typename` |
| No reliability attribute | RTI defaults: writer RELIABLE, reader BEST_EFFORT | Set both sides explicitly |
| No `DDS::Log::Level` | Only errors are reported | Set `[DDS::Log::Level=WARNING]` at module scope while developing (see `references/troubleshooting.md`) |

## Workflow

1. **Collect the inputs.** You need the type definitions, the topic names, the domain ID, any QoS XML file and its profile names. Types and topics usually come as **IDL files** or as **RTI system XML files** (XML descriptions of types, topics and participants). CANoe's DDS Converter (Tools ribbon tab, **DDS Converter**) converts either into vCDL. Use its output as the starting point, then review it against this skill. Also establish, for each topic, whether CANoe **replaces** a node (so it is the writer) or **observes or tests** one (so it is the reader).
2. **Model the types** using `references/types-and-idl.md`. Mirror the IDL modules as namespaces so that the type names match the real system.
3. **Write the interfaces and DOs**, one forward interface per participant role. When CANoe plays both sides of a topic, write two interfaces, not `reverse<>`.
4. **Choose the network mode**: a simulated CANoe Ethernet network (`IPConfig::Node`/`Network`) or a real NIC (`Domain::NetworkInterface`). See `references/network-and-discovery.md`.
5. **Choose the QoS source for each entity**: an XML profile or inline attributes, never both on one entity. See `references/qos.md`. Check that the reader and writer QoS are compatible.
6. **Validate and import** with the `canoe-vcdl-coding` loop. A validation that succeeds can still carry DDS warnings that break a member (see *Hard rules*), so fix every one before importing. For messages during the measurement, see `references/troubleshooting.md`.
7. **CAPL, C# or Python access** to DO members follows the coding skills. For DDS-specific runtime control (consumed methods, `Connect`/`Disconnect`, monitoring events) see `references/troubleshooting.md`.

When data does not flow, go to `references/troubleshooting.md` and work through its checklist in order before changing anything.

## Reference routing

| Task touches | Open |
|---|---|
| Any attribute name, type, default, allowed target, or whether it can change at runtime | The installed `…DDSXBinding.Attributes.vcdl` (see above) |
| IDL to vCDL, keys, unions, extensibility, member IDs, bounds, rejected types | `references/types-and-idl.md` |
| QoS profiles and XML files, inline QoS, request/offer compatibility, runtime-mutable QoS | `references/qos.md` |
| Simulated network vs real NIC, VLAN, discovery peers, multicast, IPv6 | `references/network-and-discovery.md` |
| "No data", binding messages, monitoring events, consumed methods, Connect/Disconnect | `references/troubleshooting.md` |
| Filtering captured RTPS traffic in the Protocol Monitor | `canoe-rtps-filter-syntax` |

## Common mistakes

| Wrong | Right |
|---|---|
| `DDS::QoSFile`, `DDS::QoSFilePath` | `DDS::Settings::QoSFilePath` |
| `DDS::Participant::QoSLibraryAndProfileName` | `DDS::DomainParticipant::QoSLibraryAndProfileName` |
| `DDS::Topic::TypeName` | `DDS::Topic::Typename` |
| `DDS::Writer::History::Kind` / `History::Depth` | `DDS::Writer::History=KEEP_LAST` + `DDS::Writer::KEEP_LAST_Depth=5` |
| `DDS::MaxLength=32` on a string | No such attribute exists. See *Bounds* in `types-and-idl.md` |
| `DDS::Domain::Monitoring`, `DDS::DisableAllEvents` (names from the older DDS binding) | `DDS::Settings::DomainParticipantMonitoring`, `DDS::Settings::DisableAllEvents` at module scope |
| `[DDS::Topic::Name=…]` on the interface | On each member |
| `reverse<I>` for the opposite side | A second forward interface with its own QoS |
| Declaring `AssertLiveliness` or another binding method by hand | Inherit `_DDS::IParticipantMethods` |
| QoS profile **and** inline QoS on the same writer | Pick one per entity |
| `DDS::Writer::QoSLibraryAndProfileName` on a `consumed` member | `DDS::Reader::QoSLibraryAndProfileName` |
| Network and node assumed to be set up only in the Communication Setup | `[DDS::IPConfig::Node="…"]` + `[DDS::IPConfig::Network="…"]` in vCDL |
| `QoSFilePath` relative to the vCDL file | The binding takes the path as given. Use an absolute path and tell the user that the configuration is now machine-specific. On an RT system, see `references/qos.md` |
| Missing `CommunicationPattern=SendReceive` | Required on every DDS interface |
