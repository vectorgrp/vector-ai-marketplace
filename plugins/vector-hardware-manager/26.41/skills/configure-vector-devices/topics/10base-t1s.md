---
type: Configuration Rules
title: 10BASE-T1S and PLCA
---

- A port with `mode: ten-base-t1s` sends on the bus only with `t1-s.enable-plca: true`. Without it, also without any `t1-s`, the port only listens (capture only). Capture only is supported only on a `multidrop` segment or a `link` with one port, and only while the segment has no `virtual-ports`; Deploy checks none of this.
- The ports with `enable-plca: true` in one entry of `networks`, across all its segments, need the same `node-count` and the same `transmit-opportunity`, a `node-id` of their own that is smaller than `node-count`, and a `node-count` of at least their number; ports in capture only do not count. Deploy refuses a device that breaks one of these, Validate does not check them.
  - Two such ports that keep the default `node-id: 1` collide: `10BASE-T1S node id must be unique per network`.
- A `multidrop` segment holds exactly one entry in `ports`, with `mode: ten-base-t1s`; a second 10BASE-T1S port needs a `multidrop` segment of its own.
- Deploy does not check whether the device supports multidrop or the port supports 10BASE-T1S, and writes both as they are; only Validate warns, with `Removed Multidrop segment '<segment>' from network '<network>' because the device does not support this segment type.` or `Changed PHY mode of port '<port>' from 'TenBaseT1S' to '<mode>' because it is not supported on this port.`
  - On a device without multidrop, Deploy refuses a `multidrop` segment with `virtual-ports`: `Virtual port count on multidrop segment must not exceed 0 (device specific)`.
