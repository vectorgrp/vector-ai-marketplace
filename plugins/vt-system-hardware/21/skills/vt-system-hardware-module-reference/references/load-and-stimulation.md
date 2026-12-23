# VT1004/VT1104 (load & measurement) and VT2004 (stimulation)

R = read (measurement; must be activated in the configuration), W = write.

## VT1004 / VT1004A / VT1104 — Load and Measurement Module

The module has 4 two-wire channels (lines a/b) connected to ECU **outputs**. It samples at 250 kS/s. The measurement ranges are VT1004 ±32.7 V, VT1004A ±40 V and VT1104 ±60 V. The VT1004A and VT1104 also have a low-impedance mode that makes PWM measurement more accurate.

### Channel variables

| Variable | R/W | Meaning / range |
|---|---|---|
| `Cur` | R | Momentary voltage (V). ERT-capable. |
| `Avg` | R | Average voltage (V). ERT-capable at 128 µs or 1 ms integration. |
| `RMS` | R | RMS voltage (V) |
| `Min`, `Max` | R | Minimum/maximum voltage (V). Updated only when the value changes. Reset with `ResetMinMax()`. |
| `PWMFreq`, `PWMDC` | R | PWM frequency (Hz) and duty cycle (%) |
| `PWMHigh`, `PWMLow` | R | PWM high and low level (V) |
| `NumHigh`, `NumLow` | R | Number of high/low samples at 50 MHz since `ResetMinMax` |
| `Avg128us` | R | Array of 10 averages at 100 µs spacing (index 9 = newest) |
| `CurBit` | R | Momentary digital value (0/1), relative to the PWM threshold |
| `Bits` | R | Array of 20 samples at 50 µs spacing (index 19 = newest) |
| `Current` | R | Current in the internal load (A) |
| `RelayOrgLoad` | W | Connect the original load (0 = open, 1 = closed) |
| `RelayShortCircuit` | W | Short circuit between lines a and b |
| `RelayIntLoadA`, `RelayIntLoadB` | W | Internal load. **One physical relay: writing 1 to either closes it, and it opens only when both are 0. Always write both.** |
| `RelayBusBar1A`, `RelayBusBar1B`, `RelayBusBar2A`, `RelayBusBar2B` | W | Connect line a or b to bus bar 1 or 2 |
| `IntLoadResistor` | W | Resistance for ResistanceControl, 1.5–1000 Ω |
| `IntLoadCurrent` | W | Current for CurrentControl, 0.1–10 A |
| `IsOffline` | R | Offline flag |

### Module variables

| Variable | R/W | Meaning |
|---|---|---|
| `RelaySwapBusBar1A`, `RelaySwapBusBar1B`, `RelaySwapBusBar2A`, `RelaySwapBusBar2B` | W | Swap the bus bar connections |
| `Trigger1Event` … `Trigger8Event` | R | Trigger event. The time stamp of the value marks the moment of the event. |
| `Trigger1EventCount` … | R | Number of trigger events |

### Functions

`SetLoadMode`, `SetMeasurementMode`, `SetImpedanceMode` (A variants / VT1104), `SetPWMThreshold`, `SetPWMMeasurementDuration`, `SetLoadControlTimeout`, `ResetMinMax`, `SetIntegrationTime`, `SetTransferCycle`, and on the module `SetTriggerParams`, `SetTriggerParamsEx` and `StartTrigger`. Details are in the `vt-system-hardware-programming` skill.

### Limits and pitfalls

- **Relays:** 16 A continuous, 30 A for up to 10 s. Switching under load is limited to 25 A at ≤18 V and 8 A at ≤32 V.
- **Internal load regulation:** the load needs a minimum voltage that rises roughly linearly from 3 V at 0.1 A to 7.5 V at 10 A.
- **Thermal budget:** about 30 W continuous for all 4 channels together, and 120 W peak for about 2 s. On overtemperature, or on a negative voltage at the internal load, the module falls back to its basic state and the **measurement is stopped** (notification 52-0037).
- **Integration windows** are sliding and recomputed every 1/10 of their length. `SetIntegrationTime` accepts 0.000128 and 0.001 s (Avg only), and 0.01, 0.1 or 1 s.
- **PWM measurement** needs at least 3 edges within the measurement duration. Otherwise it reports 0 % or 100 %.

