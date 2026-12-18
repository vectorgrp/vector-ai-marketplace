---
type: Configuration Rules
title: Temperature Monitor and Standby
---

- Deploy keeps `shutdown-temperature` within 10 °C of the device's default shutdown temperature and moves a value outside to the nearest limit without a message; reading the configuration again shows the value the device got.
- Without `standby-timeout`, a `standby-source` other than `none` turns the device off 15 seconds after its signal is missing.
- `Host timeout = 0 with adminMode = true`: the device has `standby-timeout: 0` and a `standby-source` other than `none`.
- Validate does not report a `standby-source` the device does not support, and Deploy sends it to the device unchecked. `current.yaml` looks the same for a device without standby as for one with standby off.
- Devices: the default shutdown temperature is 80 °C on the VN5611, VN5612 and VN5614, 88 °C on the VN1641, VN1670, VN5620 and VN5620A, 92 °C on the VN5430, 95 °C on the VN5601 and VN5601A, and 96 °C on the VN5240, VN5631, VN5632 and VN5650. The other devices have no temperature shutdown, and Deploy accepts `shutdown-temperature` and `disable-temperature-shutdown` for them without a message. Standby takes `terminal15`, `usb` or `ethernet` on the VN1670, `terminal15` or `usb` on the VN5650 and only `terminal15` on the VN5240; the other devices have no standby.
