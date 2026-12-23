# ethernet.md

Ethernet access lives in `Vector.CANoe.Runtime`. Note that `EthernetPacket` is marked **legacy** — it will not be extended. Network and port access (`EthernetNetwork`, `EthernetPort`, `EthernetAdapter`) are current API.

```csharp
using Vector.CANoe.Runtime;   // EthernetPacket, EthernetNetwork, EthernetPort, EthernetAdapter
using System.Net.NetworkInformation; // PhysicalAddress (MAC addresses)
```

**Version summary:**
- `EthernetPacket`: .NET 4.x from CANoe 7.6, .NET 8+ from CANoe 19.2
- `EthernetNetwork`, `EthernetPort`: .NET 4.x from CANoe 13.0 SP2, .NET 8+ from CANoe 19.2
- `EthernetAdapter`: .NET 4.x from CANoe 10.0, .NET 8+ from CANoe 19.2

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Create and send an Ethernet packet | `"EthernetPacket Send"` |
| Access protocol fields in a packet | `"EthernetPacket protocol field"` |
| Access TCP/UDP/IP in a packet | `"EthernetPacket TCP UDP IPv4 IPv6"` |
| Access VLAN tags | `"EthernetPacket VlanTags"` |
| Forward / tunnel a packet | `"EthernetPacket Channel HardwarePort Send"` |
| Block a packet from forwarding | `"EthernetPacket Block"` |
| Inject on a physical port | `"EthernetPacket Inject"` |
| Complete packet (checksums/lengths) | `"EthernetPacket CompletePacket"` |
| Find a network by name or channel | `"EthernetNetwork LookupNetwork GetNetwork"` |
| Port-based network access | `"EthernetNetwork HardwarePorts"` |
| Look up a port by name | `"EthernetPort LookupEthernetPort"` |
| Get link status / PHY state | `"EthernetPort GetLinkStatus GetPHYState"` |
| Get current node adapters | `"EthernetAdapter GetCurrentAdapters"` |
| Get adapter for a port | `"EthernetAdapter GetAdapter"` |
| Add/remove IP addresses | `"EthernetAdapter AddAddress RemoveAddress"` |
| IP address added/removed events | `"OnIpAddressAdded OnIpAddressRemoved"` |
| Ethernet status notification | `"OnEthernetStatus EthernetStatus"` |
| Ethernet packet error | `"OnEthernetPacketError"` |

---

## EthernetPacket Class

Represents an Ethernet frame. **Legacy** — will not be extended. Use for packet construction, forwarding, filtering, and protocol field access.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.6 · .NET 8+ from CANoe 19.2

### Constructors

| Constructor | Description |
|---|---|
| `EthernetPacket()` | Default — for internal use; avoid |
| `EthernetPacket(PhysicalAddress src, PhysicalAddress dst)` | Source and destination MAC |
| `EthernetPacket(PhysicalAddress src, PhysicalAddress dst, UInt16 ethertype)` | + Ethertype |
| `EthernetPacket(PhysicalAddress src, PhysicalAddress dst, UInt16 ethertype, Byte[] payload)` | + payload |
| `EthernetPacket(PhysicalAddress src, PhysicalAddress dst, UInt16 ethertype, UInt16 vlanId, Byte[] payload)` | + VLAN ID |
| `EthernetPacket(Byte channel, PhysicalAddress src, PhysicalAddress dst, UInt16 ethertype, UInt16 vlanId, Byte[] payload)` | + channel |

### Key Properties

| Property | Description |
|---|---|
| `Channel` | Channel number for sending |
| `HardwarePort` | The `EthernetPort` on which the packet is sent |
| `SourceAddress` | Source MAC address |
| `DestinationAddress` | Destination MAC address |
| `Ethertype` | Ethertype field |
| `VlanTags` | Access to VLAN tags collection |
| `PacketLength` | Total packet length |
| `TimeNS` | Timestamp in nanoseconds (received packets) |
| `Simulated` | Whether sent by a simulated node |
| `HasProtocolError` | Whether IP protocols contain errors (wrong checksum, wrong length, etc.) |

### Protocol Access Properties

`EthernetPacket` exposes every supported protocol as a typed property. Access is direct — no casting required:

