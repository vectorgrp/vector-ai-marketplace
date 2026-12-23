# Troubleshooting and runtime control

## Switch the binding messages on first

The binding reports most problems itself, but by default only its **errors** are shown. Several of the problems below are reported only as warnings, so switch them on before debugging:

```vcdl
import module "DDS";

[DDS::Log::Level=WARNING]
[DDS::Log::RTIVerbosity=WARNING]
refine module "DDS";
```

- `DDS::Log::Level` (`ERROR`, `WARNING`, `INFO`; default `ERROR`) filters the binding's own messages. Use `INFO` for the most detail.
- `DDS::Log::RTIVerbosity` sets RTI Connext's own log level independently. Without it, `DDS::Log::Level` is used.
- Where the messages appear:
  - Validation and import problems go to the validation result and the Communication Setup messages. Binding rule violations appear there as warnings, not errors, regardless of `DDS::Log::Level`.
  - During the measurement, the binding's info and warning messages go to `DDS::DDSBindingInfo.Status` (`Code`, `SubCode`, `Message`, `Member`, `Severity`), and RTI's messages go to `DDS::RTILogger.Status`.
- `DDS::DDSBindingInfo`, `DDS::RTILogger` and `DDS::DDSMonitor` are only active when something uses them. Add them to a Trace or Data window, or handle them in CAPL. A status nobody observes is never shown.

## "The reader gets nothing": check in this order

Stop at the first item that is wrong, fix it, and validate again. Each later item assumes the earlier ones are correct.

1. **Read the binding messages** with the logging above switched on.
2. **Network mode.** `IPConfig::Node`/`Network` set → simulated network. `Domain::NetworkInterface` set → real NIC. Both set → that is the bug. Is the other side actually on that network? See `network-and-discovery.md`.
3. **Domain ID.** Is it set (not `-38`), and identical on both sides?
4. **Topic name.** Topic names are case-sensitive and must match exactly, including `/` separators and any `rt/` prefix used by ROS 2.
5. **Type name.** The default is the full vCDL path. Does it equal the remote type name (`Vehicle::Status`, not `Dash::Status`)? If not, mirror the namespaces or set `DDS::Topic::Typename`.
6. **Type layout.** Compare the keys, member types and widths, bounds and extensibility with the IDL. See `types-and-idl.md`. A type mismatch fires `inconsistentTopicEvent` or prevents matching.
7. **QoS compatibility.** Watch `requestedIncompatibleQoSEvent` (reader side) and `offeredIncompatibleQoSEvent` (writer side); `IncompatibleQoS` and `last_policy_id` name the offending policy. See the compatibility table in `qos.md`. A side modeled as `reverse<>` often lands here, because its QoS was not reversed.
8. **Partition, content filter and time-based filter.** Any of these can make a matched reader receive nothing.
9. **Discovery.** Check the peers, multicast, TTL and interface lists, in that order. `GetDiscoveredParticipantData` and `TakeDiscoverySnapshot` (below) show what this participant has discovered.
10. **Direction and entity state.** The CANoe side that should receive must declare the member as `consumed`. Also check that the member's entity was not left closed by `CreateOnConnect=false` or a `DisconnectEntity` call.

A matched reader shows `subscriptionMatchedEvent.current_count > 0`. If the count is greater than zero and no samples arrive, the problem is QoS, filtering or the writer, not discovery.

## Monitoring events: `DDS::DDSMonitor`

The binding provides one monitor DO, `DDS::DDSMonitor`. You cannot instantiate another one. Most of its members carry a `DDS_Info` struct (`pathName`, `DDSTypename`, `domainID`, `qosConfigFile`, `topicName`) that identifies which endpoint fired the event. The full list and the event structs are in `…DDSXBinding.Monitoring.vcdl`.

