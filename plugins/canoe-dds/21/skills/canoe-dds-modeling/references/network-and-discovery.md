# Network and discovery

The binding sends DDS traffic in one of two mutually exclusive ways. Most "nothing arrives" reports come from a setting that is valid in one mode and meaningless in the other.

| | Simulated CANoe network | Real network |
|---|---|---|
| Select with | `[DDS::IPConfig::Node="<node>"]` **and** `[DDS::IPConfig::Network="<network>"]`, optionally `[DDS::IPConfig::VLAN_ID=n]` | `[DDS::Domain::NetworkInterface="<NIC name or IP>"]`, or nothing |
| Traffic goes | Into CANoe's simulated Ethernet network, from that node's TCP/IP stack | Out of a NIC of the host PC (RTI UDPv4/UDPv6/shared memory) |
| Use when | CANoe simulates ECUs on an Ethernet network in the simulation setup, or a VN Ethernet interface connects that network to real hardware | CANoe talks to DDS applications on the host or the office or lab LAN |

## Simulated network (`IPConfig`)

- `Node` and `Network` must name a node and an Ethernet network that exist in the simulation setup, and that node must have an IP address on that network. Check them with the CANoe MCP or `canoe-simulation-setup` before validating.
- Setting only one of the two is an error ("Node or Network Attribute is missing").
- `VLAN_ID`: if unset, the node's address comes from interface index 1; if set to n, it comes from interface index 1 + n. A VLAN that the node does not have is an error.
- Set these attributes on the interface when all instances sit on the same node. Set them on each DO instance when different instances represent different ECUs.
- In this mode, loopback (`127.0.0.*`) and shared-memory peers do not apply, and `DDS::Settings::RTKCreateDestroy=RTK` is ignored with a warning.
- An **IPv6** node needs explicit peers and multicast addresses (`DDS::DomainParticipant::Discovery_peers`, `Discovery_multicastReceiveAddresses`). The defaults are IPv4-only, and the binding reports "Missing IPv6 initial peers or multicast addresses".

## Real network (`NetworkInterface`)

- Give either the adapter name or its IP address. On a multi-homed PC, always set it; otherwise RTI may discover on one NIC and send data on another.
- **Never combine it with `IPConfig::Node`/`Network`**, which is an error.
- A DomainParticipant QoS profile makes the binding **ignore** `NetworkInterface` (with a warning). In that case, restrict the interfaces inside the profile instead.
- `NetworkInterface` takes precedence over `DDS::DomainParticipant::Transport_allowInterfacesList` (with a warning).

## Discovery attributes (participant scope)

| Attribute | Use |
|---|---|
| `DDS::DomainParticipant::Discovery_peers` | Semicolon-separated initial peers, for example `"192.168.1.1;builtin.udpv4://239.255.0.1"`. Needed when multicast is blocked |
| `Discovery_acceptUnknownPeers` | Allow participants that are not in the peer list |
| `Discovery_multicastReceiveAddresses` | Multicast groups used for discovery |
| `TransportBuiltin_udpv4` / `_udpv6` / `_shmem` | Enable or disable transports. Disabling the one actually in use silences everything |
| `Transport_allowInterfacesList` / `Transport_denyInterfacesList` | Restrict NICs (real network mode) |
| `Transport_multicastTtl` | Raise it above 1 when discovery has to cross a router |
| `Transport_messageSizeMax`, `Transport_sendSocketBufferSize`, `Transport_recvSocketBufferSize` | Large samples or bursts |
| `WireProtocol_participantId` | Fix the participant index when ports collide |
| `Property_entries` | Raw RTI properties. A typed `Transport_*` attribute for the same key wins |

## Domain

- `DDS::Domain::ID` is mandatory. The default `-38` is invalid on purpose.
- Readers and writers match only within the same domain ID. Check the ID of the real system first.

## Common mistakes

- Assuming that the node and network are wired only in the Communication Setup. For DDS, they are vCDL attributes.
- Setting `NetworkInterface` on a configuration that simulates the ECUs on a CANoe Ethernet network.
- Testing with RTI Admin Console on the PC's NIC while CANoe runs in simulated-network mode. They are on different networks, so the Admin Console tells you nothing about what CANoe can see.