| Property | Protocol |
|---|---|
| `packet.ETH` | Ethernet (L2) |
| `packet.IPv4` | IPv4 |
| `packet.IPv6` | IPv6 |
| `packet.TCP` | TCP |
| `packet.UDP` | UDP |
| `packet.SOMEIP` | SOME/IP |
| `packet.DoIP` | DoIP |
| `packet.ARP` | ARP |
| `packet.AVTP` | AVTP |
| `packet.PTP` | PTP |
| `packet.TLS` | TLS |
| `packet.DTLS` | DTLS |
| `packet.HTTP` | HTTP |
| `packet.ICMPv4` | ICMPv4 |
| `packet.ICMPv6` | ICMPv6 |
| `packet.RTP` | RTP |
| `packet.RTCP` | RTCP |
| `packet.NTP` | NTP |
| `packet.XCP` | XCP |
| `packet.DHCPv4` | DHCPv4 |
| `packet.DHCPv6` | DHCPv6 |
| (many more) | See CANoe help for full list |

Access a protocol field by name dynamically:
```csharp
IProtocolField field = packet.GetProtocolField("IPv4.SourceAddress");
```

Check if a protocol is present before accessing it:
```csharp
if (packet.IPv6.IsAvailable())
{
    // access IPv6 fields
}
```

### Key Methods

| Method | Description |
|---|---|
| `Send()` | Sends the packet on the bus |
| `Inject(EthernetPort)` | Transmits via a specific port — works on physical ports too (unlike `Send`) |
| `InjectFCS(value)` | Sets a specific frame checksum (for error injection) |
| `Block()` | Prevents forwarding through the current measurement setup branch |
| `CompletePacket()` | Calculates checksums and length fields for all protocols in the packet |
| `Clear()` | Clears packet data and resets length |
| `DisablePadding()` | Disables automatic padding to minimum Ethernet frame length |
| `HasVLANTag()` | Returns whether the packet has a VLAN tag |
| `RemoveVLANTag()` | Removes a VLAN tag |
| `GetProtocolErrorText()` | Returns protocol error description for invalid packets |
| `GetProtocols()` | Returns all available protocols in this packet |
| `GetRawDataCopy()` | Returns a copy of the raw packet bytes |

### Raw Byte Access

```csharp
// Access individual bytes, shorts, ints, longs of the payload
byte  b  = packet.Byte[0];
short s  = packet.Int16[2];
int   i  = packet.Int32[4];
long  l  = packet.Int64[8];
```

### Sending a Constructed Packet

Always call `CompletePacket()` before `Send()` when you have set protocol fields — this calculates checksums and length fields:

```csharp
PhysicalAddress src = PhysicalAddress.Parse("00-11-22-33-44-55");
PhysicalAddress dst = PhysicalAddress.Parse("FF-FF-FF-FF-FF-FF");
byte[] payload = new byte[] { 0x01, 0x02, 0x03 };

EthernetPacket packet = new EthernetPacket(src, dst, 0x0800, payload);
packet.CompletePacket();   // calculate checksums and lengths
packet.Channel = 1;
packet.Send();
```

### Forwarding and Tunneling

```csharp
// Forward a packet received on one port to another, stripping VLAN tag
[OnEthernetPacket(typeof(Networks.Ethernet1.HardwarePorts.ECU_1))]
public void ForwardVlan4(EthernetPacket packet)
{
    if (packet.HasVLANTag() && packet.VlanTags[packet.VlanTags.Count - 1].VlanId == 4)
    {
        packet.VlanTags.Remove(packet.VlanTags.Count - 1);
        packet.Channel      = Networks.VLAN4.Channel;
        packet.HardwarePort = Networks.VLAN4.HardwarePorts.ECU_1.Instance;
        packet.Send();
    }
}

// Tunnel all traffic through VLAN 100
[OnEthernetPacket(typeof(Networks.Ethernet1.HardwarePorts.ECU_1))]
public void Tunneling(EthernetPacket packet)
{
    if (packet.VlanTags.Count < VlanTags.MaxNumVlanTags)
    {
        packet.VlanTags[packet.VlanTags.Count].VlanId = 100;
        packet.Channel      = Networks.EthBackbone.Channel;
        packet.HardwarePort = Networks.EthBackbone.HardwarePorts.ECU_1.Instance;
        packet.Send();
    }
}
```

