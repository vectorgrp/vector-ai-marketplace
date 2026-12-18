---
name: configure-vector-devices
description: 'Read and change the settings of the Vector devices (VN, VX, VT, ...) connected to this PC. Also isolates the Windows network adapter of an XL NIC. Assigns device channels to the Application Channels of applications such as CANoe, CANalyzer or CANape. Tells which devices are connected and how they are set up. Not for product questions such as which device models support a bus or feature.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Configure Vector Devices

- Vector Hardware Service `<base>` is at `http://localhost:24970` unless the user names another address.
  - No connection to `<base>`: ask the user to install https://vector.com/latest_driver.
- A 404 on a `/v5/` path: read `curl -si <base>/v2/NetworkDevices/Scan` whole; without 5.0 in its header `api-supported-versions` the service has another REST API version.
  - Unless the request already says to try, ask before any further request whether to install the newest driver, naming https://vector.com/latest_driver, or to try the highest version the service has; when trying, use it instead of v5 and report what failed.
- Work in the current folder
- Read and search files only with your file and search tools, never with a script.
- Download each file in a call of its own, with `curl -o` or `Invoke-WebRequest -OutFile`: one URL, nothing before or after it, e.g. no `cd … &&`, no `; $LASTEXITCODE`.

# Read the Configuration

- `GET <base>/v5/HardwareConfiguration?scanNetwork=false` into `current.yaml`, also for a question only.
  - 503 "No network state yet": get `current.yaml` once more with `scanNetwork=true`.
  - 404 under the version tried: that version cannot read the configuration; deploy a given file without it, through Validate and Deploy of that version.

# Check the Request

