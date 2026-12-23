# Digital and analog modules: VT2516, VT2848, VT2808, VT2812, VT2816, VT5838

R = read (a measurement value; it must be activated in the configuration), W = write.

## VT2516 / VT2516A: Digital Module

The VT2516 has 16 single-ended channels, rated ±40 V against ECU ground. Its dedicated V_batt and GND pins **must always be connected**. The signal is sampled every 50 µs.

**Channel variables**

| Variable | R/W | Meaning / range |
|---|---|---|
| `Cur`, `Avg` | R | Momentary and average voltage (V) |
| `CurBit` | R | Digital value (0/1) compared with the group threshold |
| `Bits` | R | Array of 20 samples at 50 µs; ERT-capable |
| `PWMFreq`, `PWMDC` | R | Measured PWM (Hz, %). Needs 3 edges per measurement window. |
| `InvertInput` | W | 0/1 |
| `GlitchFilterLength` | W | 0–10 µs |
| `DigitalOutput` | W | 0/1 |
| `PWMOutputFreq`, `PWMOutputDC` | W | 0.1–25000 Hz, 0–100 % |
| `PWMVoltageLow`, `PWMVoltageHigh` | W | 0–25 V |
| `PWMOutputUpdateMode` | W | 0 = auto, 1 = with new period, 2 = immediately |
| `WFPause`, `WFTimeIncrement` | W | Bitstream playback |
| `StimulationRunning` | R | 0/1 |
| `RelayOrgComponent`, `RelayLoadResistor`, `RelayVBatt`, `RelayGnd`, `RelayBusBar` | W | Relays (0/1) |
| `IsOffline` | R | |

**Module variables:** `RelayBusBarB` (−1 = GND, 0 = open, 1 = U_bat) and `RelaySwapBusBar`.

**Functions:**
- On the module: `SetThreshold1_8(V)` and `SetThreshold9_16(V)`, 0–25 V.
- Per channel: `SetCurveType` (Constant, PWM, BitStream, UserFPGA), `SetStimulationMode`, `SetPWMVoltageLow/High`, `SetPWMRepeats`, `LoadWFBitStream`, `SetWFParams`, `Start/StopStimulation`, `SetPWMMeasurementDuration`.
- Since CANoe 19: `SetPWMMeasurementAveragingActive` and `SetPWMMeasurementStartEdge`.

## VT2848: General-Purpose Digital I/O

The VT2848 has 48 channels, rated ≤60 V against ECU ground and up to 200 mA per output.

| Variable | Channels | R/W | Meaning |
|---|---|---|---|
| `CurBit`, `Bits` | all | R | Digital input |
| `DigitalOutput` | all | W | Constant output (0/1) |
| `PWMFreq`, `PWMDC` | 1–16 | R | PWM measurement |
| `PWMOutputFreq`, `PWMOutputDC` | 33–48 | W | PWM output, 0.1–200000 Hz |
| `WFPause`, `WFTimeIncrement` | 33–48 | W | Bitstream playback |
| `StimulationRunning`, `IsOffline` | all | R | |

**Functions:**
- Per channel: `SetOutputMode(eVTS2848OutputMode)` (Inactive, HighsideSwitch, LowsideSwitch, PushPull), `SetCurveType`, `LoadWFBitStream`, `SetWFParams`, `SetPWMRepeats`, `SetPWMStartDelay`, `SetPWMMeasurementDuration`, `Start/StopStimulation`.
- On the module: `SetOutputSource(eVTSOutputSourceGroupChannelsXToY, eVTSOutputSourceVBat|VExt)` selects the high-side source per group of 4 channels. `SetThreshold(eVTSThresholdGroup, V)` sets the threshold per group of 8 channels, 0–40 V.

**Pitfalls:**
- A constant output can change only about 500–1000 times per second because of transfer latency. For fast patterns, use a PWM or bitstream on channels 33–48, or the User FPGA.
- Choose the output mode that matches the ECU input. A push-pull output against an ECU pull-up is a short circuit.

## VT2808: Current/Voltage Measurement

The VT2808 has 8 channels. Each channel measures current with an internal shunt (1 mA to 20 A range) or an external shunt.

| Variable | R/W | Meaning |
|---|---|---|
| `CurVoltage`, `AvgVoltage`, `MinVoltage`, `MaxVoltage` | R | Voltage (V) |
| `CurCurrent`, `AvgCurrent`, `MinCurrent`, `MaxCurrent` | R | Current (A) |
| `RelayExternalShunt` | W | 0 = internal, 1 = external shunt |
| `ExternalShuntValue` | W | Ω |

**Module variables:** `RelayAGnd12/34/56/78` and `RelayComRef12/34/56/78`. These relays are switched per channel pair.

**Functions:** `SetMinCurrentMeasurementRange(eVTS2808CurrentMeasurementRange)` (0 = all ranges, 1 = 1 A, 2 = 20 A) and `ResetMinMax`.

## VT2812: Analog Output

The VT2812 has 12 outputs, −10 V to +28 V.

**Variables (per channel, as created by CANoe):** `Voltage` (W, −10 V to +28 V), `CurOutputVoltage` (R), `StimulationRunning` (R), `RelayGnd` and `RelayDGnd` (W), which tie line b to ground or DGND.

**Functions:** `SetStimulationMode`, `SetCurveType`, `Start/StopStimulation`, `SetTransferCycle`. The waveform variables (`WFPause`, ...) of the VT2816 are not listed for the VT2812 channels.

## VT2816 / VT2816A: General-Purpose Analog I/O

**Channels 1–12 (inputs):** `CurVoltage`, `AvgVoltage`, `RMSVoltage`, `MinVoltage`, `MaxVoltage`, `CurCurrent`, `AvgCurrent`, `RMSCurrent`, `MinCurrent`, `MaxCurrent` (all R).
- **Only the variables of the active measurement mode are updated.** Set the mode with `SetMeasurementMode(eVTS2816MeasurementMode)`: differential 60 V or 10 V, line A to GND 60 V or 10 V, or current ±5 A (channels 1–8 only).

**Channels 13–16 (outputs):**
- `Voltage` (W): −10 V to 28 V, at most 200 mA, one new value per ms.
- `RelayGnd` and `RelayDGnd` (W).
- `CurOutputVoltage` (R, updated at ≤100 Hz).
- `StimulationRunning` (R).
- Waveform parameters `WFPause`, `WFTimeIncrement`, `WFFactor`, `WFOffset`, `WFMin`, `WFMax` are available on channels 13–14 of the VT2816 and channels 13–16 of the VT2816A.

**Functions:** `SetOutputRange(eVTSOutputRangeZeroTo28V | PlusMinus10V)`, `SetStimulationMode`, `SetCurveType`, `LoadWFVoltage`, `SetWFParams`, `Start/StopStimulation`, `ResetMinMax`, `SetIntegrationTime`.

**Pitfall:** tie line b to a fixed potential with `RelayGnd` or `RelayDGnd`, or connect the ECU ground, whenever outputs are not used differentially.

## VT5838: Multi-I/O Module with User FPGA

The VT5838 has 8 differential analog inputs (16 bit, up to 3.2 MS/s), 14 analog outputs (±15 V switched by relays, or ±10 V), 16 digital I/O, 2× RS422, 2× LVDS and 2× 128 Mbit HyperRAM, plus IBC+.

**Variables:**
- `TriggerLevel1And2` … `TriggerLevel15And16` (±12 V) on the module channel.
- `GlitchFilterLength` on the DIO channels.
- All other variables are defined by the user FPGA project. See the `vt-system-hardware-user-fpga` skill.
