---
type: Configuration Rules
title: UART Channels
---

- `uart-channels` sits in `device-properties` next to `cmp` and lists only the UART channels CMP captures.
- `transmission-standard` has to match the transceiver on the channel, which the channel's `/Channels` entry names:
  - A UART over CAN transceiver takes only `uart-over-can`, with a `bitrate` of at least 25000.
  - Any other transceiver takes every value except `uart-over-can`, with a `bitrate` of 50 to 16000000.
- Validate checks only the `bitrate` range of 50 to 16000000. Deploy checks every entry of `uart-channels` in each device it writes, also entries the request did not touch, and names the channel:
  - `Channel <n>: A UART over CAN transceiver only supports UART over CAN.`: the entry with `channel-number: <n>` takes `transmission-standard: uart-over-can` and keeps its `bitrate`, raised to 25000 only if it is lower.
  - `Channel <n>: UART over CAN is only supported by a UART over CAN transceiver.`: the entry takes one of the other values; which one the transceiver needs, only the user knows.
- Deploy drops an entry for a channel without UART without a message: the device result succeeds, and the entry is missing when the configuration is read again.
- Devices: UART settings take effect only on a device with `uart` in `cmp.busTypes`. Any other device drops all of them without a message.
