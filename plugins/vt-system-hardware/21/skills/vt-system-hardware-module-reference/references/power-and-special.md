# Power and special modules: VT7001/VT7101, VT2710, VT5201, VT7900

## VT7001 / VT7001A / VT7101: Power Module

The module has three power supplies:
- two external supplies, **Sup1** and **Sup2**, which are laboratory PSUs controlled by an analog reference voltage;
- one **internal** supply, SupInt, rated up to 2 A with no current limiter. Its range is 3–18 V on the VT7001, 3–30 V on the VT7001A and 3–59 V on the VT7101.

The supplies are routed to two outputs, **OUT1** and **OUT2**, each with an aux output, according to the **interconnection mode**. A typical wiring is OUT1 = clamp 30, OUT2 = clamp 15, GND1 = clamp 31.

**Channel order in the `.vtcfg`:** Out1, Out2, SupInt, Sup1, Sup2. The module channel carries the interconnection mode.

| Namespace | Variable | R/W | Meaning |
|---|---|---|---|
| Supply (SupInt/Sup1/Sup2) | `RefVoltage` | W | Target voltage (V) |
| Supply 1/2 | `MaxCurrent` | W | Current limit of the external PSU (A); needs `SetMaxCurrentMode`. Not the same variable as the output's `MaxCurrent` (R, measured maximum current): the namespace decides. |
| Supply 2 | `ReversePolarity` | W | Reverses the polarity of supply 2 |
| Supply | `ActVoltage` | R | Measured supply voltage |
| Supply | `StimulationRunning` | R | Waveform running |
| Output (OUT1/OUT2) | `Active` | W | `eVTSOutputMode`: 0 inactive, 1 active, −1 short circuit (`eVTSOutputModeShortCircuit`): connects the two lines of the differential output (OUT and its ground line) with each other |
| Output | `AuxActive` | W | Aux output |
| Output | `AvgVoltage`, `MinVoltage`, `MaxVoltage` | R | V. `AvgVoltage` is ERT-capable at 1 ms. |
| Output | `AvgCurrent`, `MinCurrent`, `MaxCurrent` | R | A. `AvgCurrent` is ERT-capable at 1 ms. Set the range with `SetMinCurrentMeasurementRange`. |
| all | `IsOffline` | R | |

**Functions:**
- `SetInterconnectionMode` (module, **MainTest only**)
- `SetRefVoltageMode(mode[, factor])` on the supply. Use the form **without** factor for the internal supply (factor is always 1) and the form **with** factor for Sup1/Sup2 (default 1.0).
- `SetMaxCurrentMode`
- `LoadWFVoltage`, `SetWFParams`, `Start/StopStimulation` on the supply, for voltage profiles such as a crank pulse
- `SetMinCurrentMeasurementRange(range)` on the outputs: sets the **lowest** range the automatic range switching may use (`eVTSCurrentMeasurementRange100uA` = all ranges, then `1mA`, `10mA`, `100mA`, `1A`, `10A`, `100A`). Ranges below it are not used, which avoids range changes during a switch-on peak but reduces accuracy for currents far below the chosen range.
- `ResetMinMax`, `SetIntegrationTime` on the outputs
- `vtsSerial*` for the 3 RS232 ports

**Interconnection modes:**

| Modes | Effect | Typical use |
|---|---|---|
| `SupInt`, `Sup1`, `Sup2` | One supply feeds both outputs | Clamps 30 and 15 switched separately from the same source |
| `SupIntSup1`, `SupIntSup2`, `Sup1SupInt`, `Sup1Sup2`, `Sup2SupInt`, `Sup2Sup1` (config strings `supint_sup1`, …) | Two independent supplies, `<A>` feeds OUT1 and `<B>` feeds OUT2 | Different voltages per clamp, battery-offset tests |
| `SupSeries` | Sup1 and Sup2 in series | Ground offset between two ECUs, superimposing a disturbance voltage |
| `SupParallel` | Sup1 and Sup2 in parallel | PSU plus buffer battery for high current peaks. Only allowed if the two voltages differ by less than 1 V. |

**Pitfalls:**
- **External supply factor:** factor = control voltage ÷ PSU output voltage, taken from the PSU datasheet. For example, 5 V control for a 50 V output gives 0.1. **A wrong factor can overdrive the PSU and damage the VT7001A/VT7101 input.**
- **Reverse polarity:** first set the control voltage to 0 V, then flip `ReversePolarity`, then set the voltage.
- **Grounding:** the VT7001 connects GND1 to AGND and AGND to DGND automatically. Do not also bridge them at the backplane. That would not cause damage, but the resulting ground loop degrades accuracy. With several VT7001/VT7101 in one system, the ground only needs to be connected at the first one.
- **Switching delay for `Active = −1`:** on transitions into or out of this state the module waits 100 ms between opening and closing the related relays, so the supply is not shorted by relay timing differences. Other `Active` changes take at most 25 ms. Set `[VT_System] EnableVT7001FastOutputSwitching=0` in `CAN.ini` to restore the old behavior if a test depends on it.
- The internal supply has no current limiter, so avoid a short circuit while it is active, unless `Active = −1` is the intended test.

