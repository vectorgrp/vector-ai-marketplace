---
name: vt-system-hardware-configuration
description: 'Set up and maintain the Vector VT System configuration of a CANoe configuration: network adapter, modules and channels, activated measurement values with cycle/integration times, start values, constraints, offline mode, distributed mode on VT6000/RT server, and the .vtcfg YAML file. Use when adding or renaming VT modules/channels, editing a .vtcfg, matching the configuration to connected hardware, or preparing a VT System setup for CANoe Server Edition/CI.'
argument-hint: 'What should be set up or changed in the VT System configuration?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# VT System Configuration in CANoe

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md).

The VT System is Vector's modular HIL hardware. Modules (VT1004, VT2004, VT2516, VT2848, VT7001, ...) sit in a VT8006 (6 slots) or VT8012 (12 slots) backplane. The backplane connects to the CANoe PC, or to the RT server (a VT6000 or VN8900), through **EtherCAT over a standard Ethernet adapter**. CANoe maps every channel to system variables in the `VTS` namespace.

## Where the configuration lives

- The **`.vtcfg`** file (YAML) sits next to the CANoe configuration and has the **same base name** (`MyConfig.cfg` → `MyConfig.vtcfg`). CANoe loads it automatically. Always copy or move the two files together.
- The format is described in [references/vtcfg-yaml.md](references/vtcfg-yaml.md). The JSON schema is `${envCANoe_InstallDir64}\Schemas\vtcfg.yaml-schemas\vtcfg-schema.json` (`CANoe_InstallDir64` is set by the CANoe installer and points to the `Exec64` folder of the installation). Validate your edits against it when possible, e.g. with the Red Hat YAML extension in VS Code after associating `*.vtcfg` with YAML. The root schema only accepts the newest `version` of that installation, so for files with an older `version` point the editor at the matching sub schema (see the reference).
- The **network adapter selection is per PC or installation** and is **not** stored in the `.vtcfg`. It lives in the installation's `CAN.ini` under `[PacketDriver] NetworkAdapterGuid`. Set it once on every machine, either in the dialog or with `vtsnetconf.exe`.
- The VT System uses **raw EtherCAT**, so the modules have **no IP address**. Use a **dedicated network adapter** cabled **directly** to the backplane's input RJ45 socket (the right-hand one seen from the rear; the left one cascades to the next rack). Switches, routers, and sharing the adapter with the company network are not supported.
- Older configurations can contain an **XML `.vtcfg`** (`<VTSConfiguration version="6">` with hex value ids). Don't edit those by hand. Load and save the configuration in CANoe to convert it.
- The dialog is at **Home | Hardware | VT System | Configuration** (the VT System Configuration dialog). *File | Options | Extensions | VT System* has been obsolete since CANoe 11. Samples that say to "activate VT System" there are outdated.

## Procedure

1. **Assess the starting point.**
   - An existing `.vtcfg`: read it and list the modules (their `type` and names) and channels, plus the activated values.
   - Existing CAPL, .NET or test code: grep for `VTS::` to see which channel names and values the code expects. Renaming a channel changes every `VTS::<Channel>::...` path.
   - With the CANoe MCP server (canoe-core) available, you can inspect the loaded configuration and compile its code. Look for VT System related data paths with `Configuration_GetMetadata`. If VT System settings are not exposed there, edit the `.vtcfg` while the configuration is **not loaded**, or instruct the user to make the change in the dialog.
2. **Build the module list.**
   - **With hardware:** the user runs *Configuration | New Configuration* (built from the connected modules) or *Adapt to Connected Modules…*, followed by *Scan for modules* and *Auto Match* on the *Network Adapter* page. Auto Match adds unmatched connected modules and switches configured modules without a match to **offline**.
   - If the measurement does not start and the Write window shows `Connected module does not match the corresponding configured module. Improper types.` followed by `(Configured module type) 'VT7001A' != 'VT6104B' (Connected module type)`, the configured list differs from the rack in order, type or number. Only the first mismatch is named. Run *Adapt to Connected Modules…*, save, and see the `vt-system-hardware-troubleshooting` skill.
   - **Without hardware:** add modules manually (*Module | Add Module*), import a `.vtcfg` (*Import Configuration*, Replace or Merge), or write the YAML. For the build to work, the configuration must later match the rack **exactly**: same order, types and number of modules. Otherwise the user has to adapt it or set the missing modules offline.
   - Modules with a loaded User FPGA, and VT7900 application boards, are added with **Module | Add Application-specific Module**. A scan shows "(FPGA)" after the module name.
