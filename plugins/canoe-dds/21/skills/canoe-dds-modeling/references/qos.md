# QoS

QoS can come from two independent sources:

1. **Inline vCDL attributes**: `DDS::Writer::Reliability`, `DDS::Reader::Durability`, and so on.
2. **An RTI QoS XML profile**: `DDS::Settings::QoSFilePath` plus `DDS::<Entity>::QoSLibraryAndProfileName="Library::Profile"`.

## The one rule: one source per entity

For each entity, the binding either loads the profile or collects the inline attributes. **If it finds both, that is an error**: "QoS was set using QoS Profiles AND vCDL attributes. Please set the QoS using only one of these methods for member: …". There is no merge and no precedence.

The entities are checked independently:

| Entity | Profile attribute | Inline attributes |
|---|---|---|
| DomainParticipant | `DDS::DomainParticipant::QoSLibraryAndProfileName` | `DDS::DomainParticipant::*` |
| Topic | `DDS::Topic::QoSLibraryAndProfileName` | `DDS::Topic::TopicData` |
| Publisher | `DDS::Publisher::QoSLibraryAndProfileName` | `DDS::Publisher::*` |
| Subscriber | `DDS::Subscriber::QoSLibraryAndProfileName` | `DDS::Subscriber::*` |
| DataWriter | `DDS::Writer::QoSLibraryAndProfileName` | `DDS::Writer::*` |
| DataReader | `DDS::Reader::QoSLibraryAndProfileName` | `DDS::Reader::*` |

So mixing sources across entities is legal. For example, a participant profile from XML combined with an inline `DDS::Writer::OwnershipStrength` works. Mixing within one entity is not.

Because attributes are inherited, a `DDS::Writer::QoSLibraryAndProfileName` on the interface combined with a `DDS::Writer::OwnershipStrength` on the DO instance still produces **both sources on the same writer**, which is an error. To vary one policy per instance while using profiles, define one profile per variant in the XML and select the profile on each instance.

## Using a QoS XML file

```vcdl
[CommunicationPattern=SendReceive]
[Binding="DDS"]
[DDS::Domain::ID=5]
[DDS::Settings::QoSFilePath="C:/Projects/Vehicle/qos/vehicle_qos.xml"]
[DDS::DomainParticipant::QoSLibraryAndProfileName="VehicleLib::Reliable"]
interface IWheelSpeed
{
  [DDS::Topic::Name="vehicle/wheel/speed"]
  [DDS::Writer::QoSLibraryAndProfileName="VehicleLib::Reliable"]
  provided data WheelSpeed wheelSpeed;
}
```

- `QoSFilePath` is required whenever any `QoSLibraryAndProfileName` is set. Without it you get an error, not a fallback to the defaults.
- The profile name has the form `"<qos_library name>::<qos_profile name>"`, and both parts must exist in the file. Check them against the XML before validating.
- The binding uses the path exactly as written; it does not resolve it relative to the vCDL file or to the configuration. Use an absolute path, and tell the user that this makes the configuration machine-specific. On an RT system, see *QoS file on an RT system* below.
- Each DomainParticipant references exactly one QoS file. If its profiles are spread over several files, merge them into one.
- Do not name the file `USER_QOS_PROFILES.xml`; the binding rejects that name. RTI loads a `USER_QOS_PROFILES.xml` from the working directory automatically, and a faulty one there is reported as an error.
- The file is validated against RTI's QoS XSD by default (`DDS::Settings::UserQoSXMLValidation=VALIDATE_WITH_XSD`). If the file was written for a different RTI version, validation can fail. Change the module setting only when the user accepts skipping validation.
- A participant profile **overrides `DDS::Domain::NetworkInterface`**: the interface setting is ignored, with a warning. Put the interface selection into the profile, for example with transport properties.
- A minimal profile file looks like this:

```xml
<?xml version="1.0"?>
<dds xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
     xsi:noNamespaceSchemaLocation="https://community.rti.com/schema/7.3.0/rti_dds_qos_profiles.xsd"
     version="7.3.0">
  <qos_library name="VehicleLib">
    <qos_profile name="Reliable">
      <datawriter_qos>
        <reliability><kind>RELIABLE_RELIABILITY_QOS</kind></reliability>
        <durability><kind>TRANSIENT_LOCAL_DURABILITY_QOS</kind></durability>
      </datawriter_qos>
      <datareader_qos>
        <reliability><kind>RELIABLE_RELIABILITY_QOS</kind></reliability>
        <durability><kind>TRANSIENT_LOCAL_DURABILITY_QOS</kind></durability>
      </datareader_qos>
    </qos_profile>
  </qos_library>
</dds>
```

## QoS file on an RT system

In distributed mode (for example with a VN8917 as the RT server), the measurement runs on the device, where a path on the user's PC does not exist. Have CANoe copy the file to the device and point `QoSFilePath` at the copy:

1. Register the QoS XML as a User File: **File → Options → Extensions → User Files**, click **Add**, select the XML, make sure the entry is activated, and save the configuration. CANoe then copies the file to the device's user files folder (for example `D:\UserFiles\` on a VN8917) every time the measurement starts.
2. Set `QoSFilePath` to the file's absolute path **on the device**, for example `[DDS::Settings::QoSFilePath="D:/UserFiles/vehicle_qos.xml"]`. The Communication Setup reports warnings for this path because it does not exist on the PC; these can be ignored.
3. Restart the measurement so that CANoe loads the changed vCDL, with the device connected as the RT server.

