---
name: vt-system-hardware-module-reference
description: 'Reference for the Vector VT System hardware modules (VT1004/VT1104, VT2004, VT2516, VT2710, VT2808, VT2812, VT2816, VT2820, VT2828, VT2832, VT2848, VT5201, VT5838, VT6000/VT6xxx, VT6104/VT6204/VT6306, VT7001/VT7101, VT7900, VT8006/VT8012): what each module does, its channels, its VTS:: system variables with ranges, and its hardware limits and pitfalls. Use when choosing a module for a HIL test task, looking up a system variable or value range, or checking whether a module supports a feature.'
argument-hint: 'Which module or which test task (e.g. "simulate an NTC", "measure lamp current")?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# VT System Module Reference

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md).

Use this skill to answer "which module and which variable?" questions. It also supplies correct names and ranges to the `vt-system-hardware-programming` and `vt-system-hardware-configuration` skills.

## How to use

1. Identify the module type behind the channel name. You can find it in the `.vtcfg` (`type: 1004`), the VT System configuration dialog, or the Symbol Explorer.
2. Open the reference file for that module family (see the table below).
3. Check three things for every variable: **R/W**, the **range**, and whether a read value must first be **activated** in the configuration.
4. For anything not covered here, search the CANoe help with the Vector AI Knowledge Server, e.g. "VT2816 system variables" or "VT7001 functions". The hardware manual is at https://www.vector.com/vtsystem-manual.

## Module catalog

| Module | Purpose | Channels / key data | Reference |
|---|---|---|---|
| **VT1004 / VT1004A / VT1104** | Load and measurement for ECU **outputs** | 4 two-wire channels. Ranges: VT1004 ±32.7 V, VT1004A ±40 V, VT1104 ±60 V. Measures Cur, Avg, RMS, Min/Max and PWM. Electronic load 1.5–1000 Ω or 0.1–10 A. Relays: original load, short circuit, bus bars. 8 triggers per module. | [load-and-stimulation.md](references/load-and-stimulation.md) |
| **VT2004 / VT2004A** | Stimulation of ECU **inputs** (sensor simulation) | 4 two-wire channels. Voltage 0–40 V (VT2004: 27 V), decade resistor 10 Ω–150 kΩ (channel 4: 1 Ω–250 kΩ), potentiometer (channel 1), PWM, arbitrary waveforms | [load-and-stimulation.md](references/load-and-stimulation.md) |
| **VT2516 / VT2516A** | Digital I/O, 16 single-ended channels, ±40 V | Thresholds per 8 channels, PWM measurement, digital, PWM or bitstream out (0–25 V levels), relays to V_batt, GND, load and bus bar | [digital-and-analog.md](references/digital-and-analog.md) |
| **VT2848** | General-purpose digital I/O, 48 channels, ≤60 V, 200 mA | High side, low side or push-pull. PWM measurement on channels 1–16; PWM/bitstream output on channels 33–48. V_batt/V_ext source per 4 channels, threshold per 8 | [digital-and-analog.md](references/digital-and-analog.md) |
| **VT2808** | 8 channels current and voltage measurement | Internal shunts 1 mA–20 A, or an external shunt | [digital-and-analog.md](references/digital-and-analog.md) |
| **VT2812** | 12 analog outputs | −10 to +28 V | [digital-and-analog.md](references/digital-and-analog.md) |
| **VT2816 / VT2816A** | Analog I/O | 12 inputs (±60 V / ±10 V; ±5 A on channels 1–8), 4 outputs (0–28 V or ±10 V, 200 mA), waveforms | [digital-and-analog.md](references/digital-and-analog.md) |
| **VT5838** | Multi-I/O with a User FPGA (always present) | 8 differential AI, 14 AO, 16 DIO, RS422, LVDS, IBC+ | [digital-and-analog.md](references/digital-and-analog.md), `vt-system-hardware-user-fpga` skill |
| **VT2820** | General-purpose relays | 12 normally-open (with bus bars A/B) and 8 changeover, 8 A | [switching-and-networks.md](references/switching-and-networks.md) |
| **VT2828** | 16×8 signal matrix for differential buses (CAN, CAN FD, CAN XL, FlexRay, LIN, 10BASE-T1S) | `RowSwitch1..8` per column | [switching-and-networks.md](references/switching-and-networks.md) |
| **VT2832** | 8×4 solid-state relay matrix plus 4 direct paths | 16 A, ≤60 V, PWM/bitstream switching (bounce simulation), I/V measurement | [switching-and-networks.md](references/switching-and-networks.md) |
| **VT6104(A/B) / VT6204(A/B)** | Network interface (CAN/LIN; VT6204 adds FlexRay) with fault relays | 4 channels. The bus interface is a Vector driver channel; the relays are VT channels | [switching-and-networks.md](references/switching-and-networks.md) |
| **VT6306(B)** | Automotive Ethernet (6 channels via piggy) plus 2 standard Ethernet | Open, short and bus bar relays; resistor on channels 1–3 | [switching-and-networks.md](references/switching-and-networks.md) |
| **VT7001(A) / VT7101** | ECU power supply switching and measurement | 3 supplies (2 external controlled by an analog reference, 1 internal ≤2 A), OUT1/OUT2, reverse polarity on supply 2, 3× RS232 | [power-and-special.md](references/power-and-special.md) |
| **VT2710** | Serial interfaces and sensor protocols | Up to 4 PSI5/SENT piggies, SPI, UART (RS232/422/485), I²C, LVDS, DIO; User FPGA | [power-and-special.md](references/power-and-special.md) |
| **VT5201** | Smart charging (EV/EVSE) | CP/PP, PLC piggy; EV, EVSE and Legacy modes | [power-and-special.md](references/power-and-special.md) |
| **VT7900 / VT7900A** | Carrier for custom application boards (e.g. Vector VT78xx) | Variables defined by the board configuration in the board EEPROM | [power-and-special.md](references/power-and-special.md), `vt-system-hardware-application-board` skill |
| **VT6000 / VT6020 / VT606x** (and VT6051A, VT6060) | Real-time PC in the rack (CANoe RT server) | VT606x supports ERT | `vt-system-hardware-configuration` skill |
| **VT8006 / VT8012 (A)** | 6/12-slot EtherCAT backplanes | The A variants have an auxiliary relay (`vtsSetBackplaneRelay`) | [switching-and-networks.md](references/switching-and-networks.md) |

