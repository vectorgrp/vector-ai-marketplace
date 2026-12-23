# VT System CAPL recipes

The channel and module names below (`PowerSupply`, `Clamp30`, `Stim_Ch1`, …) are placeholders. Replace them with the names from the `.vtcfg`. All snippets are written for a **test case or test function** in a test module or test unit, which is the MainTest context.

## Power the ECU (VT7001 internal supply)

```capl
testfunction PowerOn(double volt)
{
  sysvar::VTS::PowerSupply.SetInterconnectionMode(eVTSInterconnectionModeSupInt); // MainTest only
  sysvar::VTS::IntSupply.SetRefVoltageMode(eVTSRefVoltageModeConstant);
  @sysvar::VTS::IntSupply::RefVoltage = volt;
  @sysvar::VTS::Clamp30::Active = eVTSOutputModeActive;   // OUT1
  @sysvar::VTS::Clamp15::Active = eVTSOutputModeActive;   // OUT2
  // verify with a measurement value (must be activated in the configuration)
  if (TestWaitForSignalInRange(sysvar::VTS::Clamp30::AvgVoltage, volt - 0.3, volt + 0.3, 1000) != 1)
    testStepFail("PowerOn", "Clamp30 did not reach %.1f V", volt);
}
```

## External supplies with separate clamp 30/15 (VT7001, two supplies)

```capl
sysvar::VTS::PowerSupply.SetInterconnectionMode(eVTSInterconnectionModeSup1Sup2); // Sup1 -> OUT1, Sup2 -> OUT2
sysvar::VTS::PS30.SetRefVoltageMode(eVTSRefVoltageModeConstant, 0.1);  // factor = control V / output V of the PSU
sysvar::VTS::PS15.SetRefVoltageMode(eVTSRefVoltageModeConstant, 0.1);
@sysvar::VTS::PS30::RefVoltage = 13.5;
@sysvar::VTS::Clamp30::Active = eVTSOutputModeActive;
TestWaitForTimeout(500);
@sysvar::VTS::PS15::RefVoltage = 13.5;
@sysvar::VTS::Clamp15::Active = eVTSOutputModeActive;
```

## Crank pulse or voltage profile (VT7001 supply waveform)

```capl
sysvar::VTS::IntSupply.SetRefVoltageMode(eVTSRefVoltageModeAnalogWaveForm);
if (sysvar::VTS::IntSupply.LoadWFVoltage("Waveforms\\crank_iso16750.txt") != 0)   // MainTest only; relative to cfg
  testStepFail("Crank", "waveform could not be loaded");
sysvar::VTS::IntSupply.SetWFParams(0.001 /*s per point*/, 0 /*pause*/, 1 /*repeats*/);
sysvar::VTS::IntSupply.StartStimulation();
TestWaitForSignalMatch(sysvar::VTS::IntSupply::StimulationRunning, 0, 10000);         // wait until finished
sysvar::VTS::IntSupply.SetRefVoltageMode(eVTSRefVoltageModeConstant);
```

## Sensor voltage (VT2004)

```capl
sysvar::VTS::TempSensor.SetStimulationMode(eVTSStimulationModeVoltage);
sysvar::VTS::TempSensor.SetCurveType(eVTSCurveTypeConstant);
@sysvar::VTS::TempSensor::Voltage = 2.5;        // line b must be at a fixed potential (e.g. ECU ground)!
sysvar::VTS::TempSensor.StartStimulation();
```

## Resistive sensor (VT2004 decade resistor, e.g. NTC)

```capl
sysvar::VTS::NTC.SetStimulationMode(eVTSStimulationModeResistanceGreater); // R>: intermediate values while switching are >= target
sysvar::VTS::NTC.SetCurveType(eVTSCurveTypeConstant);
@sysvar::VTS::NTC::Resistor = 2300;             // ohm; -1 = infinite (open)
sysvar::VTS::NTC.StartStimulation();
```

## PWM input signal (VT2004 or VT2516)

```capl
sysvar::VTS::RPM_Sensor.SetStimulationMode(eVTSStimulationModeVoltage);   // VT2004 only
sysvar::VTS::RPM_Sensor.SetCurveType(eVTSCurveTypePWM);
sysvar::VTS::RPM_Sensor.SetPWMVoltageLow(0.0);
sysvar::VTS::RPM_Sensor.SetPWMVoltageHigh(5.0);
@sysvar::VTS::RPM_Sensor::PWMFreq = 100;        // VT2516: PWMOutputFreq / PWMOutputDC
@sysvar::VTS::RPM_Sensor::PWMDC   = 50;
sysvar::VTS::RPM_Sensor.SetPWMRepeats(0);       // endless
sysvar::VTS::RPM_Sensor.StartStimulation();
// ...
sysvar::VTS::RPM_Sensor.StopStimulation();
```