| Member | Fires when |
|---|---|
| `subscriptionMatchedEvent` / `publicationMatchedEvent` | A reader or writer matches or unmatches a remote endpoint |
| `requestedIncompatibleQoSEvent` / `offeredIncompatibleQoSEvent` | QoS prevents a match |
| `requestedDeadlineMissedEvent` / `offeredDeadlineMissedEvent` | A deadline period passes without a sample |
| `livelinessChangedEvent` / `livelinessLostEvent` | A writer is alive or not alive |
| `sampleLostEvent` / `sampleRejectedEvent` | Samples were lost, or rejected because of resource limits |
| `inconsistentTopicEvent` | The same topic name is used with an incompatible type |
| `participantAvailabilityChangedEvent`, `readerAvailabilityChangedEvent`, `writerAvailabilityChangedEvent` | Discovery has seen an entity appear or disappear |
| `reliableReaderActivityChangedEvent`, `reliableWriterCacheChangedEvent` | Off by default (high frequency) |
| `dataWriterApplicationAcknowledgmentEvent` | A reader processed a sample. Off by default; needs application acknowledgment (`APPLICATION_AUTO_ACKNOWLEDGMENT_MODE` or `APPLICATION_EXPLICIT_ACKNOWLEDGMENT_MODE` in the reliability QoS), which only a QoS XML profile can set |
| `invalidLocalIdentityAdvanceNoticeEvent` | A local security certificate is about to expire (only with RTI Security) |
| `serviceRequestAcceptedEvent` | RTI service request accepted |
| `dataReaderCacheStatusEvent`, `dataReaderProtocolStatusEvent`, `discoveredParticipantDataEvent` | Only as the answer to the consumed methods of the same name (below) |

If an event never fires, check these gates in order:

1. Is its `Show*Event` attribute set to `DISABLE` on that endpoint? The two `Reliable*` events and the application acknowledgment event default to `DISABLE`.
2. Is `[DDS::Settings::DisableAllEvents=true]` set at module scope?
3. Does anything use the member, such as a CAPL handler, a Trace or Data window, or a test?
4. For the three `*AvailabilityChangedEvent` members: `DDS::Settings::DomainParticipantMonitoring` defaults to `ONLY_REMOTE`, which hides CANoe's own endpoints. Set `ALL` at module scope to see local endpoints too, or `NONE` to switch the events off.

Turning a `Show*` switch on or off during the measurement requires `DDS::EnableMutable=EVENTS` or `ON`.

## Consumed methods

The binding's methods are declared in `…DDSXBinding.Methods.vcdl`, in the abstract interface `_DDS::IParticipantMethods`. Inherit it on a participant's interface to get all of them:

```vcdl
[CommunicationPattern=SendReceive]
[Binding="DDS"]
[DDS::Domain::ID=5]
interface IWheelSensor : _DDS::IParticipantMethods
{
  [DDS::Topic::Name="vehicle/wheel/speed"]
  provided data WheelSpeed wheelSpeed;
}
```

| Method | Does |
|---|---|
| `AssertLiveliness(WriterName)` | Asserts liveliness of one writer, for `MANUAL_BY_PARTICIPANT` / `MANUAL_BY_TOPIC` liveliness |
| `GetDataReaderCacheStatus(ReaderName)` / `GetDataReaderProtocolStatus(ReaderName)` | Publishes the reader's cache or protocol status to the matching `DDSMonitor` event. Each call reports the change since the previous one |
| `GetDiscoveredParticipantData(ParticipantName)` | Publishes one `discoveredParticipantDataEvent` per discovered remote participant (`""` for all) |
| `TakeDiscoverySnapshot(FileName)` | Writes RTI's discovery report for this participant to a file (`""` for a numbered default file next to the QoS file) |
| `IgnoreEntity(EntityName, Kind)` | Ignores a remote participant, topic, publication or subscription. **Irreversible** until the measurement stops |
| `DisposeInstance(WriterName, KeyFieldName, KeyValue)` / `UnregisterInstance(…)` | Disposes or unregisters one keyed instance this writer has written. Name every key member, `;`-separated. Dispose first, then unregister |
| `DisconnectEntity(EntityName, Kind)` / `ConnectEntity(EntityName, Kind)` | Closes or recreates the writer or reader of one member (`MEMBER`), or every member of a Publisher or Subscriber (`PUBLISHER` / `SUBSCRIBER`; `"Default"` names the default group). The participant itself stays alive |