### Inject vs Send

- `Send()` — sends via the simulation port. Works on simulation ports only.
- `Inject(EthernetPort)` — sends via a specific port. Works on both simulation and **physical ports** (real bus mode). Use `Inject` for error injection scenarios.

---

## EthernetNetwork Class

Represents an Ethernet network in the CANoe configuration. Provides access to channel, bus type, and hardware ports.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 13.0 SP2 · .NET 8+ from CANoe 19.2

| Property | Description |
|---|---|
| `Channel` | Channel number of this network |
| `BusType` | Always `BusType.Ethernet` |
| `Name` | Name of the network |
| `HardwarePorts` | Collection of `EthernetPort` instances in this network |
| `IsPortbased` | Whether the network uses ports (switched network) |

### Accessing Ethernet Networks

```csharp
// Static access via generated namespace (preferred when name is known at compile time)
EthernetNetwork eth1 = Networks.MyEthernetNetwork.Instance;
byte channel = Networks.MyEthernetNetwork.Channel;
EthernetPort ecu1 = Networks.MyEthernetNetwork.HardwarePorts.ECU_1.Instance;

// Dynamic lookup by name
EthernetNetwork eth = Networks.EthernetNetworks.LookupNetwork("Ethernet1");
if (eth != null)
    Output.WriteLine("Channel: " + eth.Channel);

// Check if port-based
if (eth.IsPortbased)
{
    // access hardware ports
}
```

---

## EthernetPort Class

Represents an Ethernet port within a network. Used to direct packets to specific ports and to query link/PHY state.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 13.0 SP2 · .NET 8+ from CANoe 19.2

| Property/Method | Description |
|---|---|
| `PortId` | Unique internal ID (-1 = invalid) |
| `PortName` | Name of the port |
| `NetworkName` | Name of the network this port belongs to |
| `SegmentName` | Name of the segment this port is attached to |
| `PortType` | Type of the port from CANoe's viewpoint |
| `IsMeasured` | Whether this port is a measurement point |
| `GetLinkStatus()` | Returns the current Ethernet link status |
| `SetLinkStatus(status)` | Sets the link status |
| `GetPHYState()` | Gets the PHY state (physical ports in real mode only) |
| `SetPHYState(state)` | Sets the PHY state (physical ports in real mode only) |
| `LookupEthernetPort(networkName, portName)` | Static: find a port by network and port name |

```csharp
// Static access via generated namespace (preferred)
EthernetPort ecu1 = Networks.Ethernet1.HardwarePorts.ECU_1.Instance;

// Dynamic lookup by name
EthernetPort port = EthernetPort.LookupEthernetPort("Ethernet 1", "ECU 1");
if (port != null)
    Output.WriteLine("Segment: " + port.SegmentName);

// Use in port-specific packet handler
[OnEthernetPacket(typeof(Networks.Ethernet1.HardwarePorts.ECU_1))]
public void OnEthernetPacketHandler(EthernetPacket packet)
{
    // only fires for packets on this specific port
}

// Direct packet to a specific port
packet.HardwarePort = Networks.Ethernet1.HardwarePorts.ECU_1.Instance;
packet.Send();
```

---

## EthernetAdapter Class

Represents the TCP/IP stack adapter of the current node. Used to inspect and modify IP configuration.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 10.0 · .NET 8+ from CANoe 19.2

| Property/Method | Description |
|---|---|
| `Active` | Set the adapter up or down |
| `Description` | Human-readable description |
| `HardwarePort` | The `EthernetPort` of this adapter |
| `InterfaceIndex` | Interface index |
| `MacAddress` | MAC address |
| `IpNetworkAddresses` | IP network addresses (use this, not deprecated `IpAddresses`) |
| `VlanId` | VLAN ID (nullable) |
| `VlanDefaultPriority` | VLAN priority |
| `StackParameters` | Access to TCP/IP stack parameters |
| `AddAddress(IPNetworkAddress)` | Add an IP address to the adapter |
| `RemoveAddress(IPNetworkAddress)` | Remove an IP address |
| `GetCurrentAdapters()` | Static: returns all adapters of the current node |
| `GetAdapter(EthernetPort)` | Static: get adapter for a specific port |
| `GetAdapter(EthernetPort, UInt16)` | Static: get adapter for a port and VLAN ID |

