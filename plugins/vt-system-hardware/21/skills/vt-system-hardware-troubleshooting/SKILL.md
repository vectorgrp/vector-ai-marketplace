---
name: vt-system-hardware-troubleshooting
description: 'Diagnose and fix Vector VT System problems: modules not found, wrong network adapter, Write window notifications 52-xxxx, measurement aborts, implausible measurement values (grounding), performance/transfer-cycle overload, User FPGA not recognized, firmware mismatch. Also covers firmware updates (VTSFirmwareUpdater) and calibration/self-test (VTSystemCalibrationManager). Use when the VT System misbehaves or needs maintenance.'
argument-hint: 'What is the symptom (error message, notification number, behavior)?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# VT System Troubleshooting and Maintenance

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md).

## Procedure

1. **Collect the symptom.** Get the exact Write window notification (`52-xxxx`), what the user did just before, whether a measurement was running, and which modules are involved. With the CANoe MCP server you can read the Write window and the configuration yourself.
2. **Check the basics in this order.** Most problems are one of these:
   1. **Grounding.** See [Grounding](#grounding-check-this-first-for-implausible-values).
   2. **Network adapter and cabling.** See [Modules not found](#modules-not-found--no-connection).
   3. **Configuration vs. hardware.** The module order, type and count must match the rack exactly.
   4. **Firmware.** 52-0090, or a module behaving differently than documented.
3. **Look up the notification** in [references/notifications.md](references/notifications.md). The file also has a section *Messages without a number* (module mismatch at measurement start, time synchronization, timer messages). Or search the CANoe help for "VT System Write Window Notifications".
4. **Fix it, then verify** with a short measurement, after the user agrees. Starting a measurement switches real hardware.

## Grounding (check this first for implausible values)

- ECU ground (clamp 31) **must** be connected to **AGND**.
- **AGND and DGND must be connected at exactly one point.** Either bridge them at the backplane power plug (single backplane without a VT7001), **or** let the VT7001 connect them automatically. Doing both creates a ground loop that degrades accuracy.
- With several backplanes, connect the AGND of all of them.
- The backplane power plug has pin 4 = +12 V, pin 3 = DGND, pin 2 = AGND, pin 1 = PE. The system runs from a 12 V supply with a cable no longer than 3 m.
- Always connect the dedicated V_batt and GND pins of the VT2516 and VT6104/VT6204. The VT2516 needs ECU ground on the bus-bar connector before the first power-on.
- VT2004 voltage output only works when **line b has a fixed potential**. For VT2816 and VT2812 outputs, close `RelayGnd` or `RelayDGnd`, or wire ECU ground.
- Missing ground can look fine at first because of parasitic paths. Values are then wrong or drift, and **modules can be damaged**.

## Modules not found / no connection

| Cause | Check / fix |
|---|---|
| Another program holds the EtherCAT adapter | Only one program can access the VT System: CANoe, FPGA Manager, Firmware Updater, Calibration Manager, Application Board Configurator, or a second CANoe instance. Close the others. |
| Wrong adapter selected | VT System Configuration → *Network Adapter* → select it and *Scan for modules*, or run `vtsnetconf.exe`. The selection is per PC. CANoe shows `VT System: No modules found!` in the Write window. **Every tool has its own adapter setting**: the FPGA Manager (and its MCP server) keeps a preferred adapter index, and `list_modules` returns an empty list when that index points to the wrong adapter. List the adapters with `check_environment`, then call `list_modules` with `networkAdapter` set to the right one (the index is 0-based, as listed by `check_environment`: `#0`, `#1`, …). The adapter GUID in CANoe's `can.ini` (`[PacketDriver] NetworkAdapterGuid`) identifies CANoe's adapter; `Get-NetAdapter -IncludeHidden` maps it to a name. |
| Wrong cabling | Use a direct cable to the backplane's **input** RJ45, which is the right-hand one seen from the rear. **No switch, no router, no shared company network.** (Observed once: a Hyper-V virtual switch bound only to the dedicated VT System adapter worked for CANoe and for the FPGA Manager scan, because the physical adapter carries nothing else.) Backplanes are numbered from the one connected to the PC. A cable in the wrong port gives **52-0067**. |
| Rack not powered or module not seated | Check the 12 V supply and the LEDs. Never plug modules in or out while the rack is powered. |
| Security or endpoint software blocks the adapter | For example Symantec Endpoint Protection or Dell Control Point. Allow raw Ethernet (EtherType 0x88A4) on that adapter, or exclude the adapter. |
| Distributed mode | The rack is connected to the VT6000, not to the PC. Select the adapter on the RT server. See the `vt-system-hardware-configuration` skill. |

## Configuration and hardware mismatch

- At measurement start the Write window lists the first mismatch (`Connected module does not match the corresponding configured module. Improper types.`, see [references/notifications.md](references/notifications.md)). The rack order that CANoe expects is the one that FPGA Manager's `list_modules` reports as `position` (1 = first module after the PC connection). The `.vtcfg.local` file stores the serial number of each module as `slave`, so you can match the file against `list_modules`.
- The configured module list must match the rack exactly: same order (left to right seen from the front), same type, same number. Fix it with *Configuration | Adapt to Connected Modules…* followed by *Auto Match*, or set the missing modules **offline**.
- **User FPGA not recognized, or CANoe still shows the base module.** Downloading a user FPGA, or changing its sysvars or settings, changes the module ID. Remove the module and add it again (*Add Application-specific Module* / *Adapt to Connected Modules*). A scan shows "(FPGA)" after modules with a user FPGA.
- **A measurement value does not update**, or .NET throws `VTValueAccessException`. The value is not activated in the configuration. On the VT2816, only the values of the active measurement mode update.

## Performance problems

- Too many values at short cycle times overload the EtherCAT link, which causes delayed values and notifications. Only about **4–10 values at a 1 ms cycle** are possible.
- Keep the defaults at about 100 ms and use *Analyze Performance…* in the configuration dialog. Lower a cycle time only temporarily in the test code (`SetTransferCycle`).
- Cycle times below 1 ms need ERT (52-0112 / 52-0113).
- Host load causes **52-0036 / 52-0044** (communication disturbance). Typical triggers are plugging in USB devices, heavy disk I/O, or other programs. Settings can be lost, so resend them.
- On the CANoe 20 SP2 and later `.vtcfg`, a `sysvar-filter` (pass-on-change) can reduce the measurement load.

## Firmware update

The tool is `C:\Program Files\Vector Informatik GmbH\Vector VT System Tools\VTSFirmwareUpdater.exe`. It is also started from the Start menu or from CANoe.

1. **Free the adapter.** CANoe blocks it. Switch CANoe to another adapter and restore it after the update (see [vts-shared.md](references/vts-shared.md), "Freeing the VT System adapter").
2. Connect the backplane **directly** to the PC running the updater. With a VT6000 or VN8900, either rewire temporarily, or run the updater on the VT6000 itself: copy the files to `\\<VT6000-IP>\Tmp` or a USB stick, then use Remote Desktop.
3. Select the modules where *New Version* is greater than *Cur Version* and click *Start Update All*. The modules update in parallel. If an update is interrupted, a basic firmware remains so you can retry.
4. Newer firmware is backward compatible with older CANoe versions. Firmware newer than the one bundled with your CANoe or VT System Tools is never needed.

- **Required and recommended versions** per module are in `...\Vector VT System Tools\Firmwares\versions.ini`. The `.vup` files are in the same folder. The FPGA Manager MCP tool `list_modules` reports the installed firmware of each module. Compare it with `RecommendedFirmwareVersion` (for example VT7001A: required 2.0.2, recommended 2.1.1). `versions.ini` has no section for the B variants (VT6104B, VT6204B), and `list_modules` can show their version as a raw number (for example `1921068783`) instead of a dotted version, so don't treat that as a mismatch.
- **Command line** (automation):
  - `VTSFirmwareUpdater.exe -adapterIndex <0-based> -file <module>.vup -mode 1` updates and closes.
  - In `-mode 1`, the **exit code is the number of updated modules**. −1 means an invalid parameter.
  - Get the user's confirmation before updating.
- The VT6000 operating system is updated separately with `VtpDeviceImageInstaller.exe` over USB to the `VT6000Sys` drive. **Selecting the wrong drive overwrites it.** The first boot can take up to 15 minutes.

## Calibration, adjustment and self-test

The tool is `VTSystemCalibrationManager.exe`. The manual is `...\Vector VT System Tools\Help\VTSystem_CalibrationManager_EN.pdf`.

- **Self-test** quickly checks that a module works. It is not available for all module types and cannot check all functions. **Remove all external wiring first**, or the module or the connected hardware can be damaged.
- **Internal self-adjustment** uses a built-in reference circuit, so no equipment is needed. It is less precise than an external adjustment, **and it overwrites the parameters of an earlier external adjustment. Export the parameters first** (mode 3). Remove all external wiring.
- **External adjustment:**
  1. Warm the module up for at least 30 minutes, at 23 ± 5 °C and 30–70 % relative humidity.
  2. Measure several points.
  3. Compute a regression line (mR, tR).
  4. Compute the new values: `mC = mC_old / mR`, `tC = mC · (tC_old − tR) / mC_old`.
  5. Write them to the module and measure again.
  - Excel templates are in `...\Vector VT System Tools\CalibrationTemplates\<Module>\`.
- **Command line:**

  | Mode | Meaning |
  |---|---|
  | 0 | GUI |
  | 1 | Write parameters from `-paramFile` |
  | 2 | Self-adjust |
  | 3 | Read parameters to `-outputFile` |
  | 4 | Self-test |
  | 5 | Set comment |

  ```bat
  VTSystemCalibrationManager.exe -adapterIndex 0 -module VT2816    -mode 3 -outputFile .\Actual.vtparam
  VTSystemCalibrationManager.exe -adapterIndex 0 -module VT2816#2  -mode 1 -paramFile  .\Parameter.vtparam -comment "ext. adj."
  VTSystemCalibrationManager.exe -adapterName "VT_System" -module VT1004A#-1 -mode 4
  ```
  - `-module` accepts a type, `Type#n` for the n-th module of that type, or `Type#-1` for the last one.
  - Modes 2 and 4 return 0 on success (manual). The other exit codes (−1 invalid parameter, −2 module not found, −3 unknown error, −4 already running) are not in the manual; check them before relying on them in scripts.
  - `-adapterIndex` starts at 0 and, if omitted, the saved adapter is used. `-adapterName` accepts part of the name and is only used without `-adapterIndex`.
  - Modes 1, 2 and 5 change the module, so **ask first**.

## Hardware handling rules

- Never switch inductive loads without external suppression, because arcing destroys relays. Avoid capacitive inrush currents.
- **Never connect channels in parallel** to get more current. Relays don't switch at the same instant, and parallel VT1004 loads break the control loop.
- Fuses protect against accidents only. They are not a means of fault simulation.
- The front measurement jacks are for temporary scope measurements. Their ESD capacitors can distort fast signals such as CAN routed through relays.
- Use **constraints** in the VT System configuration to block unsafe relay or supply states.

## References

- [references/notifications.md](references/notifications.md): Write window notifications 52-xxxx.
- CANoe help: "VT System Troubleshooting", "VT System Ground Connection", "VT System Firmware Update", "VT System Safety Functions".
- VT System hardware manual: https://www.vector.com/vtsystem-manual.
