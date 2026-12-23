# VT2848 pulse generator (User FPGA)

One-channel pulse generator with adjustable period and pulse width. Created with the `vts-fpga-manager` MCP server following the `vt-system-hardware-user-fpga` skill and tested on a **VT2848 FPGA** (firmware 1.2.12). Compiled with Intel Quartus Prime Lite 24.1; the image was downloaded in `test` mode and the user reported that it works.

| File | Content |
|---|---|
| `project.xml` | FPGA Manager project settings with the four system variables (80 MHz clock, `FPGAClockFrequency="0"`) |
| `VT2848_PulseGen_GN.vhd` | User VHDL: the generated regions (`-- @CMD=...`) come from `set_sysvars`; the pulse logic is in the architecture |

System variables (all on channel 33, so the ports are `<name>_ch33`):

| Name | Direction | Bits | Scaling | Default |
|---|---|---|---|---|
| `PulseEnable` | CANoe → FPGA | 1 | none | 0 |
| `PulsePeriod` | CANoe → FPGA | 32 | factor 0.0125 (physical value in µs, raw value in 12.5 ns clock ticks) | 1000 µs |
| `PulseWidth` | CANoe → FPGA | 32 | factor 0.0125 | 500 µs |
| `PulseRunning` | FPGA → CANoe | 1 | none | |

The output is `out_signal_33`; `debug_LED_1` shows `PulseRunning`. Channel 33 is one of the PWM-capable output channels (33–48) of the VT2848.

To use it: create a new project for `VT2848` with `create_project`, call `set_sysvars` with the four variables above, copy the architecture from this file, compile, download with `mode: test`, and in CANoe re-add the module (new module ID), set the output stage and source of channel 33, and set the channel's curve type to User FPGA.

Observed in the test: `analysisOnly` needed more than 30 s, the full compile 72 s for 612 of 75,408 logic elements (below 1 %). The 57 and 78 warnings concerned unused outputs. Timing was not evaluated in detail (80 MHz, very small design).
