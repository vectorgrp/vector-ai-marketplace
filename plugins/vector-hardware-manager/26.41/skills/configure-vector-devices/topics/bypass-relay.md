---
type: Configuration Rules
title: Bypass Relay and Link Transparency
---

- A Bypass Relay closes only on a segment whose `ports` are exactly the two ports of one relay pair, plus at most one logger port. Which ports have a relay and which two form a pair, `current.yaml` does not show.
- Deploy checks every segment with `enable-bypass-when-powered` or `enable-bypass-when-unpowered: true` and refuses the device with the first problem it finds:
  - `Device does not support closing bypass relays.`: no port of the device has a relay, also on a VN5650 or VN5240 whose modules have none.
  - `Invalid port capability combination for closing bypass relay.`: the `ports` of the segment are not two relay ports plus at most one logger port.
  - `Closing bypass not possible: Ports <a> and <b> are not physically wired.`: the two relay ports belong to different pairs. `<a>` and `<b>` are the labels of their connectors on the device, not port names; which ports form a pair, only the user can tell.
- Link Transparency needs a `link` segment with exactly two `ports` and cannot be combined with `enable-bypass-when-powered: true`. Deploy refuses any `link` with more than two `ports` with `Link segment: Number of physical ports > 2`, but neither Validate nor Deploy refuses Link Transparency on a link with one port or with `enable-bypass-when-powered: true`. Deploy drops `link-transparency` from any other segment type without a message.
- Devices: only the VN5650 and VN5240 with driver version 20.30 or later have Bypass Relays, and only on ports of modules with relays; their logger ports are `port-number` 13 to 16, from driver version 25.10.
