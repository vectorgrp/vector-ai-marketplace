# VT System CAPL functions and enumerations

Every function exists in two forms:

- **Method form:** `sysvar::VTS::<Target>.<Name>(args)`. This form is preferred.
- **Function form:** `vts<Name>("VTS::<Target>", args)`, for example `vtsSetLoadMode("VTS::Load_Ch1", eVTSLoadModeCurrentControl)`.

The target is a **channel** unless the table says *module* or *variable*.

**Return values:**

| Value | Meaning |
|---|---|
| 0 | OK |
| −1 | Error |
| −2 | Invalid namespace, or the command is not supported |
| −3 | Invalid parameter (for waveform loads: file error) |
| −4 | Not called in the MainTest context, so there is no acknowledgement (for waveform loads: transfer error) |
| −6 | Not supported by this module variant |

**"MainTest only"** means the call works only from a test case or test function of a test module or test unit. It does not work from event handlers or simulation nodes.

Signatures and ranges can differ between CANoe versions. If in doubt, check the CANoe help with the Vector AI Knowledge Server by searching for `vts<Name>`.

## General

| Function | Target | Notes |
|---|---|---|
| `SetTransferCycle(double s)` | *variable*, e.g. `sysvar::VTS::Ch::CurBit.SetTransferCycle(0.001)` | Allowed values: 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10 s. With ERT, 0.0002 and 0.0005 are also allowed. |
| `SetIntegrationTime(double s)` | *variable*, e.g. `...::Avg` | VT1004: 0.000128 and 0.001 (both Avg only), 0.01, 0.1, 1 s. For other modules, see the options in the configuration dialog. |
| `TestWaitForVTSStateRestore(char target[], eVTSState)` / `ns.WaitForStateRestore(eVTSState)` | channel, or `"VTS"` / `sysvar::VTS` for the whole system | `eVTSStateDefault` = 0, `eVTSStateStart` = 1. Test modules and test units only, since CANoe 15 SP3. |
| `vtsSetBackplaneRelay(dword bpIndex, dword closed)` | — (0-based backplane index) | VT8006A/VT8012A only. Returns −6 on older backplanes. |

## Load and measurement (VT1004, VT1004A, VT1104)

| Function | Notes |
|---|---|
| `SetLoadMode(eVTSLoadMode)` | Inactive / CurrentControl (uses `IntLoadCurrent`) / ResistanceControl (uses `IntLoadResistor`). Also close `RelayIntLoadA` **and** `RelayIntLoadB`. |
| `SetMeasurementMode(eVTSMeasurementMode)` | Direct (differential), Filtered (10 kHz), LineAToGnd, LineBToGnd |
| `SetImpedanceMode(eVTSImpedanceMode)` | High (default) / Low, for more accurate PWM measurement. VT1004A and VT1104 only. |
| `SetPWMThreshold(double V)` | VT1004 ±32 V, VT1004A ±40 V, VT1104 ±60 V |
| `SetPWMMeasurementDuration(double s)` | 0.01 to 60 s in 10 ms steps. Also available on VT2516 and VT2848. |
| `SetLoadControlTimeout(double s)` | 1 to 255 s; 0 means no timeout (the default) |
| `ResetMinMax()` | Resets `Min`, `Max`, `NumHigh` and `NumLow` |
| `SetTriggerParams(eVTSTrigger, eVTSTriggerSourceChannel, eVTSTriggerEdgeType)` | *module*. Each module has 8 triggers (`eVTSTrigger1..8`). |
| `SetTriggerParamsEx(eVTSTrigger, double minPulseWidth, double restartTime, dword preTriggers, dword restartTriggers, dword thresholdEventCount, dword extSettings /*eVTSTriggerType*/)` | *module*. `preTriggers` and `restartTriggers` are bit masks. |
| `StartTrigger(eVTSTrigger)` | *module*. Resets the event counter. Evaluate `VTS::<Module>::Trigger<n>Event` with `on sysvar_update` and `sysGetVariableTimeNS(this)`. |

