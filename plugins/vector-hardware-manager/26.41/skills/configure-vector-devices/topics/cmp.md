---
type: Configuration Rules
title: CMP
---

- `can-`, `lin-`, `uart-` and `daio-channels` list the channels CMP captures and belong to `cmp`: switching CMP off removes them too, else Deploy sets them active with nothing capturing them.
- On a device or driver version without CMP, Validate reports nothing about `cmp`, and Deploy refuses the device with several messages at once, among them `Device does not support CMP`, `Must not use multiple CMP ports`, `Does not support the configured number of CMP streams` and `Frame size too high.`; they go away only without `cmp`.
- The Validate warnings `Moved CMP output port to <n>.` and `Adjusted CMP frame size to <n> byte.` name a value the device takes but change nothing in the file, and Deploy sends the file as written: it refuses a `frame-size` above the device's largest with `Frame size too high.` and does not check whether `output-port-number` is a CMP port of the device.
- `frame-size` takes `byte1518`, `byte4056` or `byte8234`. Validate reads a plain number such as `4056` as a size the device lacks and warns with the device's smallest size, e.g. `Adjusted CMP frame size to 1518 byte.`
- Neither Validate nor Deploy checks `transport-mode` or the ports in `interface-id-mappings-ethernet` against the device.
- CMP skips without a message an entry of `can-`, `lin-` or `daio-channels` whose channel number has another bus, or whose bus the device does not capture with its driver version; the entry is missing when the configuration is read again.
- With no channel left to capture and no entry in `interface-id-mappings-ethernet`, Deploy refuses the device with `Must configure ethernet network ports or use CMP with a channel to set CMP`.
- An entry in `interface-id-mappings` or `interface-id-mappings-daio` only sets the ids of a channel listed in `can-`, `lin-`, `uart-` or `daio-channels`. Deploy refuses two equal CMP interface ids with `CMP interface IDs must be unique across all channels and ports.`, the defaults included: 100 + channel number for a channel without an entry, for a DAIO channel also 200, 300, 400 and 500 + channel number. An entry in `interface-id-mappings-ethernet` has no default and collides easily, for example id 101 with a captured channel 1 without an entry.
- Deploy refuses more CMP interfaces than the device captures with `Does not support the configured number of CMP interfaces`: each entry of `interface-id-mappings-ethernet` and each captured CAN, LIN or UART channel counts one, each captured DAIO channel five.
- Deploy refuses an `output-port-number` that collides with another port:
  - beside some ports in `raw-mirror-port-numbers`: `Combination of mirror/CMP ports is not supported.`
  - as a port of `ethernet-network` as well: `Must not use the same port as an infrastructure port and an ethernet network port simultaneously`
- On the VN5650 and VN5240, `output-port-number: 16` can collide with raw mirror ports, 15 never does.
