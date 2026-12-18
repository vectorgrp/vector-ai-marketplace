---
type: Configuration Rules
title: Filter Rules
---

- A filter rule `name` has at most 11 characters, which neither the schema nor Validate checks; Deploy refuses a longer one with `Filter name length must not exceed 11 characters`.
- Deploy limits the number of filter rules, and neither message names the limit:
  - `Number of filter rules exceeded`: the device has more rules than 16 times the number of ports it can use as analysis ports.
  - `Number of filter rules for Ethernet analysis port exceeded`: more rules list one port in `port-numbers` than the device allows per port; a rule with an empty `port-numbers` counts for no port.
- Deploy changes the port lists of a rule without a message:
  - An entry of `port-numbers` that is in no `ports` of the device is dropped; a rule left with none lists every port when the configuration is read again.
  - `infrastructure-port-numbers` and `filter-default-drop-port-numbers` keep only ports that `device-properties` uses as Ethernet host port, raw mirror, advanced mirror, CMP output or USB adapter, and `null` for the USB connection to the PC. Any other entry is dropped, e.g. a port of `infrastructure-switch-port-numbers` other than the Ethernet host port, and Validate does not warn about it; a rule left without infrastructure port has an empty `infrastructure-port-numbers` when read again, which stands for every infrastructure port.
- An IP address and its mask (`source-ip` and `source-ip-mask`, `destination-ip` and `destination-ip-mask`) have the same IP version; Deploy refuses an IPv4 address with an IPv6 mask, or the reverse, with `Filter mask length must match value length`.
- Devices: Every device with filter rules allows 16 per analysis port. The VN5611, VN5612 and VN5614 have no filter rules: Deploy refuses a rule with `port-numbers` there with `Number of filter rules for Ethernet analysis port exceeded`.
