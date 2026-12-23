---
name: vt-system-hardware-programming
description: 'Write CAPL and .NET (C#) code and CANoe test cases that control the Vector VT System: VTS:: system variables, vts* functions and sysvar methods (SetStimulationMode, SetCurveType, SetLoadMode, SetInterconnectionMode, LoadWFVoltage, SetWFParams, ...), waveforms and bitstreams, fault injection with relays, power supply control, measurement waits and state restore. Use when generating or reviewing code that stimulates, measures, or switches relays on VT modules.'
argument-hint: 'What should the code do with which VT System channels?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Programming the VT System (CAPL / .NET)

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md).

CANoe represents every VT System channel as a **system variable namespace** `VTS::<ChannelName>`, and every module as `VTS::<ModuleName>`. The names come from the VT System configuration (see the `vt-system-hardware-configuration` skill).

There are two ways to control the hardware:
- **Values** (system variables): measurement values are read, and relays, levels, frequencies and set points are written.
- **Functions**: modes and settings that are not plain values, such as stimulation mode, curve type, load mode, waveforms and interconnection.

For general CAPL syntax and test-case structure, use the CAPL coding skill of canoe-core (`canoe-capl-coding`). For .NET, use `canoe-csharp-coding`.

## Procedure

1. **Resolve the names.** Read the `.vtcfg` (or ask the user) to learn the channel and module names and the module type behind each name. Never guess `VTS::` paths: an unknown namespace is a compile error, and a wrong channel switches the wrong hardware.
2. **Look up the module's values and functions** in the `vt-system-hardware-module-reference` skill. Check the value range, whether the value is read (R) or write (W), and whether it has to be **activated** in the configuration before it is transferred.
3. **Write the code** following the rules below and the recipes in [references/recipes.md](references/recipes.md). Function signatures and enums are in [references/capl-functions.md](references/capl-functions.md). For .NET, use [references/dotnet.md](references/dotnet.md).
4. **Compile.** With the CANoe MCP server, compile and fix any errors. While editing a single file, use the per-node compile functions (`Compile` on a simulation node or application model, `CompileTestUnit` on a test unit); they compile only that node. Use `Configuration_CompileAll` for the final check of the whole configuration. The functions are described in the CANoe API documentation (Vector AI Knowledge Server).
5. **Don't run tests on real hardware without consent.** The code switches real relays and power, possibly on a real ECU.

## Core rules

- **Method syntax is preferred:** `sysvar::VTS::Stim_Ch1.SetCurveType(eVTSCurveTypePWM);`. The namespace is checked at compile time. The equivalent function syntax is `vtsSetCurveType("VTS::Stim_Ch1", eVTSCurveTypePWM);`. It takes the target as a string, which is useful for computed names.
- **Value access** uses `@sysvar::VTS::<Channel>::<Value>`:
  - write: `@sysvar::VTS::Clamp30::Active = 1;`
  - read: `x = @sysvar::VTS::Load_Ch1::Avg;`
- **Use the enum names** (`eVTSStimulationModeVoltage`), not magic numbers. Vector samples often use numbers such as `SetStimulationMode(1)`, but names are self-documenting.
- **Check return values.** 0 means OK. −1 is an error. −2 means an invalid or unsupported namespace. −3 means an invalid parameter. −4 means the call was not made in the **MainTest context**: it may have succeeded, but CANoe could not wait for the acknowledgement. −6 means the module variant does not support the call.
- **MainTest context only.** `LoadWFVoltage`, `LoadWFResistance`, `LoadWFBitStream` and `SetInterconnectionMode` only work from a test case or test module's MainTest. They do not work from `on sysvar`/`on key` handlers or from simulation nodes. `TestWaitForVTSStateRestore` is also only available in test modules and test units.
- **Reading a write variable returns the last value written**, not the hardware state. This held for writes made from CAPL and .NET test code. If the read-back is 0 although you wrote 1, check the context first: in one test the same write made through the CANoe MCP tool `Symbols_SetSymbolValue` (an external tool, not the test code) read back as 0 while the write from a test module read back correctly. Also check that the namespace is the intended channel and that the module is online (`IsOffline`). Verify the hardware state with a measurement value. To verify the hardware state, read a measurement value (for example `CurVoltage`, `Avg` or `ActVoltage`).
- **Measurements need activation.** A read value (`Avg`, `PWMFreq`, `AvgCurrent`, …) only updates if it is activated in the VT System configuration. Its cycle time and integration time come from there. You can change them temporarily with `SetTransferCycle` / `SetIntegrationTime`, but restore the defaults at the end of the test.
- **Allow settling time.** After changing a stimulus, wait at least one cycle time plus the integration time before you evaluate. Better still, wait for a condition instead of a fixed `TestWaitForTimeout`: `TestWaitForSignalInRange(sysvar::VTS::Load_Ch1::Avg, 11.5, 12.5, 2000)`, `TestWaitForSignalOutsideRange`, `TestJoinSignalInRange` together with `TestWaitForAllJoinedEvents`, or `on sysvar_update` in nodes. The wait functions return 1 when the condition is met and 0 on timeout.
- **Settings order for stimulation:**
  1. `SetStimulationMode` (Voltage, Resistance, Poti)
  2. `SetCurveType` (Constant, PWM, AnalogWaveform, BitStream, UserFPGA)
  3. parameters such as the PWM levels, `Voltage` or the waveform plus `SetWFParams`
  4. `StartStimulation`
  5. `StopStimulation` at the end
