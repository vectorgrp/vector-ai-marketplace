---
type: Configuration Rules
title: Analysis and Infrastructure Ports
---

- A port of a device serves either the Ethernet network, as an analysis port in `ports` of a segment, or one infrastructure function in `device-properties`:
  - `host-connection`: the Ethernet host port, or on a device with an infrastructure switch every port in `infrastructure-switch-port-numbers`, by default only the Ethernet host port. `disable-ethernet-host: true` frees them on a device that can switch its Ethernet host connection off, but not while the device has a `cmp` block.
  - `raw-mirror-port-numbers`, `advanced-mirror.port-number` and `cmp.output-port-number`.
  - `usb-adapter`: the USB adapter port fixed by the device, which no key names.
- Validate does not check that a port serves one function only. Deploy refuses the device with `Must not use the same port as an infrastructure port and an ethernet network port simultaneously` in two cases:
  - A port is an analysis port and an infrastructure port at once: one of the two has to give it up.
  - A port carries two of raw mirror, advanced mirror, CMP output and USB adapter, even without an analysis port on it.
- A `port-number` stands in `ports` at most once per device, across all networks and segments: Deploy refuses a second entry with `Duplicate Ethernet analysis ports configured`, Validate does not.
