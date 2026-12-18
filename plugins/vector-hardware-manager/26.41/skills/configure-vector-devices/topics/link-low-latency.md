---
type: Configuration Rules
title: Link Low Latency
---

- With `enable-link-low-latency: true`, every port of the `link` segment needs a transceiver with PHY TAP, also on a link with one port. Otherwise Deploy refuses the device with `All ports on a low latency link (TAP) must support low latency`, which names no port; the `/Channels` entry of each port shows whether it has PHY TAP.
- On a link with two ports, both need the same predetermined speed. Deploy refuses the device with `Port on low latency link must have a predetermined speed` for a `mode` with several speeds, such as `ieee-100-1000-auto-detect` or plain `auto-negotiation`, and with `Ports on low latency links must have identical speeds` for two different speeds.
- A `mode` with one speed is predetermined: a fixed speed such as `ieee-100-leader`, or an auto mode with one speed such as `auto-negotiation-100`. Which speed, and for `-leader` or `-follower` which role, the ECU on each port needs, only the user knows.
- Validate checks none of these rules. Deploy checks every low latency link of each device it writes, also links the request did not touch, and its messages name neither link nor port.
