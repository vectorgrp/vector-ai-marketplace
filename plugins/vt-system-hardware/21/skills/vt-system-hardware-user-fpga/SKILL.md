---
name: vt-system-hardware-user-fpga
description: 'Develop, compile and download User FPGA projects for Vector VT System modules (VT1004A, VT1104, VT2004A, VT2516A, VT2710, VT2808, VT2812, VT2816, VT2848, VT5838, VT7900A) with the VT System FPGA Manager MCP server. Use when creating an FPGA project, defining the system variables between CANoe and the FPGA, writing or fixing the user VHDL, compiling with Intel Quartus, or testing/persisting an FPGA image on a module.'
argument-hint: 'What should the User FPGA do, and on which VT module?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# VT System User FPGA

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md). The VT System Tools are installed in `%ProgramFiles%\Vector Informatik GmbH\Vector VT System Tools\` (it contains `VTSFPGAManager.CLI.exe`, the MCP server, and the `Help` folder with the manuals).

Several VT System modules carry a second, **user-programmable FPGA** (Intel Cyclone IV; Cyclone V on the VT5838) next to the main FPGA. The main FPGA keeps handling the I/O hardware and the EtherCAT link to CANoe; the user FPGA only processes signals (fast closed loops, sensor emulation, protocol generation, edge timing, ...). Relays and ranges are still set from CANoe.

The **VT System FPGA Manager** (`VTSFPGAManager.exe`, installed with the *Vector VT System Tools*) manages these projects. Its MCP server (`vts-fpga-manager`, started as `VTSFPGAManager.CLI.exe mcp`) exposes the whole workflow to you.

## Tools of the `vts-fpga-manager` MCP server

| Tool | Purpose | Side effects |
|---|---|---|
| `check_environment` | Checks settings, installation, workbench, Quartus, `QUARTUS_ROOTDIR`, network adapters. Every failed check has a `fix` hint. | none |
| `configure_environment` | Sets `workbenchDirectory` (+ `createWorkbench`), `quartusDirectory` (the `quartus` folder containing `bin64`) **or** `detectQuartus` (from `QUARTUS_ROOTDIR`), `networkAdapter` (index). Only passed values change; nothing changes if any value is invalid. | writes settings |
| `list_card_types` | Card types with channels, `maxWordsPerDirection`, reserved sysvar names/prefixes, `canBeCreated`. | none |
| `list_projects` / `get_project` | Projects of the workbench; `get_project` returns source files, output files, sysvars with their generated `vhdlPort`, clock and the **editing rules** (`notes`). Sub projects are addressed as `Multi.Sub`. | none |
| `create_project` | New manual-VHDL project from the card template: `name`, `cardType`, `fpgaClockMHz` (80 default, 40, 10). | writes files |
| `set_sysvars` | Replaces the **complete** sysvar list of a project and regenerates the ports in the user VHDL. | writes files |
| `start_compile` / `get_compile_status` / `cancel_compile` | Runs Quartus in the background (`analysisOnly` for a fast syntax/elaboration check). One compile at a time. | writes build output |
| `list_modules` | Scans the VT System: serial number, slot, firmware, whether a user FPGA is loaded, and compatible compiled projects. | EtherCAT access |
| `download_project` | Downloads a compiled project. `mode: test` (lost at VT System power cycle) or `persist` (replaces the image stored on the module). | **changes hardware** |
| `clear_modules` | Removes the stored user FPGA from modules. Cannot be undone. | **changes hardware** |

## Procedure

1. **Check the environment.** Call `check_environment` first. Resolve every `error` with `configure_environment` or by telling the user what to install:
   - Intel **Quartus Prime (Lite is sufficient), version 19.1 or newer**, with Cyclone IV device support (Cyclone V for the VT5838).
   - Quartus needs the Vector license file `VTSFPGAAssets\lic_VT_User_FPGA.dat` (in the VT System Tools installation folder) in the user environment variable `LM_LICENSE_FILE` (append with `;`). The FPGA Manager normally sets it; a log-off/reboot may be needed.
   - Ask before `createWorkbench: true`.
2. **Find or create the project.**
   - Call `list_projects`. Reuse or inspect an existing project (the workbench contains Vector examples such as `VTSBasicUserFPGAVHDL.*`, `VT2710SPIUserFPGA`, `VT2848_Crank_Cam_FPGA`, `BaseFunctionality` for the VT5838, and the multi-module `IBCDemo`) — they are the best reference for correct signal usage.
   - Otherwise call `list_card_types`, pick the card, and `create_project`. Project names: letters, digits, `_`, starting with a letter; must not contain `error`, `warning`, `info`, `successful`.
   - **Not possible via MCP** (tell the user to use the FPGA Manager GUI): VT7900A projects (need a board configuration `.bc`/`.bcs`), multi-module/IBC projects, Simulink (DSP Builder Advanced) and HDL Coder projects.
3. **Define the CANoe interface (sysvars).** Call `get_project`, then `set_sysvars` with the **full** list (existing + new — any sysvar left out is deleted). See [Sysvar rules](#sysvar-rules).
4. **Implement the VHDL.** Re-read the user file (`hdl\<Project>_GN.vhd`) after `set_sysvars`, then edit only the architecture following [references/vhdl-rules.md](references/vhdl-rules.md). Look up the module-specific ports in [references/card-signals.md](references/card-signals.md) and in the project's template ports.
5. **Compile.**
   1. `start_compile` with `analysisOnly: true` (seconds) → poll `get_compile_status` until `succeeded`/`failed`. Fix errors in project sources; messages with `inProjectSources: false` point at generated code — fix the cause in your code or sysvars, never the generated file.
   2. Full `start_compile` (several minutes) → poll with `get_compile_status` at a relaxed interval. The result is `bin\<CARD>_dsp_user.vxi` + `bin\FPGAConfig.fcs`.
   3. If timing is not met: lower `fpgaClockMHz` (80 → 40 → 10) or pipeline the logic.
   - Line numbers can shift after compile (generated regions are regenerated) — re-read the file before fixing reported lines.
6. **Download.**
   - The FPGA Manager needs the VT System's adapter exclusively. If CANoe uses it, switch CANoe to another adapter first and restore it afterwards (see [vts-shared.md](references/vts-shared.md), "Freeing the VT System adapter").
   - `list_modules` → pick the module by serial number.
   - `download_project` with `mode: test`. Use `persist` or `clear_modules` **only after explicit user confirmation**.
   - Multi-module sub projects must be compiled and downloaded one by one (`Multi.Sub`).
7. **Integrate in CANoe** (hand over to the user or to the `vt-system-hardware-configuration` skill):
   - The new sysvars appear as channel variables of the module in the `VTS::` namespace.
   - **Changing sysvars or project settings gives the module a new ID.** If the CANoe VT System configuration was created before, remove the module and add it again (e.g. *Adapt to Connected Modules* / *Add Application-specific Module*).
   - For outputs driven by the user FPGA (VT2004A, VT2516A, VT2816, VT2848, VT5838), set the channel's curve type to **User FPGA** (`SetCurveType(eVTSCurveTypeUserFPGA)` = 4, together with `SetStimulationMode(eVTSStimulationModeVoltage)` where applicable).
   - Activate the fpga_to_canoe measurement values in the VT System configuration dialog if they should be transferred cyclically.

## Behavior seen in a test run (FPGA Manager of VT System Tools, no Quartus installed)

- `check_environment` reports `quartus` as `error` and `quartus_rootdir` as `warning`, and `start_compile` (also with `analysisOnly`) fails at once with `Quartus was not found. Use check_environment for details.`. Everything else (`create_project`, `set_sysvars`, `list_modules`) works without Quartus.
- `set_sysvars` answers with `added`/`removed`/`changed` lists. A sysvar that you leave out of the list is reported under `removed`, so check this list after every call.
- A rejected `set_sysvars` call changes nothing and lists **all** problems at once, for example a reserved name (`Voltage` on the VT2004), a reserved prefix (`clk_div`), a name with a double underscore, `bits` other than 1/8/16/32, or a channel outside `0..<channels>`.
- `create_project` rejects names that contain `error`, `warning`, `info` or `successful` (`ZZ_error_test` was refused with "error is a reserved keyword").
- A new project folder contains only `hdl\<Project>_GN.vhd`, `bin\FPGAConfig.fcs` and the project files. Delete a test project by removing its folder in the workbench.
- `list_modules` uses the adapter index that is configured in the FPGA Manager. If it returns an empty list, pass `networkAdapter` explicitly (see the `vt-system-hardware-troubleshooting` skill).

## Behavior seen with Quartus and a VT2848 FPGA

Tested by the user with Intel Quartus Prime Lite **24.1** (the skill requires 19.1 or newer) and a VT2848 FPGA; see `examples/vt2848-pulsegen/`:

- After Quartus was installed, `check_environment` found it and the compile ran.
- `analysisOnly` took more than 30 s. The full compile took **72 s** for a very small design (612 of 75,408 logic elements). "Several minutes" in the procedure is an upper estimate for larger designs.
- Warnings about unused outputs (57 in the analysis, 78 in the full compile) are normal for a design that drives one output.
- The image is `bin\<CARD>_dsp_user.vxi`; the `bin` folder also holds `.rbf`, `.ufp` and `FPGAConfig.fcs`.
- `list_modules` showed the VT2848 FPGA (firmware 1.2.12, the recommended version). `download_project` with `mode: test` succeeded. A user FPGA that was already stored on the module stayed stored, and the test image is gone after a power cycle of the VT System.
- Scaling example: with a factor of 0.0125 and an 80 MHz clock, the physical value is in µs while the port carries 12.5 ns ticks.

## Sysvar rules

| Field | Rules |
|---|---|
| `name` | Letters, digits, single `_` (no `__`, not at the end), starts with a letter; unique per channel; must not collide with `reservedSysvarNames`/`reservedSysvarNamePrefixes` of the card (e.g. `clk`, `areset`, `in_adc_`, `out_dac_`, `IsOffline`, the card's standard variables like `Avg`, `PWMFreq`) |
| `direction` | `canoe_to_fpga` (stimulation / parameter) or `fpga_to_canoe` (measurement) |
| `bits` | 1, 8, 16 or 32 |
| `datatype` | `integer` (default) or `float` |
| `channel` | 0 = module channel, otherwise the card channel index from `list_card_types` (e.g. VT2710: 5 = SPI 1) |
| `factor`, `offset` | physical = raw × factor + offset (factor ≠ 0); CANoe → FPGA uses (value − offset) / factor |
| `min`, `max` | physical display limits in CANoe |
| `defaultValue` | canoe_to_fpga only: value before CANoe first writes it |
| `timeStampGroup` | fpga_to_canoe only: 0–32, custom time stamp group driven by `out_time_stamp_group<n>` |

- Limit: `maxWordsPerDirection` 32-bit words per direction (128; 256 on VT5838).
- Generated port: `<name>_ch<channel> : in|out std_logic_vector(<bits-1> downto 0)` carrying the **raw** value.
- If the project is open in the FPGA Manager GUI, the user must reopen it there after `set_sysvars`, otherwise the GUI overwrites the change on save.

## Safety

- `download_project` with `persist`, `clear_modules`, and `createWorkbench` change persistent state — **ask first**.
- A user FPGA drives real outputs connected to an ECU. Make the user aware of what an image does before downloading it, and prefer `test` mode for first trials.

## References

- [references/vhdl-rules.md](references/vhdl-rules.md) — editing rules for the user VHDL file, generated regions, common signals, template skeleton.
- [references/card-signals.md](references/card-signals.md) — I/O ports and timing per module type, IBC.
- [examples/vt2848-pulsegen/](examples/vt2848-pulsegen): tested VT2848 pulse generator (VHDL, sysvars, results). Read it as a template for a complete project.
- [references/fpga-manager-cli.md](references/fpga-manager-cli.md) — `VTSFPGAManager.CLI.exe` command line for scripting/CI, project folder layout.
- Manual: `<VT System Tools>\Help\VTSystem_FPGAManager_EN.pdf`. CANoe help: search the documentation for "VT System User Programmable FPGA".