- **Relays that are physically coupled** must always be written together:
  - VT1004 `RelayIntLoadA` and `RelayIntLoadB`
  - VT2004 (non-A) `RelayBusBar2A` and `RelayBusBar2B`, and `RelaySwapBusBar1A` and `RelaySwapBusBar1B`
  - VT6104/VT6204 `RelaySwapBusBarA` and `RelaySwapBusBarB`
- **Inverted relays.** On the VT6104, VT6204 and VT6306, the `RelayOpen*` relays are closed by default. Writing **1 opens** the line.
- **Time stamps.** VT values carry hardware time stamps. Use `sysGetVariableTimeNS(sysvar::VTS::X::Y)` when you need the time of the measurement rather than the time the event was processed.
- **Clean up.** At the end of every test case, bring the hardware back to a known state. `TestWaitForVTSStateRestore("VTS", eVTSStateStart)` restores the whole VT System. The method form is `sysvar::VTS.WaitForStateRestore(eVTSStateStart)`, and a single channel is restored with `sysvar::VTS::Load_Ch1.WaitForStateRestore(eVTSStateDefault)`. The start state is user-defined and saved in VT System Control; the default state is system-defined. The restore stops stimulation and power first, then sets the relays, and takes a few ms per channel. Check that this order has no unwanted effect on the DUT, such as a short voltage interruption.
- **Keep code independent of the hardware layout.** Pass channels as parameters using system variable interfaces instead of hard-coding names:
  ```capl
  void CheckLoadCurrent(sysvarIF::VTS::IVT1004Channel ch, double expectedA)
  {
    if (abs(@ch::Current - expectedA) > 0.1) testStepFail("", "%s: %.2f A", ch.Name, @ch::Current);
  }
  // CheckLoadCurrent(sysvar::VTS::LowBeamLeft, 4.5);
  ```
- **Constraint violations** configured in the VT System also make the call fail, typically with −3, and an error is written to the Write window. Treat −3 as a possible safety block, not only as a typo.
- **Module identity.** `@sysvar::VTS::<Module>::HwInfos::SerialNumber` and `HwInfos::HardwareRevision` identify the actual hardware. They are useful to assert that the test runs on the expected rack.
- **Offline modules.** `@sysvar::VTS::<Ch>::IsOffline` is 1 for offline modules. Their measurement values can be simulated by writing `VTS::<Ch>::Offline::<Value>_Offline`. Use this for dry runs without hardware.

## Safety

- The VT System switches real ECU power (VT7001 outputs, VT1004 loads up to 10 A, relays rated 16 A continuous). A wrong relay or supply setting can damage the ECU or the modules. Mention the risks when you generate code for short circuits, reverse polarity or overvoltage.
- **VT7820 application board (VT7900):** `OutputType` and `RelaySwitch` must always have the same value. Before you change either one, write `ActivateOutput = 0` and open all output relays of that channel, then set both values, then activate the output again. See the `vt-system-hardware-application-board` skill.
- Use constraints in the VT configuration, or explicit guards in the code, for dangerous combinations. For example, never close a short-circuit relay while a supply output is active unless the test explicitly requires it.

## References

- [references/capl-functions.md](references/capl-functions.md): all `vts*` CAPL functions with parameters, plus the enumerations.
- [references/recipes.md](references/recipes.md): tested patterns for power, PWM, waveforms, bitstreams, load, fault injection and triggers.
- [references/dotnet.md](references/dotnet.md): the `Vector.CANoe.VTS` .NET API.
- [examples/vt7001-check/](examples/vt7001-check/README.md): a complete, verified test unit (CAPL and C#) for a VT7001A. Read it as a template for module lookup, activated values, latency checks and safe output handling.
- Module variables: `vt-system-hardware-module-reference` skill.
- CANoe help (Vector AI Knowledge Server): search for "VT System CAPL Functions", "vts<FunctionName>", or "VT System .NET".