## Stimulation (VT2004, VT2004A; also VT2516, VT2816, VT2848 and VT7001 where applicable)

| Function | Notes |
|---|---|
| `SetStimulationMode(eVTSStimulationMode)` | None, Voltage, Potentiometer (VT2004 channel 1 only), ResistanceGreater (`R>`), ResistanceLower (`R<`) |
| `SetCurveType(eVTSCurveType)` | Constant, PWM, AnalogWaveform (VT2004, VT2816), BitStream (VT2516, VT2848, VT2832), UserFPGA |
| `StartStimulation()` / `StopStimulation()` | Required for PWM, waveform and bitstream curve types. With the Constant curve type, the help's CAPL example only writes `Voltage`, but VT System Control and the .NET examples also start the stimulation. Call `StartStimulation()` after configuring in every case; it does no harm and matches the samples. |
| `SetPWMVoltageLow(double V)` / `SetPWMVoltageHigh(double V)` | VT2004 and VT2516 |
| `SetPWMResistanceLow(double Ω)` / `SetPWMResistanceHigh(double Ω)` | VT2004 in resistance mode |
| `SetPWMRepeats(dword n)` | 0 means unlimited |
| `SetPWMStartDelay(double s)` | 0 to 4 s |
| `LoadWFVoltage(char file[])` | **MainTest only.** The path is absolute or relative to the configuration. Used on VT2004, VT2816 and the VT7001 supplies. |
| `LoadWFResistance(char file[])` | **MainTest only.** VT2004. |
| `LoadWFBitStream(char file[])` | **MainTest only.** VT2516, VT2848, VT2832. Up to 4096 bits. |
| `SetWFParams(double timeIncrement, double pause, dword numOfRepeats)` | Form 1 |
| `SetWFParams(double timeIncrement, double pause, dword numOfRepeats, double startDelay, dword startPoint)` | Form 2. VT2004, VT2516A, VT2816, VT2848. |

`SetWFParams` ranges:

| Parameter | Range |
|---|---|
| `timeIncrement` (time per sample point) | VT7001: 1 µs to 65 ms. VT2004/VT2816 voltage: ±65 ms (negative plays the waveform backwards). Resistance `R>`: 0.5 to 65 ms. Resistance `R<`: 1 to 65 ms. VT2516: 2 µs to 65 ms. VT2516A/VT2848: ±65 ms. |
| `pause` | 0 to 4294 s |
| `numOfRepeats` | 0 means infinite |
| `startDelay` | 0 to 4 s |
| `startPoint` | 0 to 4096 |

## Digital (VT2516, VT2848)

| Function | Target | Notes |
|---|---|---|
| `SetThreshold1_8(double V)` / `SetThreshold9_16(double V)` | *module* (VT2516) | 0 to 25 V |
| `SetPWMMeasurementAveragingActive(long)` | channel (VT2516) | 0 = off, 1 = average over 2 periods. Since CANoe 19. |
| `SetPWMMeasurementStartEdge(long)` | channel (VT2516) | 0 = rising, 1 = falling. Since CANoe 19. |
| `SetOutputMode(eVTS2848OutputMode)` | channel (VT2848) | Inactive, HighsideSwitch, LowsideSwitch, PushPull |
| `SetOutputSource(eVTSOutputSourceGroup, eVTSOutputSource)` | *module* (VT2848) | Selects VExt or VBat for each group of 4 channels |
| `SetThreshold(dword group /*eVTSThresholdGroup*/, double V)` | *module* (VT2848) | 0 to 40 V for each group of 8 channels |

## Analog (VT2808, VT2812, VT2816)

| Function | Notes |
|---|---|
| `SetMeasurementMode(eVTS2816MeasurementMode)` | VT2816 channels 1–12: VoltageDifferential60V/10V, VoltageLineAToGnd60V/10V, Current (±5 A, channels 1–8 only). Only the variables of the active mode are updated. |
| `SetOutputRange(eVTSOutputRange)` | VT2816 outputs: ZeroTo28V or PlusMinus10V |
| `SetMinCurrentMeasurementRange(eVTS2808CurrentMeasurementRange)` | VT2808 |
| `ResetMinMax()` | VT2808, VT2816 |