```csharp
// Print IP configuration of current node
var adapters = EthernetAdapter.GetCurrentAdapters();
Output.WriteLine("Adapters: " + adapters.Count);
foreach (var adapter in adapters)
{
    Output.WriteLine("  MAC: " + adapter.MacAddress);
    Output.WriteLine("  Port: " + adapter.HardwarePort);
    foreach (var addr in adapter.IpNetworkAddresses)
        Output.WriteLine("  IP: " + addr);
}

// Get adapter for a specific port
EthernetAdapter adapter = EthernetAdapter.GetAdapter(
    Networks.Ethernet1.HardwarePorts.ECU_1.Instance);

// Add an IP address
adapter.AddAddress(new IPNetworkAddress(...));
```

---

## Diagnostics Class (TFS)

`Diagnostics` is in `Vector.CANoe.TFS`, not `Vector.CANoe.Runtime`. See `references/diagnostics.md`.

---

## Cross-Cutting Rules

### `EthernetPacket` is legacy
`EthernetPacket` will not be extended. For new Ethernet simulation, prefer the higher-level SOME/IP and service-oriented APIs where possible. Use `EthernetPacket` for low-level frame access, protocol field inspection, and forwarding/filtering scenarios.

### Always call `CompletePacket()` before sending a constructed packet
When you set protocol fields (IP addresses, ports, payload), `CompletePacket()` recalculates all checksums and length fields. Sending without it produces packets with incorrect checksums.

### `Send()` vs `Inject()`
- `Send()` works on simulation ports only.
- `Inject(EthernetPort)` works on both simulation and physical ports. Use for error injection on real hardware.

### `HardwarePort` and `Channel` must both be set for port-based networks
When redirecting a packet to a specific port, set both `packet.Channel` and `packet.HardwarePort`. Setting only `Channel` may route to the wrong port on a switched network.

### `EthernetPort` and `EthernetNetwork` require CANoe 13.0 SP2+
Port-based access is not available in earlier versions. Check your target CANoe version.

### `IpNetworkAddresses` vs `IpAddresses`
`EthernetAdapter.IpAddresses` is marked obsolete. Always use `IpNetworkAddresses`.

### `IsPortbased` before accessing `HardwarePorts`
Check `EthernetNetwork.IsPortbased` before accessing `HardwarePorts`. Non-port-based networks do not have hardware ports.

---

## Version Traps

### `EthernetPacket` (.NET 8+) from CANoe 19.2, not 19.0
`EthernetPacket` on .NET 8+ requires CANoe 19.2, not 19.0. Same for `EthernetNetwork`, `EthernetPort`, `EthernetAdapter`. Do not assume these are available on the base .NET 8+ CANoe 19.0 release.

### `PHY` state methods affect physical ports only
`GetPHYState()` and `SetPHYState()` only have effect on physical ports in real bus mode. They have no effect on simulation ports.

---

## Common Mistakes

**1. Sending without calling `CompletePacket()`**
Checksums and length fields are wrong. The receiving side will likely reject the packet.

**2. Using `Send()` on a physical port**
`Send()` works on simulation ports only. Use `Inject(EthernetPort)` for physical ports.

**3. Setting only `Channel` for port-based networks**
On switched networks, both `Channel` and `HardwarePort` must be set to route correctly.

**4. Using `IpAddresses` instead of `IpNetworkAddresses`**
`IpAddresses` is deprecated. Use `IpNetworkAddresses`.

**5. Accessing `HardwarePorts` on a non-port-based network**
Check `IsPortbased` first. Non-port-based networks do not have hardware ports.

**6. Not checking `IsAvailable()` before accessing a protocol**
Accessing a protocol property on a packet that does not contain that protocol can throw. Check `packet.IPv6.IsAvailable()` before accessing IPv6 fields.

**7. Assuming `EthernetPort` / `EthernetNetwork` are available before CANoe 13.0 SP2**
These classes are not available in earlier versions. `EthernetPacket` (legacy frame access) is available from CANoe 7.6.