- Is a named device missing in `current.yaml`, or is a named channel under another bus (e.g. under `lin-channels` when CAN or CAN FD is asked for; the bus comes with the channel's hardware, a configuration cannot change it)? Then list every device with type and serial number or say which bus the channel is on, ask, and write no `deploy.yaml`.
- A named device missing from `current.yaml` that connects via Ethernet may only lack its network connection: if the skill `connect-vector-network-devices` is available, connect the device with it before you ask.
- Is a named device type in `current.yaml` more than once, and does the request not say which one, e.g. by serial number? Then list those devices with serial number, ask which one, and write no `deploy.yaml`, also when an application already uses one of them.
- If the request changes nothing in `current.yaml`, say so and write no `deploy.yaml`.

# Write `deploy.yaml`

- Write `deploy.yaml` with your file tool, not with a script.
- It contains each changed device entry and each changed top-level section (e.g. `app-channels`), copied complete from `current.yaml` with the change.
- On a PC host the cases under Time Sync can add a device on `local` the request does not name: check them before you write it.
- A device entry keeps its `additional-info` too: it names the modules that decide which port modes are allowed.
- The Virtual CAN Bus has no settings of its own and never gets a `configuration`; only its channels take Application Channels.
- A list section such as `internal-devices` or the channel mappings in `app-channels` goes with all its items, the unchanged ones too.
- Does `current.yaml` have `host-device-type`? Then also copy `host-device-type`, `host-time-sync` and `internal-devices`, with the change where the request asks for one. Leave out the unchanged entries under `devices`.
- Leave out every other unchanged top-level section, on a PC host `host-time-sync` too: what is left out stays as it is. Inside a device entry leave nothing out: a deploy replaces the whole device.
- Allowed values and limits: `GET <base>/v5/HardwareConfiguration/Schema` into `schema.json`, search it with your search tool for the property name (e.g. `frame-size`), then read the lines below the hit with your file tool. If the name occurs more than once, search instead for the section that holds the property in `current.yaml`, written as `"cmp": {`, and read below that hit down to the property. It is indented JSON: no script needed.

# Validate and Deploy

- Deployment is an integral part of configuration and needs no approval, even when it overwrites a setting.
- `POST <base>/v5/HardwareConfiguration/Validate` `deploy.yaml` as multipart form field `file` (`curl -F file=@deploy.yaml`) and read the whole response.
  - Validate checks only the file, not the attached devices, so Deploy can still refuse a device.
  - A Validate warning that changes a value the user asked for means the device cannot take it: ask the user before you deploy, and name the value the warning offers.
  - If validate succeeds with a warning that changes a setting the user did not ask for, compare `deploy.yaml` with `current.yaml` using your file tool and copy what is missing; if the warning stays, ask before you deploy.
- Then `POST <base>/v5/HardwareConfiguration/Deploy` the same way and read the whole response.
  - Deploy answers 200 even when it deployed nothing.
  - A device result `… already up to date` for a device whose entry changes something means the device does not take that change: tell the user, never report it as done.
- A device result with `succeeded: false` names in `messages` why the device was refused: fix `deploy.yaml` without asking, also in settings the user did not name, validate and deploy again until every device succeeds, and report what you changed for it.
- If validate or deploy fails and the only fix changes or drops something the user asked for, ask what to do. Otherwise fix `deploy.yaml` and validate again.
- Stop and report when a deploy says a device is not available, or refuses with the same message again after your fix.

# Answer

- Name a device with type and serial number. Report the result per device.
- Name every value the deploy overwrote as old → new, an Application Channel too, e.g. `CANoe CAN 3: VN1630 (serial 512) channel 2 → VN1610 (serial 870) channel 1`.

# Time Sync

- The rules for a time sync, for each device and key the request does not name:
  - One time source serves all devices: the device with `provide-ptp: true`, which itself takes `receive: local`, or `gnss` from its own GNSS receiver.
  - A device with `additional-info.connection-type: ethernet` takes `receive: ptp`; one with `usb` takes `receive: software-sync` from the PC.
  - With a device connected via Ethernet, the PC passes the time on to the USB devices, and `host-time-sync` takes `disable-software-sync-legacy: true`. The PC gets the time from a USB device with `usb-adapter` under `device-properties`, which takes `receive: ptp` and `provide-software-sync: true` instead; only without one, `host-time-sync` takes `enable-receive-ptp: true`.
  - A device without `infrastructure-time-sync` in `current.yaml` has no time sync and stays out of it.
- With every deploy to a PC host (no `host-device-type`), except for a YAML file the user gives, take besides the request the first of these cases that fits, and report its changes apart from the request, old → new:
  1. Asked to set up time sync (not to add one device), or every device still on `local`: build all of it by the rules in the same `deploy.yaml`, with `provide-ptp: true` on the first device with `connection-type: ethernet` if no device has it yet.
  2. A Vector device has `provide-ptp: true`: in the same `deploy.yaml`, give each other device on `local` its `receive`, and add the keys the rules ask for that `host-time-sync` lacks.
  3. No Vector device has `provide-ptp: true`: change no time sync beyond the request, not even a device on `local`, as devices on `ptp` may get PTP from outside the Vector devices. End the answer by saying that no Vector device is the time source, and offer to rebuild the time sync by the rules.
- Leave anything else that does not fit the rules as it is, e.g. another `receive` or a USB adapter without `provide-software-sync`; say at the end what does not fit and offer to rebuild the time sync by the rules.

# Topic Pages

Read the page of a topic as soon as the request or a change you plan touches one of its keys, before you answer or write `deploy.yaml`, and when Deploy refuses a device with a message on that topic.
Before you write such a `deploy.yaml`, also get from the device database what each device with such a key can do, except for `app-channels`, `can-` and `lin-channels`:

- `GET <base>/v5/DeviceDatabase/DeviceTypes/<device-type>?driverVersion=<driver-version-major>.<driver-version-minor>` with `&modules%5B<slot>%5D=<number>` for each entry of `additional-info.modules` and `&piggies%5B<slot>%5D=<number>` for each of `additional-info.piggies`, into `device-<serial-number>.json`.
- For a port or channel, the same with `/Channels` after `<device-type>` and `&portNumber=<n>` or `&channelNumber=<n>`.
- Both answer with indented JSON: search the file with your search tool for the key you need (e.g. `"cmp"`), then read the lines below the hit with your file tool; no script.

| Topic | Keys | Page |
|---|---|---|
| Application Channels | `app-channels` | [app-channels.md](topics/app-channels.md) |
| CAN and LIN channels | `can-channels`, `lin-channels` | [can-lin-channels.md](topics/can-lin-channels.md) |
| TC10 | `forward-tc10-*` | [tc10.md](topics/tc10.md) |
| Link Low Latency | `enable-link-low-latency` | [link-low-latency.md](topics/link-low-latency.md) |
| Bypass Relay, Link Transparency | `bypass`, `link-transparency` | [bypass-relay.md](topics/bypass-relay.md) |
| 10BASE-T1S, PLCA | `t1-s`, `ten-base-t1s`, `multidrop` | [10base-t1s.md](topics/10base-t1s.md) |
| Port modes | `mode`, `marvel88-q2112-legacy-mode` | [phy-mode.md](topics/phy-mode.md) |
| Analysis and infrastructure ports | `ports`, `host-connection`, `raw-mirror-port-numbers`, `advanced-mirror`, `usb-adapter` | [analysis-ports.md](topics/analysis-ports.md) |
| Filter rules | `filter-rules` | [filter-rules.md](topics/filter-rules.md) |
| VLANs | `vlans`, `vlan` | [vlan.md](topics/vlan.md) |
| CMP | `cmp` | [cmp.md](topics/cmp.md) |
| UART | `uart-channels` | [uart.md](topics/uart.md) |
| Time Sync | `receive`, `provide-*`, `host-time-sync` | [time-sync.md](topics/time-sync.md) |
| gPTP | `ethernet-network-time-sync` | [gptp.md](topics/gptp.md) |
| Temperature monitor, standby | `shutdown-temperature`, `standby-source`, `standby-timeout` | [standby.md](topics/standby.md) |