## VT2710: Serial Interface Module

- **Piggy channels 1–4** hold PSI5 or SENT sensor piggies. Their variables:
  - `Capacitance` (0–127 nF) and `Resistance` (0–15.5 Ω) for line simulation
  - relays `RelaySensorPlus*`, `RelaySensorGnd*`, `RelaySentVdd*`, `RelayPsi5Current`, `RelaySentSpcPullup`
  - fault relays `RelayOpenSentVdd`, `RelayOpenEcuPlus`, `RelayOpenSensorPlus` (1 = open)
  - The sensor protocol itself is configured with **CANoe Option .Sensor**.
- **SPI 1/2, UART 1/2, RS-485 1/2, I²C 1/2, LVDS 1/2, DIO 1/2** channels:
  - RS-485 has `RelayTermination`.
  - I²C has `RelayPullup` (4.7 kΩ).
  - DIO has `DigitalInput1..8` and `DigitalOutput1..8`.
- **Module variables:** `RelaySwapBusBar1A/1B/2A/2B`, and the supply variables `InternalVoltage`, `Connector1VoltageSourceInternal`, `Connector1OutputInternalVoltageToPin`, `Connector2VoltageSourceInternal`, `Connector2OutputInternalVoltageToPin` (they look like write variables; they are probably the system-variable counterparts of the `.vtcfg` supply settings below, which is not confirmed).
- The channels SPI 1/2 (5, 6), UART 1/2 (7, 8) and LVDS 1/2 (13, 14) have **no** system variables apart from `IsOffline` (seen in practice).
- **`.vtcfg` module settings:**
  - `supply-voltage`, `supply-voltage-lvds`, `supply-voltage-lvds-enabled`
  - `lvds-connector-usage-1/2` (`fpga` or `canoe`)
  - `connectors[].pins[]`, with `used-for` (spi, i2c, dio, rs232, rs485, uart, fpga) and `dio-direction`
- The VT2710 always has a User FPGA. Vector examples: `VT2710SPIUserFPGA`, `VT2710I2CUserFPGA`, `VT2710SafeSPIMasterUserFPGA`.

## VT5201: Smart Charging Module

- Emulates the EV or the EVSE side of the charging interface: CP (control pilot), PP (proximity), and PLC through a piggy.
- `.vtcfg`: `smart-charging-mode: evse | ev | legacy`. **The mode changes the system variable names.** Legacy mode is compatible with the older VT797x modules.
- Example variables:
  - `MeasCPState` (0 = undefined, 1 = A … 6 = F)
  - `MeasDutyCycle`
  - `StimulationMode` (0 inactive, 1 constant, 2 PWM, 3 User FPGA)
  - `R1State` … `RcR6State` (resistor states), `Relay_K*`
- The VT5201 has **no channels in the system variables**: all variables are in the module namespace `VTS::<Module>::`. Further variables seen in practice (mode not identified, so they may depend on it):
  - W: `StimConstVoltage`, `StimVoltageHigh`, `StimVoltageLow`, `StimFrequency`, `StimDutyCycle`, `StimRiseTime`, `StimFallTime`, `ZcdStimMode`, `ZcdTermination`, `PWMMeasThreshold`, `PWMMeasTimeout`, `PWMOutputMode`, `Capacitance`, `Resistance`.
  - R: `MeasFrequency`, `MeasVoltageHigh`, `MeasVoltageLow`, `MeasPPVoltage`, `MeasRiseTime`, `MeasFallTime`, `MeasChargingCurrent`, `MeasExtPPResistance`, besides `MeasCPState` and `MeasDutyCycle`.
  - Relays `Relay_K*` exist for a subset of K numbers only (for example K1, K2, K6, K7, K22–K29), not for all of K1 to K85.
- Browse the exact names in the Symbol Explorer for the chosen mode.

## VT7900 / VT7900A: Extension Carrier for Application Boards

- Carries a custom or Vector VT78xx application board. The board's configuration is stored in an EEPROM on the board. CANoe reads it and **creates the system variables automatically**. Browse them in the Symbol Explorer after connecting.
- Add the module with *Add Application-specific Module*.
- Vector boards include the VT7820, VT7852 and VT7880. For example, the VT7820 has `RotationFreq`, `NumberOfTeeth`, `SensorSelect` and `OutputType`; `OutputType` and `RelaySwitch` must always match (`OutputType`: 0 = current, 1 = voltage). **Before changing either one, set `ActivateOutput` = 0 and open all output relays of that channel**, otherwise the VT7820 and connected hardware can be damaged (Vector KB0023603). More on application boards: `vt-system-hardware-application-board` skill.
- The VT7900A adds a User FPGA. Designing your own board is covered by the `vt-system-hardware-application-board` skill.