## Measure an ECU output PWM (VT1004)

```capl
sysvar::VTS::Load_Ch1.SetMeasurementMode(eVTSMeasurementModeDirect);
sysvar::VTS::Load_Ch1.SetPWMThreshold(6.0);                 // V, e.g. half of the supply voltage
sysvar::VTS::Load_Ch1.SetPWMMeasurementDuration(0.05);      // s; must contain >= 3 edges
// PWMFreq / PWMDC must be activated in the VT configuration
if (TestWaitForSignalInRange(sysvar::VTS::Load_Ch1::PWMDC, 45, 55, 1000) != 1)
  testStepFail("", "Duty cycle %.1f %% out of range", @sysvar::VTS::Load_Ch1::PWMDC);
```

## Electronic load (VT1004)

```capl
@sysvar::VTS::Lamp::IntLoadCurrent = 2.0;                   // A (0.1..10)
sysvar::VTS::Lamp.SetLoadMode(eVTSLoadModeCurrentControl);
@sysvar::VTS::Lamp::RelayIntLoadA = 1;                      // both relays switch together - always write both
@sysvar::VTS::Lamp::RelayIntLoadB = 1;
@sysvar::VTS::Lamp::RelayOrgLoad  = 0;                      // disconnect the original load
```

The load needs a minimum voltage to regulate, from about 3 V at 0.1 A up to about 7.5 V at 10 A. The thermal budget is about 30 W continuous for all channels together.

## Digital output with a bitstream (VT2848, channels 33–48)

```capl
sysvar::VTS::CrankSignal.SetOutputMode(eVTS2848OutputModePushPull);
sysvar::VTS::VT2848.SetOutputSource(eVTSOutputSourceGroupChannels33To36, eVTSOutputSourceVExt); // on the MODULE namespace
sysvar::VTS::CrankSignal.SetCurveType(eVTSCurveTypeBitStream);
sysvar::VTS::CrankSignal.LoadWFBitStream("Docs\\crank.txt");   // MainTest only, max 4096 bits
sysvar::VTS::CrankSignal.SetWFParams(0.00005, 0, 0);            // 50 us per bit, no pause, endless
sysvar::VTS::CrankSignal.StartStimulation();
```

## Fault injection

| Fault | Code |
|---|---|
| Open ECU output line (disconnect the original load) | `@sysvar::VTS::Lamp::RelayOrgLoad = 0;` |
| Short circuit between lines a and b (VT1004, VT2004) | `@sysvar::VTS::Lamp::RelayShortCircuit = 1;` |
| Short to ground or V_batt through a bus bar | Connect the bus bar to GND or V_batt in the wiring (or with a VT2516 `RelayBusBarB` on the module), then close `RelayBusBar1A` (etc.) on the channel. |
| VT2516 channel to GND / V_batt | `@sysvar::VTS::Dig_Ch1::RelayGnd = 1;` / `@...::RelayVBatt = 1;` |
| CAN-High to GND (VT6104) | `@sysvar::VTS::CAN1::RelayCANHigh = 2;` (0 = none, 1 = V_batt, 2 = GND) |
| Open CAN-High (VT6104, inverted logic) | `@sysvar::VTS::CAN1::RelayOpenHigh = 1;` |
| Short circuit between the two lines of a VT7001 output (`Active = −1`). Keep the supply at 0 V or inactive first; transitions into and out of this state take 100 ms | `@sysvar::VTS::Clamp30::Active = eVTSOutputModeShortCircuit;` |
| Undervoltage / overvoltage | Write `RefVoltage` on the supply channel |

Always undo the fault, for example with `TestWaitForVTSStateRestore("VTS", eVTSStateStart)`, even when the test fails. Put the restore in a common test function that runs at the end of each test case.

## React to a trigger (VT1004, in a node or test module)