- The name parameters are the vCDL member names of the same participant, or the `DDS::Publisher::EntityName` / `DDS::Subscriber::EntityName` for the group kinds.
- Every method returns as soon as the binding has accepted the call. Failures, for example an unknown member name, are reported afterwards as binding messages, so keep the logging above switched on.
- `DDS::Writer::CreateOnConnect=false` (and the `Reader`, `Publisher` and `Subscriber` variants) starts the member's entity closed, as if `DisconnectEntity` had been called before the connect; `ConnectEntity` brings it up.
- A reconnected entity is a new DDS endpoint: it starts with the configured QoS and an empty writer history, and remote peers match it anew.
- A participant with these methods cannot be used as `reverse<>`.

## Runtime control from CAPL

DDS DOs use the normal distributed-object API. For syntax, see `canoe-capl-coding` (vCDL object access and methods).

```capl
on value_update Vehicle::dashboard.wheelSpeed
{
  write("wheel %d: %f km/h", $Vehicle::dashboard.wheelSpeed.wheelId, $Vehicle::dashboard.wheelSpeed.speedKmh);
}

on value_update DDS::DDSMonitor.requestedIncompatibleQoSEvent
{
  write("incompatible QoS on %s: %s",
        $DDS::DDSMonitor.requestedIncompatibleQoSEvent.DDS_Info.topicName,
        $DDS::DDSMonitor.requestedIncompatibleQoSEvent.IncompatibleQoS);
}

void dropWheelSpeedWriter()
{
  Vehicle::wheelEcu.DisconnectEntity.CallAsync("wheelSpeed", _DDS::ConnectionEntityKind::MEMBER);
}

void unplugWheelEcu()
{
  if (Vehicle::wheelEcu.IsConnected())
  {
    Vehicle::wheelEcu.Disconnect();
  }
}
```

- `Disconnect()` takes the whole participant off the bus and `Connect()` brings it back; `IsConnected()` tells you the current state. Use `DisconnectEntity` instead to drop a single writer or reader while the participant stays visible, for example to test exclusive-ownership failover.
- `[AutoConnect=false]` on a DO instance starts it disconnected, until CAPL calls `Connect()`.
- Use `on value_update` to see every received sample. `on value_change` skips repeated identical values.
- Put the attributes that must differ for an instance you disconnect, such as `OwnershipStrength`, on that DO instance rather than on the interface.

## Common binding messages

| Message (excerpt) | Meaning |
|---|---|
| "DDS Binding uses the send/receive pattern. The selected CommunicationPattern is not supported" | `CommunicationPattern=SendReceive` is missing |
| "Domain ID is not set." / "Invalid domain id. Valid range is [0, 232]" | Set `DDS::Domain::ID` to a value from 0 to 232 |
| "doesn't support simple values, but only complex ones" | The member type is a scalar, so wrap it in a struct |
| "Only structs or unions are supported as start type" | Same cause, at the type level |
| "It is not possible to register multiple types for the same topic on the same domain" | Two vCDL types share one topic. Unify them, or use `Topic::Typename` |
| "QoS was set using QoS Profiles AND vCDL attributes" | Profile and inline QoS are both set on one entity |
| "QoS Profile was specified but no relating QoS XML File" | `QoSLibraryAndProfileName` is set without `Settings::QoSFilePath` |
| "USER_QOS_PROFILES is loaded automatically, please use a different name" | Rename the QoS file |
| "KEEP_LAST_Depth cannot be less than 1" | Set the depth to 1 or more |
| "Node or Network Attribute is missing" | Only one of `IPConfig::Node` and `IPConfig::Network` is set |
| "Matching Node was not found for the given Network" | The node or network name does not exist in the simulation setup, or the node is not attached to that network |
| "Attribute NetworkInterface can not be set when working with Node and Network." | `NetworkInterface` combined with `IPConfig::Node`/`Network` |
| "Missing IPv6 initial peers or multicast addresses" | An IPv6 node needs explicit discovery peers |
| "Invalid DataRepresentation QoS! With Optionals XCDR2 has to be used!" | An `[Optional]` member needs XCDR2 |
| "Key and Optional cannot both be set" / "Key cannot be set for Arrays/Sequences" | Invalid key placement |
| "By convention, all enums are mapped to int32." | Warning only: declare the enum as `: int32` |
