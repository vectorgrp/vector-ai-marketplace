# VT System: shared knowledge for all vt-system-hardware skills

This file holds what every vt-system-hardware skill needs. The skills refer to it instead of repeating it.

## Which skill for which task

| Task | Skill |
|---|---|
| Choose a module, look up a `VTS::` variable, its range or its limits | `vt-system-hardware-module-reference` |
| Set up or edit the VT System configuration (`.vtcfg`, adapter, modules, channels, distributed mode) | `vt-system-hardware-configuration` |
| Write CAPL / .NET code or test cases that control VT modules | `vt-system-hardware-programming` |
| Develop, compile and download a User FPGA | `vt-system-hardware-user-fpga` (uses the `vts-fpga-manager` MCP server) |
| Build an application board for the VT7900 | `vt-system-hardware-application-board` |
| Modules not found, notifications 52-xxxx, firmware update, calibration | `vt-system-hardware-troubleshooting` |

Typical order for a new HIL setup: `vt-system-hardware-module-reference` (pick the module), `vt-system-hardware-configuration` (add it), `vt-system-hardware-programming` (code and tests), `vt-system-hardware-troubleshooting` (when something misbehaves).

## Locations

| What | Where |
|---|---|
| VT System Tools | `%ProgramFiles%\Vector Informatik GmbH\Vector VT System Tools\`. The CANoe installer installs them with CANoe and does not offer another directory. They set no environment variable, so for a non-default location ask the user. |
| CANoe `Exec64` folder | `%CANoe_InstallDir64%` (set by the CANoe installer). |
| `.vtcfg` schema | `%CANoe_InstallDir64%\Schemas\vtcfg.yaml-schemas\vtcfg-schema.json` |
| Manuals (PDF) | `<VT System Tools>\Help\`: `VTSystem_FPGAManager_EN.pdf`, `VTSystem_ApplicationBoardDesign_EN.pdf`, `VTSystem_CalibrationManager_EN.pdf`. They are large (1 to 3 MB). Search them for a term, don't read them whole. |
| CANoe help | Vector AI Knowledge Server (`vector-ai-knowledge`). Prefer it over the PDFs when it has the topic. |

If a path doesn't exist, ask the user or search for it once (for example `where.exe` or the registry uninstall entries). Don't assume the default.

## Tools

| Tool | Location | Use |
|---|---|---|
| `VTSFPGAManager.CLI.exe` | VT System Tools | MCP server (`mcp`) and command line of the FPGA Manager. |
| `VTSFPGAManager.exe` | VT System Tools | FPGA Manager GUI. |
| `VTSApplicationBoardConfigurator.exe` | VT System Tools | GUI to create the board configuration of an application board. |
| `VTSFirmwareUpdater.exe` | VT System Tools | Firmware update of the modules. |
| `VTSystemCalibrationManager.exe` | VT System Tools | Calibration and self-test. |
| `vtsnetconf.exe` | `%CANoe_InstallDir64%` | Selects the network adapter without a GUI, for a CANoe that isn't running (CI, Server Edition). It patches the `CAN.ini` of the installation it is started from. |
| `RegisterComponents.exe` | `%CANoe_InstallDir64%` | Registers a CANoe installation as COM server (administrator rights). |

## Freeing the VT System adapter for a VT tool

The VT tools (FPGA Manager and its MCP server, application board configurator, firmware updater, calibration manager) need the network adapter of the VT System for themselves, but CANoe uses it as long as it is configured there. Switch CANoe to another adapter for the time of the work. CANoe then releases the EtherCAT network. The agent can't close CANoe, and it doesn't have to.

1. Read the adapters and the one that is selected now through the CANoe COM interface: `Application.Configuration.VTSystem.NetworkAdapters` (items with `Name`, `Description` = the connection name, and `Id`) and `SelectedNetworkAdapterID`. Note the selected `Id`. The adapter that the VT tool has to use is the one that is cabled to the VT System, usually named in its `Description` (for example `VT System`); if that isn't clear, ask the user.
2. Stop the measurement if one is running.
3. Select another adapter for CANoe, one that is **not** cabled to the VT System, by setting `SelectedNetworkAdapterID` to that adapter's `Id` (for example `$app.Configuration.VTSystem.SelectedNetworkAdapterID = <Id>` in PowerShell, attach with `New-Object -ComObject CANoe.Application`). Don't use `vtsnetconf.exe` for this: it only patches `CAN.ini`, which a running CANoe doesn't necessarily re-read. The COM interface is available in CANoe DE only; elsewhere use the VT System Configuration dialog.
4. Run the VT tool. It must use the adapter that is cabled to the VT System (for the FPGA Manager MCP server the `networkAdapter` index of `configure_environment`, for `VTSFirmwareUpdater.exe` the `-adapterIndex` argument).
5. When the tool is finished, **set `SelectedNetworkAdapterID` back to the noted `Id`** and tell the user that you changed the setting and restored it. The adapter selection is per installation, so a forgotten restore breaks the next measurement.

Ask the user before you change the adapter setting if CANoe is running a measurement or if you don't know which adapter belongs to the VT System.

## Rules for every skill

- **Real hardware.** VT modules switch real relays and power, possibly on a real ECU. Don't start a measurement, run a test or download an FPGA image without the user's consent.
- **Persistent state.** `download_project` with `persist`, `clear_modules`, firmware updates and changes of the COM registration are persistent or machine-wide. Ask first.
- **CANoe and the EtherCAT adapter.** Only one program can use the VT System's network adapter at a time. Don't ask the user to close CANoe: free the adapter as described in "Freeing the VT System adapter for a VT tool" above.
- **Names.** Never guess `VTS::` paths. Read the channel and module names from the `.vtcfg`.
- **Versions.** Check the installed CANoe and VT System Tools versions (Add or remove programs, or the product folder) before you rely on a feature that a skill marks with a version.
