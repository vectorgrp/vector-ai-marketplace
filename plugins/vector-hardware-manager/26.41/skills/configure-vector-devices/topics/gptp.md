---
type: Configuration Rules
title: gPTP Clocks
---

- An AUTOSAR clock with `crc-mode: validated` or `optional` on its `receiving-port`, or with `enable-crc-secure: true` on one of its `transmitting-ports`, needs a `data-id-list` of exactly 16 bytes; otherwise Deploy refuses the device with `Enabled, Validated or Optional CRC must have valid Data Id List.`
  - The 16 bytes have to match the time base on the network, so only the user can name them; `crc-mode: ignored` or `not-validated` and `enable-crc-secure: false` need no `data-id-list`.
- `data-id-list` holds the 16 bytes as 32 hex digits without separators, e.g. `0123456789ABCDEF0123456789ABCDEF`. The `pattern` the schema shows for it does not apply: neither Validate nor Deploy checks it, and the value may start with a digit.
- `Ports on gPTP clocks must not be on TAPs.`: a port of a clock lies in a segment with `type: link`, two `ports` and no `virtual-ports`.
- Deploy drops `transmitting-ports-user-data` without a message unless a transmitting port of its clock has `enable-user-data-sub-tlv: true`.
- Whether a port carries gPTP depends on its transceiver and shows in the port's `/Channels` entry; Deploy refuses a clock on a port without gPTP with `Must only have clocks with gPTP capable ports`.