## Relay matrix (VT2832)

| Function | Notes |
|---|---|
| `vtsSetOutputMask(char ns[], dword rowMask)` | Bits 0–3 are rows 1–4, bit 4 is the direct switch (channels 5–8). Used for PWM or bitstream switching with `SetCurveType`, `LoadWFBitStream`, `SetWFParams`, `SetPWMRepeats` and `SetPWMStartDelay`. |

## Power (VT7001, VT7001A, VT7101)

| Function | Target | Notes |
|---|---|---|
| `SetInterconnectionMode(eVTSInterconnectionMode)` | *module* | **MainTest only.** Selects which supply feeds OUT1 and OUT2. |
| `SetRefVoltageMode(eVTSRefVoltageMode)` | supply channel | Form 1, for the internal supply (factor 1) |
| `SetRefVoltageMode(eVTSRefVoltageMode, double factor)` | supply channel | Form 2, for an external supply. Factor = control voltage / output voltage; for example, a 50 V supply controlled with 5 V needs factor 0.1. **A wrong factor can overdrive the external supply.** |
| `SetMaxCurrentMode(dword mode, double factor)` / `SetMaxCurrentMode(dword mode)` | supply 1 or 2 | Control voltage = `MaxCurrent` × factor (default factor 1.0) |
| `SetMinCurrentMeasurementRange(eVTSCurrentMeasurementRange)` | output channel | |
| `LoadWFVoltage`, `SetWFParams`, `StartStimulation`, `StopStimulation` | supply channel | Voltage waveforms such as crank pulses. Requires `SetRefVoltageMode(eVTSRefVoltageModeAnalogWaveForm)`. |
| `ResetMinMax()`, `SetIntegrationTime()` | output channel | |

**VT7001 serial ports.** Real test code mostly uses the method form, e.g. `sysvar::VTS::Power1_Sup1.SerialConfigure(...)`, `.SerialOpen()`, `.SerialSend(...)`, `.SerialSetOnReceiveHandler("cb")`, `.SerialClose()`. There are 3 RS232 ports: `<Module>_Sup1`, `<Module>_Sup2` and the module channel. They support Rx/Tx only, without handshake, at 1200 to 38400 baud.

| Function | Notes |
|---|---|
| `vtsSerialConfigure(T, eVTSBaudRate, eVTSDataBits, eVTSStopBits, eVTSParity)` | Default is 1200 baud, 8N1 |
| `vtsSerialOpen(T)` / `vtsSerialClose(T)` | Wait about 10 ms after configure or open before sending |
| `vtsSerialSend(T, byte buf[], dword len)` / `vtsSerialReceive(T, byte buf[], dword size)` | |
| `vtsSerialSetOnSendHandler(T, "fn")`, `vtsSerialSetOnReceiveHandler(T, "fn")` | Callback signature: `void fn(byte buffer[], dword number)` |
| `vtsSerialSetOnErrorHandler(T, "fn")` | Callback signature: `void fn(dword flags)`, where `flags` is a combination of `eVTSSerialErrors` bits |

## Enumerations