## Inline QoS: names that differ from the DDS spec

Policies with sub-fields are flattened with an underscore. They are not nested namespaces.

| DDS policy field | vCDL attribute |
|---|---|
| history.kind / history.depth | `History=KEEP_LAST` / `KEEP_LAST_Depth=5` |
| reliability.max_blocking_time | `Writer::Reliability_MaxBlockingTime=100ms` |
| liveliness.kind / lease_duration | `Liveliness=MANUAL_BY_PARTICIPANT` / `Liveliness_leaseDuration=2s` |
| ownership_strength.value | `Writer::OwnershipStrength=20` |
| resource_limits.max_samples … | `ResourceLimits_MaxSamples`, `ResourceLimits_MaxInstances`, `ResourceLimits_MaxSamplesPerInstance` |
| durability_service.* | `Writer::DurabilityService` (history kind), `DurabilityService_HistoryDepth`, … |
| partition.name | `Publisher::Partition` / `Subscriber::Partition`, as a semicolon-separated string |
| data_representation | `Writer::DataRepresentation=XCDR2`, `Reader::DataRepresentation=ALL` |
| type_consistency.* (reader) | `Reader::TypeConsistency_kind`, `TypeConsistency_ignoreStringBounds`, … |
| content filter | `Reader::ContentFilter="speed > 50"` (SQL-like) |

Time values use vCDL time literals: `100ms`, `1.5s`, `2s`.

## Request/offered compatibility

A writer and a reader match only if the offered QoS (writer) is at least what the reader requests. A mismatch is silent on the data path. It shows up only as `requestedIncompatibleQoSEvent` / `offeredIncompatibleQoSEvent` on `DDS::DDSMonitor`.

| Policy | Matches when |
|---|---|
| Reliability | writer `RELIABLE`, or both `BEST_EFFORT` (a RELIABLE reader never matches a BEST_EFFORT writer) |
| Durability | writer ≥ reader, in the order `VOLATILE < TRANSIENT_LOCAL < TRANSIENT < PERSISTENT` |
| Deadline | writer period ≤ reader period |
| LatencyBudget | writer ≤ reader |
| Liveliness | writer kind ≥ reader kind (`AUTOMATIC < MANUAL_BY_PARTICIPANT < MANUAL_BY_TOPIC`), and writer lease ≤ reader lease |
| Ownership | same kind on both sides |
| DestinationOrder | writer ≥ reader (`BY_RECEPTION_TIMESTAMP < BY_SOURCE_TIMESTAMP`) |
| Presentation | writer access scope ≥ reader, and coherent/ordered access requested only if offered |
| DataRepresentation | the writer's representation is in the reader's accepted list (`Reader::DataRepresentation=ALL` accepts both) |
| Partition | at least one partition name in common (an empty string means the default partition) |

When CANoe has to talk to an existing system, derive the CANoe side from the real side: copy the real writer's QoS onto the CANoe reader at most, and onto the CANoe writer at least.

## Common patterns

| Goal | Attributes |
|---|---|
| Late joiners receive the last value | Writer and reader `Reliability=RELIABLE`, `Durability=TRANSIENT_LOCAL`; writer `History=KEEP_LAST`, `KEEP_LAST_Depth=N` |
| Redundant publishers with failover | Writer and reader `Ownership=EXCLUSIVE`; `Writer::OwnershipStrength` set per DO instance; add liveliness (`MANUAL_BY_PARTICIPANT` plus a lease duration) so that a silent writer loses ownership |
| Detect a silent publisher | `Writer::Deadline` and `Reader::Deadline`, then watch `requestedDeadlineMissedEvent` |
| Receive only part of the data | `Reader::ContentFilter="…"` |
| Fetch history on demand | Writer `Durability=TRANSIENT_LOCAL`, `TopicQueryDispatch=true`; `Reader::TopicQuery="…"` |
| Different partitions within one participant | A distinct `Publisher::EntityName` (or `Subscriber::EntityName`) per member group, each with its own `Partition` |

## Changing QoS during the measurement

Attributes declared with `Mutable` in `…DDSXBinding.Attributes.vcdl` can change at runtime: `Deadline`, `Lifespan`, `TimeBasedFilter`, `Partition`, `GroupData`, `UserData`, `OwnershipStrength`, and the `Show*Event` switches. Runtime changes take effect only when `DDS::EnableMutable` is `QOS` (for QoS values), `EVENTS` (for the `Show*` switches) or `ON` (for both). With the default `OFF`, they are ignored.

A runtime change is not kept across `DisconnectEntity`/`ConnectEntity`: the recreated entity starts again with the QoS from the vCDL and the QoS file.

## Common mistakes

- Setting a profile on the interface and an inline QoS attribute on the instance, which gives both sources on one entity.
- Using `DDS::Writer::QoSLibraryAndProfileName` on a `consumed` member. It configures no reader, so the reader runs with the defaults.
- Expecting a matching `Writer::Reliability` alone to make the link reliable. Without an explicit setting the RTI reader default is `BEST_EFFORT`.
- Hard-coding the user's personal path in `QoSFilePath` without saying so.
