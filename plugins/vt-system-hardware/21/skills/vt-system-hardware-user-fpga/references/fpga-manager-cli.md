# FPGA Manager command line and project layout

## `VTSFPGAManager.CLI.exe`

The executable is in `C:\Program Files\Vector Informatik GmbH\Vector VT System Tools\`. The manual calls it `VTSFPGAManager.exe`, but the console binary is `VTSFPGAManager.CLI.exe`. Use it for scripting and CI when the MCP server is not available.

- Help: `-help` or `-h`. `--help` is rejected. When started from a script with a pipe, `-help` printed the text but the process did not exit, so don't wait on it in automation. The help text lists `-file` as required for `compile` as well; the examples run `-a compile -p MyProject` without it.
- Exit code: 0 means success.
- `mcp` starts the MCP server on stdio.
- Set up the workbench, Quartus and the network adapter in the GUI first.

| Parameter | Meaning |
|---|---|
| `-action` / `-a` | `compile`, `test`, `persist`, `clear`, `delete`, `export`, `import` |
| `-project` / `-p` | Project name. A sub project is written `Multi.Sub`. Required for compile, test, persist, delete and export. |
| `-file` / `-f` | `.zip` file for export and import |
| `-modules` / `-m` | `first`, `all`, `x` or `x,y,z`: **zero-based index among the matching modules**. This is not the serial number the MCP tools use. |
| `-workbench` / `-w` | Overrides the workbench folder |
| `-network` / `-n` | Network adapter index. The default is the adapter used last in the GUI. |

Examples:

```bat
VTSFPGAManager.CLI.exe -a compile -p MyProject
VTSFPGAManager.CLI.exe -a test    -p MyProject -m first
VTSFPGAManager.CLI.exe -a persist -p MyProject -m all
VTSFPGAManager.CLI.exe -a export  -p MyProject -f "C:\Temp\MyProject.zip"
VTSFPGAManager.CLI.exe -a import  -w "C:\SecondWorkbench" -f "C:\Temp\MyProject.zip"
VTSFPGAManager.CLI.exe -a clear   -m 1 -n 3
```

`persist` and `clear` change what is stored on the module, so get the user's confirmation before running them.

`BuildUserFpgaPackage.exe -fcs <FPGAConfig.fcs> -fpga <image> [-dest Output.ufp] [-fpgaVersion x.y.b] [-fpgaVariant xx]` packs an image into a `.ufp` package for distribution.

## Project folder layout

```text
<Workbench>\<Project>\
├── project.xml          # project settings and sysvars (edit through set_sysvars or the GUI, not by hand)
├── hdl\                 # user sources: <Project>_GN.vhd plus any additional .vhd/.v files
├── quartus\HDL\         # generated or encrypted base design. Do not edit.
├── quartus\SYN\         # generated .qpf/.qsf/.sdc files (can be opened in Quartus for debugging)
└── bin\                 # <CARD>_dsp_user.vxi (image) and FPGAConfig.fcs
```

In `project.xml`, `IsOutput="true"` on a sysvar means `canoe_to_fpga`, which is inverted compared with the FPGA's point of view. `Workflow` is 0 for Simulink, 1 for manual VHDL, 2 for multi-module and 3 for HDL Coder.

**Project references** point to projects outside the workbench, which is useful for version control. Deleting a reference does not delete the files.

## Other design entries (GUI only)

- **Simulink** needs the Intel DSP Builder **Advanced** Blockset; the standard blockset is not supported. It needs MATLAB up to R2021a, matching the DSP Builder version, and a DSP Builder license in `LM_LICENSE_FILE`. Open the model from the FPGA Manager, which uses `dsp_builder.bat`.
- **HDL Coder or Simscape**: import the generated top VHDL and its folder (the folder must not be inside `hdl`), map the signals in *Model Signal Mapping*, and use *Re-import model* after changes. Hybrid projects that combine manual VHDL with a model are possible.
- **Multi-module / IBC** projects and **VT7900A** projects.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `check_environment` reports that Quartus is missing | Install Quartus Prime Lite 19.1 or newer with Cyclone IV (or Cyclone V) support. Then call `configure_environment` with `quartusDirectory` set to the `...\quartus` folder that contains `bin64`, or with `detectQuartus: true` if `QUARTUS_ROOTDIR` is set. |
| Quartus license error for Vector IP | Add `<VT System Tools>\VTSFPGAAssets\lic_VT_User_FPGA.dat` to the user environment variable `LM_LICENSE_FILE`, or add it in Quartus under *Tools > License Setup*. Check that "Vector Informatik" appears among the licensed AMPP/MegaCore functions. Log off and on again. |
| `list_modules` finds no modules | CANoe or another EtherCAT tool is running, the wrong network adapter is selected, the rack is not powered, or the module is not seated. |
| Timing not met | Lower the clock to 40 or 10 MHz, or pipeline the design. |
| CANoe still shows the base module after the download | The module ID changed. Remove the module from the CANoe VT System configuration and add it again with *Adapt to Connected Modules* or *Add Application-specific Module*. |
| Demo projects are broken | Restore them in the GUI under Options > *Demo Projects*. |