| Enum | Values |
|---|---|
| `eVTSLoadMode` | 0 `eVTSLoadModeInactive`, 1 `eVTSLoadModeCurrentControl`, 2 `eVTSLoadModeResistanceControl` |
| `eVTSMeasurementMode` | 0 `...Direct`, 1 `...Filtered`, 2 `...LineAToGnd`, 3 `...LineBToGnd` |
| `eVTSImpedanceMode` | 0 High, 1 Low |
| `eVTSStimulationMode` | 0 `eVTSStimulationModeNone`, 1 `...Voltage`, 2 `...Potentiometer`, 3 `...ResistanceGreater`, 4 `...ResistanceLower` |
| `eVTSCurveType` | 0 `eVTSCurveTypeConstant`, 1 `...PWM`, 2 `...AnalogWaveform`, 3 `...BitStream`, 4 `...UserFPGA` |
| `eVTS2816MeasurementMode` | 0 VoltageDifferential60V, 1 VoltageDifferential10V, 2 VoltageLineAToGnd60V, 3 VoltageLineAToGnd10V, 4 Current |
| `eVTSOutputRange` | 0 ZeroTo28V, 1 PlusMinus10V |
| `eVTS2848OutputMode` | 0 Inactive, 1 HighsideSwitch, 2 LowsideSwitch, 3 PushPull |
| `eVTSOutputSourceGroup` | 0–11, one per group of four channels: `eVTSOutputSourceGroupChannels1To4`, `...Channels5To8`, … `...Channels45To48`. `SetOutputSource` is called on the **module** namespace. |
| `eVTSOutputSource` | 0 VExt, 1 VBat |
| `eVTSThresholdGroup` | 0–5, for channel groups 1–8 up to 41–48 |
| `eVTSOutputMode` (VT7001 `Active`) | 0 `eVTSOutputModeInactive`, 1 `...Active`, −1 `...ShortCircuit` (connects the two lines of the differential output with each other) |
| `eVTSInterconnectionMode` | 0 SupInt, 1 Sup1, 2 Sup2, 3 SupIntSup1, 4 SupIntSup2, 5 Sup1SupInt, 6 Sup1Sup2, 7 Sup2SupInt, 8 Sup2Sup1, 9 SupSeries, 10 SupParallel (only allowed if both inputs differ by less than 1 V). Single-supply modes (SupInt, Sup1, Sup2) feed both outputs. Two-supply modes (`<A><B>`) feed OUT1 from A and OUT2 from B. For example, with `Sup1Sup2`, supply 1 powers OUT1 (clamp 30) and supply 2 powers OUT2 (clamp 15). |
| `eVTSRefVoltageMode` | 0 Inactive, 1 Constant, 2 AnalogWaveForm |
| `eVTSMaxCurrentMode` | 0 Inactive, 1 Constant |
| `eVTSCurrentMeasurementRange` (VT7001) | 0 = all ranges (auto, 100 µA) up to 6 = 100 A |
| `eVTS2808CurrentMeasurementRange` | 0 all (50 mA), 1 1 A, 2 20 A |
| `eVTSState` | 0 `eVTSStateDefault`, 1 `eVTSStateStart` |
| Triggers | `eVTSTrigger1..8`. `eVTSTriggerSourceChannel`: 0 Inactive, 1–4. `eVTSTriggerEdgeType`: 0 Rising/High, 1 Falling/Low. `eVTSTriggerType`: 0 Edge, 1 Level. |
| Serial | `eVTSBaudRate1200` … `eVTSBaudRate38400`; `eVTSParityNone`, `eVTSParityOdd`, `eVTSParityEven`; `eVTSDataBitsSeven`, `eVTSDataBitsEight`; `eVTSStopBitsOne`, `eVTSStopBitsTwo` |

Notes:
- For current control pass `eVTSLoadModeCurrentControl` to `vtsSetLoadMode`. `eVTSLoadModeResistanceControl` selects resistance control.
- `SetWFParams` has a function form (`vtsSetWFParams(...)`) and a method form on the channel sysvar. Don't mix their parameter lists.

## Waveform and bitstream files

- **Analog waveforms** (`LoadWFVoltage`, `LoadWFResistance`) are text files with one sample point per line. A line of the form `value; n` inserts n interpolated points between this point and the next. `//` starts a comment.
  ```text
  // crank pulse, values in V
  12.0; 99
  6.0; 49
  8.0; 199
  12.0
  ```
- **Bitstreams** (`LoadWFBitStream`) are a string of `0` and `1`. Spaces, line breaks and `//` comments are allowed. The maximum is 4096 bits.
- In standalone mode, register waveform files as *User Files* so they are transferred to the RT device.