**User FPGA variants.** VT1004A FPGA, VT1104, VT2004A FPGA, VT2516A FPGA, VT2808 FPGA, VT2812, VT2816A FPGA, VT2848 FPGA and VT7900A FPGA are available with a user FPGA. The VT2710 and VT5838 always have one. See the `vt-system-hardware-user-fpga` skill.

## Choosing a module for a task

| Task | Module / value |
|---|---|
| Supply the ECU (clamp 30/15), under- or overvoltage, crank pulse | VT7001: `RefVoltage`, `Active`, waveform on the supply |
| Measure ECU supply current / quiescent current | VT7001 `AvgCurrent` (`SetMinCurrentMeasurementRange` sets the lowest range used by auto-ranging); VT2808 for many channels |
| Simulate a resistive sensor (NTC, switch ladder) | VT2004 `Resistor` (decade) |
| Simulate a voltage sensor or potentiometer | VT2004 `Voltage` / `Poti` (channel 1); VT2816 or VT2812 outputs |
| Simulate a PWM or frequency sensor (wheel speed, RPM) | VT2004 or VT2516 PWM; VT2848 channels 33–48 (≤200 kHz) |
| Crank/cam, complex digital patterns | VT2848 or VT2516 bitstream; User FPGA (VT2848) for closed-loop patterns |
| Load an ECU output (lamp, valve) and measure voltage, current or PWM | VT1004: internal load or original load, `Avg`, `Current`, `PWMDC` |
| Read many digital ECU outputs | VT2848 / VT2516 `CurBit`, `Bits` |
| Short circuit to GND/V_batt, open load | VT1004/VT2004/VT2516 relays and bus bars. VT7001: `Active = −1` connects the two lines of the differential output with each other, `Active = 0` opens the output |
| Fault injection on CAN/LIN/FlexRay lines | VT6104/VT6204 (`RelayOpenHigh`, `RelayCANHigh`, termination) or VT2828 matrix |
| Fault injection on automotive Ethernet | VT6306 |
| Switch bouncing, PWM switching of high currents | VT2832 |
| PSI5/SENT sensors, SPI/I²C/UART slaves | VT2710 (Option .Sensor for PSI5/SENT) |
| EV charging (CP/PP) | VT5201 |

## Common rules (all modules)

- **Grounding is mandatory.** Connect ECU GND (clamp 31) to **AGND**, and connect AGND and DGND at exactly one point: either at the backplane, or automatically through a VT7001. **Missing grounding can damage modules** and produces implausible values. See the `vt-system-hardware-troubleshooting` skill.
- **Write variables cannot be read back.** Reading one returns the last value written. Use measurement values to check the hardware state.
- **Only activated read values are transferred.** Keep cycle times at about 100 ms unless the test needs faster values.
- **Channel and module names are namespaces** (`VTS::<Name>::<Var>`) and must be unique system-wide.
- Every channel and module has an `IsOffline` (R) variable.
- **Never connect channels in parallel to get more current.** Relays do not switch at the same instant, and parallel VT1004 loads break the load control loop. Use a module with a higher rating, or split the load. See also the `vt-system-hardware-troubleshooting` skill, section *Hardware handling rules*.