## VT2004 / VT2004A — Stimulation Module

The module has 4 two-wire channels connected to ECU **inputs**. It can simulate a sensor with a voltage, a resistor decade, or a potentiometer (channel 1). The limits below are for the VT2004A; values in parentheses are for the old VT2004.

### Channel variables

| Variable | R/W | Meaning / range |
|---|---|---|
| `Voltage` | W | 0–40 V (0–27 V). Resolution 2.5 mV, max. 150 mA, new value at most every 1 ms. |
| `Resistor` | W | Ω. Channels 1–3: 10–150000. Channel 4: 1–250000. −1 = infinite. |
| `Poti` | W | 0–100 %, **channel 1 only** |
| `PWMFreq`, `PWMDC` | W | 0.1–25000 Hz and 0–100 % |
| `PWMVoltageLow`, `PWMVoltageHigh` | W | PWM levels in V (voltage mode) |
| `PWMResistanceLow`, `PWMResistanceHigh` | W | PWM levels in Ω (resistance mode) |
| `WFPause` | W | 0–4294 s pause between waveform repetitions |
| `WFTimeIncrement` | W | −0.065 to +0.065 s per sample point. 0 freezes playback; a negative value plays the waveform backwards. |
| `WFFactor`, `WFOffset` | W | Output = curve value × factor + offset (factor 0–25, offset ±32) |
| `WFMin`, `WFMax` | W | Clamp limits for waveform output (V) |
| `RelayOrgSensor` | W | Connect the original sensor |
| `RelayShortCircuit` | W | Short circuit between lines a and b |
| `RelayBusBar1A`, `RelayBusBar1B`, `RelayBusBar2A`, `RelayBusBar2B` | W | Bus bar relays. **On the old VT2004, 2A and 2B are one physical relay, so write both.** |
| `StimulationRunning` | R | 0/1 |
| `CurVoltage` | R | Voltage currently being output (≤100 Hz update). **Not valid in potentiometer mode.** |
| `CurResistance` | R | Current decade value in Ω. 4294967295 when the decade is inactive. |
| `IsOffline` | R | Offline flag |

### Module variables

`RelaySwapBusBar1A` (0 = 1A, 1 = 1B), `RelaySwapBusBar1B`, `RelaySwapBusBar2A` and `RelaySwapBusBar2B`, plus `IsOffline`. CANoe creates all four swap relays for the VT2004. On the old VT2004, 1A and 1B are one relay, so switch both.

### Functions

`SetStimulationMode` (Voltage, Potentiometer, ResistanceGreater `R>`, ResistanceLower `R<`), `SetCurveType` (Constant, PWM, AnalogWaveform, UserFPGA), `StartStimulation`/`StopStimulation`, `SetPWMVoltageLow/High`, `SetPWMResistanceLow/High`, `SetPWMRepeats`, `SetPWMStartDelay`, `LoadWFVoltage`, `LoadWFResistance`, `SetWFParams`.

### Pitfalls

- **Voltage output is always relative to line b, so line b must be tied to a fixed potential** (for example ECU ground). Without that, no voltage is output. Each line must stay within ±40 V (±32 V) of ECU ground.
- **Resistor decade:** switching takes ≤500 µs and the decade handles at most 3 W. Tolerance is ±2 % or ±2 Ω (±10 % in the extended range). `R>` and `R<` control whether intermediate values during switching lie above or below the target, which matters for ECUs that detect short or open circuits.
- **Potentiometer mode** outputs a fraction (`Poti` %) of the reference voltage applied by the ECU. It is available on channel 1 only.