3. **Name modules and channels.** Channel names become namespaces `VTS::<ChannelName>::<Value>`, and module names become `VTS::<ModuleName>::<Value>`. Channels are **not** nested under modules, so names must be **unique across the whole VT System** and must be valid C identifiers. Use functional names such as `LowBeamLeft`, `Clamp30` or `IgnitionSwitch`, not hardware names, so that tests don't depend on wiring.
4. **Activate measurement values.** Only activated read values create system variables and consume bandwidth. Write values (relays, outputs, parameters) always exist.
   - Default to a **100 ms** cycle time. At a 1 ms transfer cycle, only about **4–10 values** in total can be sustained. Lower cycle times belong in the test code (`SetTransferCycle`), not in the configuration. Use *Configuration | Analyze Performance…* to check the load.
   - Integration time is a sliding window, recomputed every 1/10 of its length. A 1 s `Avg` therefore updates every 100 ms at most.
   - Cycle times below 1 ms (200/500 µs) need **Extended Real Time (ERT)** on a VT6000 RT server; see [references/distributed-mode.md](references/distributed-mode.md).
5. **Set start states and values** (`start-state-enabled`, `start-values`) for a safe, reproducible state at measurement start: loads connected, relays in their default positions, supplies inactive. VT System Control can capture the current state of a channel as its start state. Start values from CANoe's Start Values dialog take precedence.
6. **Add constraints** (optional) to prevent dangerous relay combinations, for example no short circuit while the supply is active. They are checked **only before a relay switches**, cannot be changed during a measurement, and a violation leaves the value unsent and writes an error to the Write window. Make sure start values don't violate constraints.
7. **Select the network adapter** on every PC: *Network Adapter* page → select → *Scan for modules*, or `vtsnetconf.exe` (see [Automation](#automation-and-ci)). On a VT6000, select the adapter that is wired to the backplane.
8. **Validate.** Compile the nodes and test modules that use `VTS::` variables (for example with canoe-core's `Configuration_CompileAll`), because unknown namespaces show up as compile errors. Start a measurement only with the user's consent, since real outputs will switch.

## Offline mode (working without hardware)

- **Online/Offline** is a **per-module** setting, independent of CANoe's real/simulated bus mode. Offline modules deliver no measurement values.
- Every measurement value has an **offline stimulation variable** in the channel's `Offline` sub-namespace, named `VTS::<Channel>::Offline::<Value>_Offline` (for example `VTS::Clamp30::Offline::AvgCurrent_Offline`). They exist for all read values, also for ones that are not activated. Writing it sets the corresponding measurement value, which is useful for developing tests without a rack. Write variables can still be written but have no effect. `vts*` functions can still be called, and constraints stay active.
- Every channel and module has a read-only `IsOffline` variable. Use it in tests to skip or adapt hardware checks.
- *Module | Set All Modules Offline/Online*. The sample configuration **VTDemoOffline.cfg** works without hardware.
- Offline mode is not supported in standalone mode, where modules are forced online.

## Automation and CI

- **`vtsnetconf.exe`** (in `Exec64`) selects the adapter without a GUI:
  - Without arguments it lists the available adapters with numbers and asks which one to take, so run it once interactively to learn the names. It is the same tool for the CANoe Server Edition.
  - `vtsnetconf "Intel*I210*"`: match by adapter or connection name, with wildcards.
  - `vtsnetconf {GUID}`: match by adapter GUID.
  - Without arguments it runs interactively; `-h` prints help.
  - Exit codes: 0 OK, 1 no match, 2 multiple matches (candidates are listed), 255 error.
  - It patches the `CAN.ini` of the CANoe installation it is started from, so run the `vtsnetconf.exe` in that installation's `Exec64`.
- **CANoe Server Edition** (`venvironment.yaml`):
  ```yaml
  global-settings:
    working-mode:
      time-source: external-hardware
  vt-system:
    file-path: vts_env/vtsystem.vtcfg
    module-description-folder: vts_env/module_descriptions
  ```
- **COM**: `Application.Configuration.VTSystem`
  - Properties: `ConfiguredModules`, `ConnectedModules`, `AvailableModules`, `NetworkAdapters`, `SelectedNetworkAdapterID`, `ModuleDescriptionFolder`.
  - `NetworkAdapters` is a collection of adapters with `Name`, `Description` (the Windows connection name) and `Id` (an unsigned number). `SelectedNetworkAdapterID` can be read and written. The listing was checked live. To free the VT System adapter for another VT tool, see [vts-shared.md](references/vts-shared.md).
  - Methods: `NewConfigurationFromHardware()`, `AdaptToHardware()`, `ImportConfiguration(file, mode)` (0 = replace, 1 = merge), `ExportConfiguration(file)`, `ImportModuleDescription(file)`, `SetAllModulesOffline()`, `SetAllModulesOnline()`, `GetModuleByName()`, `GetChannelByName()`.
  - Example (Python with pywin32): activate a measurement value.
    ```python
    import win32com.client as win32
    vts = win32.Dispatch("CANoe.Application").Configuration.VTSystem
    mv = vts.GetChannelByName("Load_Ch1").MeasurementValues.Item("Avg")
    mv.IsEnabled = True
    mv.CycleTime = 0.1   # seconds as a number, or a string such as "100ms"
    mv.IntegrationTime = "10ms"
    ```
  - `MeasurementValues` is a collection that you index by name or by 1-based number. A `MeasurementValue` has `Name` (read-only), `IsEnabled`, `CycleTime` and `IntegrationTime`. A channel's `StartState` has `IsEnabled`, `StartValues["<Name>"].Value` and `ResetToDefaults()`. Only CANoe DE and CANoe MedTech DE offer this API (not CANalyzer, not the Server Edition). Tested live (PowerShell), see below.
  - Live results (attached to the running instance once its installation was the registered COM server):
    - `ConfiguredModules` (with `Name`, `Type`, `IsOffline`, `Channels.Count`), `ConnectedModules` (with `Name`, `Type`, `SerialNumber`, `FirmwareVersion`, `HardwareRevision`, `ConnectedPiggies`; this reads the real rack, no measurement needed), `NetworkAdapters`, `SelectedNetworkAdapterID` (a number, not a GUID) and `ModuleDescriptionFolder` work as documented. `AvailableModules` is a container with sub collections (for example `ApplicationSpecificModules`) and has no `Count` of its own.
    - `MeasurementValues.Item("Avg")` returns the value even when it is not enabled (`IsEnabled` = false, defaults `CycleTime` 0.1, `IntegrationTime` 0.01). `CycleTime` and `IntegrationTime` accept numbers in seconds and strings such as `"200ms"` or `"1ms"`; they always read back as seconds. A cycle time below 1 ms was **silently raised to 0.001** (no ERT).
    - Unknown names: `GetModuleByName` throws `Module name not found`; `MeasurementValues.Item` with an unknown name fails with `E_FAIL`.
    - `SetAllModulesOffline()` and `SetAllModulesOnline()` switch every module's `IsOffline`; the configuration becomes modified (not saved) after COM changes.
    - `ExportConfiguration(file)` wrote a valid `.vtcfg` (`version: 20.0.0` for 19 module types; it validated against the `v19.0.0`, `v20.0.0` and `v20.2.0` schemas).
  - **Only one CANoe installation is the COM server, and `CANoe.Application` starts that one.** The registration (`HKCR\CLSID\{7F31DEB1-5BCC-11d3-8562-00105A3E017B}\LocalServer32`) can point to another installed version or edition (for example a Test Bench Edition of an older CANoe) than the one that is running. `New-Object -ComObject CANoe.Application` then returns an object with empty properties, and no process of the running CANoe is involved. Check that registry value before you rely on COM.
  - To register another version, run `RegisterComponents.exe` from that installation's `Exec64` folder with administrator rights (`/u` unregisters, `/forceTBE` registers the Test Bench Edition), or use the Vector Tool Manager (a GUI; `RegisterComponents.exe` is the option an agent can run). Deregister all other versions first, as the CANoe help and Vector KB0022986 describe. The registration is machine-wide, so ask the user before you change it.
  - `GetActiveObject` to attach to an already running instance fails with `MK_E_UNAVAILABLE` when the running CANoe is not the registered server.

## Completion checks

- Every module and channel name used in code exists in the `.vtcfg`, and names are unique.
- Every value that code reads cyclically is activated, with a sensible cycle time. Nothing runs at 1 ms unless the user needs it.
- Start values and constraints are consistent.
- The module order, types and count match the rack, or the differing modules are set offline.
- The adapter is selected on the target PC, or `vtsnetconf` is part of the CI setup.
- `.cfg` and `.vtcfg` share a base name and are committed together. CANoe also writes `<name>.vtcfg.local` (per-module `offline` flag and EtherCAT `slave` address, which is the module's serial number) and a `.vt-system-moduledescriptions/` folder next to the `.cfg`. The `.vtcfg.local` is machine-specific; CANoe's generated `.gitignore` already excludes it.

## References

- [references/vtcfg-yaml.md](references/vtcfg-yaml.md): `.vtcfg` format, module type numbers and module-specific settings.
- [references/distributed-mode.md](references/distributed-mode.md): VT6000 / RT server, standalone mode, ERT and time synchronization.
- Module capabilities and system variables: the `vt-system-hardware-module-reference` skill. CAPL and .NET usage: the `vt-system-hardware-programming` skill. Hardware problems: the `vt-system-hardware-troubleshooting` skill.
- CANoe help (search the Vector AI Knowledge Server): "VT System Configuration", "VTCFG", "VT System Offline Mode", "vtsnetconf".