```capl
on start
{
  // module-level trigger: channel 1 rising edge
  sysvar::VTS::Load.SetTriggerParams(eVTSTrigger1, 1, eVTSTriggerEdgeTypeRising);
  sysvar::VTS::Load.StartTrigger(eVTSTrigger1);
}

on sysvar_update sysvar::VTS::Load::Trigger1Event
{
  write("Edge at %.6f s", sysGetVariableTimeNS(this) / 1e9);  // hardware time stamp
}
```

## Hardware-independent helper (system variable interface)

```capl
// Works for every VT1004 channel (and derived types like IVT1004AChannel); pass e.g. sysvar::VTS::LowBeamLeft
void CheckOutputOn(sysvarIF::VTS::IVT1004Channel ch, double minV)
{
  // measurement values that are not activated return 0 via @ (see "Error codes" of system variable interfaces)
  if (@ch::Avg < minV)
    testStepFail("", "%s: output not active (%.2f V)", ch.Name, @ch::Avg);
}

void UseLowImpedance(sysvarIF::VTS::IVT1004Channel ch)
{
  if (ch.IsOfType(sysvarIF::VTS::IVT1004AChannel))            // runtime type check + cast
    ((sysvarIF::VTS::IVT1004AChannel)ch).SetImpedanceMode(eVTSImpedanceModeLow);
}
```

## Skip gracefully when a module is offline

```capl
if (@sysvar::VTS::Load_Ch1::IsOffline)
{
  testStepWarning("", "Load module offline - simulating measurement");
  @sysvar::VTS::Load_Ch1::Offline::Avg_Offline = 12.0;   // offline stimulation variable: <Value>_Offline in the channel's "Offline" namespace
}
```

## Run the code as a test unit (tested on a VT7001A)

A `.can` file with `export testcase` functions becomes a test unit through a `vtestunit.yaml` and a `vtesttree.yaml`. Preparation and completion functions of a test fixture must be declared with `export` and no return type (`export Prepare()`), otherwise the tree fails to generate with "Cannot find preparation method".

`MyPower.vtestunit.yaml`:

```yaml
version: 3.0.0

sequential-tests:
  - source-file-path: MyPower.vtesttree.yaml
  - source-file-path: MyPower.can
```

`MyPower.vtesttree.yaml`:

```yaml
version: 2.4.0

test-tree:
  - test-fixture: Power without load
    capl-preparation: PreparePower
    capl-completion: RestorePower
    elements:
      - capl-test-case: InternalSupply
        title: Internal supply 5 V on OUT1
```

`MyPower.can` (names from the `.vtcfg`: module `Power`, channels `Clamp30`, `Power_SupInt`):

```capl
export PreparePower()
{
  @sysvar::VTS::Clamp30::Active = eVTSOutputModeInactive;
}

export RestorePower()
{
  @sysvar::VTS::Power_SupInt::RefVoltage = 0;
  @sysvar::VTS::Clamp30::Active = eVTSOutputModeInactive;
  sysvar::VTS::Clamp30::AvgVoltage.SetTransferCycle(0.1);   // undo temporary cycle time
  sysvar::VTS::Clamp30.WaitForStateRestore(eVTSStateDefault);
  sysvar::VTS::Power_SupInt.WaitForStateRestore(eVTSStateDefault);
}

export testcase InternalSupply()
{
  if (sysvar::VTS::Power.SetInterconnectionMode(eVTSInterconnectionModeSupInt) != 0)
    testStepFail("Setup", "SetInterconnectionMode failed");
  sysvar::VTS::Power_SupInt.SetRefVoltageMode(eVTSRefVoltageModeConstant);
  @sysvar::VTS::Power_SupInt::RefVoltage = 5.0;
  @sysvar::VTS::Clamp30::Active = eVTSOutputModeActive;
  if (testWaitForSignalInRange(sysvar::VTS::Clamp30::AvgVoltage, 4.5, 5.5, 3000) == 1)
    testStepPass("Clamp30", "%.3f V", @sysvar::VTS::Clamp30::AvgVoltage);
  else
    testStepFail("Clamp30", "%.3f V", @sysvar::VTS::Clamp30::AvgVoltage);
}
```

Observed on the VT7001A with an open output: 4.988 V at 5 V set point. `Active` 0 → 1 with a 1 ms transfer cycle and 1 ms integration time reached the set point after 6 ms (the documented maximum switching latency is 25 ms). Writes in a test unit read back as the last written value, as documented. `testValidateEqual` does not exist; use `testValidate…` functions that exist in the CAPL test feature set, or an `if` with `testStepPass`/`testStepFail`.
