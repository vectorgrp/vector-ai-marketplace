---
type: Configuration Rules
title: Port Modes
---

- `mode` sets speed, auto negotiation and the leader/follower role of a port at once; there are no separate keys for them.
  - BASE-T1: `ieee-<speed>-leader` and `ieee-<speed>-follower`; `ieee-100-auto-detect` on a 100BASE-T1 transceiver and `ieee-100-1000-auto-detect` on a 1000BASE-T1 transceiver detect the role, the latter also the speed.
  - BASE-T at an RJ45 socket: `auto-negotiation` for every speed, `auto-negotiation-<speed>` for one speed, `no-negotiation-10` and `no-negotiation-100` without negotiation.
- Only Validate checks `mode` against the port, with the warning `Changed PHY mode of port '<name>' from '<old>' to '<new>' because it is not supported on this port.`; Deploy has no such check, and looks at the speeds of a `mode` only for TC10 forwarding and on a low latency link. The warning names modes differently, e.g. `BroadRReach1GMaster` for `ieee-1000-leader`, and `<new>` is a mode the port supports, not necessarily the closest one.
- Deploy refuses the device with `88Q2112 Rev.A0 requires compatibility mode.` if a port on a Marvell 88Q2112 Rev.A0 transceiver lacks `marvel88-q2112-legacy-mode: true`, the key of that compatibility mode. The message names no port, and `current.yaml` does not show the transceiver revision.
- Devices: On the VN5610 and VN5610A, `mode` also selects the connector of a port: the `auto-negotiation` and `no-negotiation` modes the RJ45 socket, the BASE-T1 modes the D-Sub. The 88Q2112 Rev.A0 sits in ETHmodule 88Q2112 modules of the VN5640 with a hardware revision below 10.
