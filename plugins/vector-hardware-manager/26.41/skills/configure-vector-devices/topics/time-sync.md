---
type: Configuration Rules
title: Time Sync
---

- A `receive` the user names, e.g. "via PTP" for `ptp`, wins, on a device connected via USB too. Validate does not report a `receive` the device cannot do, and Deploy refuses only PTP without a PTP port (e.g. `ptp` on a VN1610, which has no Ethernet port): then tell the user and offer the `receive` for its connection by the Time Sync rules of SKILL.md.
- When a USB device switches from `software-sync` to `ptp`, the PC keeps its own time: leave `provide-software-sync` and `host-time-sync` as they are.
- "Hardware sync" is `receive: hardware-sync` over the Vector sync line, not PTP.
- A VX device takes only `receive: local` or `ptp`, and `provide-ptp: true`: for another `receive`, tell the user what the device can take and write no `deploy.yaml` for it. A VX device's entry under `devices` has no `additional-info`.
- Asked to add a device to the time sync, change that device, plus what the cases under Time Sync in SKILL.md allow. Leave what already fits and report the chain, e.g. VN5650 → PTP → PC → Software Sync → VN1610.
- `host-time-sync` is the time sync of the host device itself, and its `receive` takes effect only on a Vector device as host (`host-device-type`), e.g. `receive: gnss` for its own GNSS receiver.
- Deploy refuses these pairs on one device, also when one of the two comes unchanged from `current.yaml`:
  - `receive: software-sync` with `provide-ptp: true`: `Must not provide PTP when receiving software sync`
  - `receive: software-sync` with `provide-hardware-sync: true`: `Must not provide hardware sync when receiving software sync`
  - `receive: hardware-sync` with `provide-ptp: true`: `Must not provide PTP when receiving hardware sync`
  - `receive: software-sync-legacy` with a clock in `autosar-clocks` or `gptp-clocks` that has a `receiving-port` or `transmitting-ports`: `Must not use Software Sync Legacy and Ethernet Network Clocks.`; such clocks go with `software-sync`, or with `ptp` on a device connected via Ethernet.
- Deploy ignores without a message a `provide-*` for the protocol the device receives: `provide-ptp` with `receive: ptp`, `ptp-bmca` or `gptp`, `provide-software-sync` with `receive: software-sync` or `software-sync-legacy`, and `provide-hardware-sync` with `receive: hardware-sync`. `provide-internal-sync: true`, in turn, overrides `receive: internal-sync`.
- `receive: ptp`, `ptp-bmca` or `gptp`, and `provide-ptp: true`, need a PTP port: the Ethernet host port, also on a device connected via USB, which `host-connection.disable-ethernet-host: true` can switch off, or the port of `usb-adapter`. The device database shows them as `hostPorts.supportsEthernetHost` and `supportsUsbAdapter`. Without one, Deploy refuses the device with `Must have IEEE1588 port configuration with IEEE1588 clockMode active`.
- Apart from PTP without a PTP port, Deploy checks no `receive` and no `provide-*` against what the device can do.
- On a device without Time Sync, Deploy refuses the device with `Time Sync configuration must not be null.`, also when the file has no time sync key.
- Deploy drops without a message a clock in `autosar-clocks` or `gptp-clocks` that has neither `receiving-port` nor `transmitting-ports`.
- On a PC host (no `host-device-type`), Validate and Deploy ignore `receive`, `pps-duty-cycle` and `pps-frequency` in `host-time-sync` without a message: the PC takes only `enable-receive-ptp`, `disable-software-sync-legacy` and `ptp-receive-filter`.
