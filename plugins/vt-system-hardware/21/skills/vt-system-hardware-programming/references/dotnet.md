# VT System .NET API (`Vector.CANoe.VTS`)

- **Assembly:** `Vector.CANoe.VTS.dll`. New .NET test modules reference it automatically. .NET 8+ is supported from CANoe 19.
- **Usings:** `using Vector.CANoe.VTS;`, plus `Vector.CANoe.TFS` for reports and `Vector.CANoe.Threading` for waits.
- **Entry point:** `IVTSystem vts = VTSystem.Instance;`

## Lookup

```csharp
IVTSystem vts = VTSystem.Instance;
IVT7001               power    = vts.GetModule("PowerSupply") as IVT7001;
IVT7001SupplyInternal intSup   = vts.GetChannel("IntSupply") as IVT7001SupplyInternal;
IVT7001Channel        clamp30  = vts.GetChannel("Clamp30") as IVT7001Channel;
IVT2004Channel        stim     = vts.GetChannel<IVT2004Channel>("Stimulus_Ch1");   // generic form
IVT1004Channel        load     = vts.GetChannel("Load_Ch1") as IVT1004Channel;
```

- **Collections:** `vts.Modules`, `vts.Channels`, `vts.ModuleNames`, `vts.ChannelNames`. Each channel has a `ParentModule`.
- **Whole-system restore:** `vts.WaitForStateRestore(StateTypes.Start)` or `StateTypes.Default` (the enum is `StateTypes`).
- `vts.ModuleNames` lists the **module** names only (for example `VT6104_1`, `Power`); `vts.ChannelNames` lists the channel names without the module channels. `vts.GetChannel("X").ParentModule.Name` returns the module name.

## Values are objects

Every system variable is exposed as a value object with these members:

| Member | Meaning |
|---|---|
| `.Value` | read or write the value |
| `.IsAvailable` | `false` if the measurement value is not activated |
| `.TransferCycle` | transfer cycle of a measurement value |
| `.IntegrationTime` | integration time of a measurement value |

```csharp
stim.SetStimulationMode(StimulationMode.Voltage, CurveType.Constant);   // .NET: mode AND curve type in one call
stim.Voltage.Value = 5.0;
stim.StartStimulation();
Vector.CANoe.Threading.Execution.Wait(100);
if (Math.Abs(5.0 - load.Cur.Value) > 0.5)
    Vector.CANoe.TFS.Report.TestStepFail("Wrong voltage " + load.Cur.Value);

load.Avg.IntegrationTime = 1.0;
load.CurBit.TransferCycle = 0.001;
```

Modes that CAPL sets through functions are properties in .NET:

```csharp
power.InterconnectionMode.Value = InterconnectionMode.SupInt;
intSup.SetRefVoltageMode(RefVoltageMode.Constant);                 // external supply: SetRefVoltageMode(RefVoltageMode.Constant, 0.1)
intSup.RefVoltage.Value = 12.0;
clamp30.Active.Value = OutputMode.Active;
load.LoadMode.Value = LoadMode.CurrentControl;
load.MeasurementMode.Value = MeasurementMode.LineAToGnd;
vt2848.OutputSource1To4.Value = OutputSource.VExt;                 // IVT2848 module
vt2816Out.OutputRange.Value = OutputRange.ZeroTo28V;      // enum members: ZeroTo28V, PlusMinus10V
```

Waveforms:

```csharp
stim.SetStimulationMode(StimulationMode.Voltage, CurveType.AnalogWaveform);
stim.LoadWFVoltage("Waveforms\\ramp.txt");
stim.SetWFParams(0.001, 0.0, 1);
stim.StartStimulation();
```

VT7001 serial ports raise the events `OnSerialSentEvent`, `OnSerialReceivedEvent` and `OnSerialErrorEvent`.

## Interfaces (selection)

| Module | Interfaces |
|---|---|
| VT1004 / VT1104 | `IVT1004`, `IVT1004Channel`, `IVT1104`, `IVT1104Channel`, `IVT1x04`, `IVT1x04Channel` |
| VT2004 | `IVT2004Channel`, `IVT2004PotiChannel` (channel 1) |
| VT2516 | `IVT2516Channel` |
| VT2710 | `IVT2710PiggyChannel`, `…SpiChannel`, `…UartChannel`, `…Rs485Channel`, `…I2CChannel`, `…LvdsChannel`, `…DioChannel` |
| VT2808 / VT2812 | `IVT2808`, `IVT2812` |
| VT2816 | `IVT2816`, `IVT2816A`, `IVT2816MeasurementChannel`, `IVT2816CurrentMeasurementChannel`, `IVT2816StimChannel`, `IVT2816WFStimChannel` |
| VT2820 | `IVT2820Channel`, `IVT2820BusBarChannel` |
| VT2828 / VT2832 | `IVT2828`, `IVT2832SwitchChannel` |
| VT2848 | `IVT2848`, `IVT2848PWMMeasurementChannel`, `IVT2848PWMStimChannel` |
| VT5201 | `IVT5201EvMode`, `IVT5201EvseMode`, `IVT5201LegacyMode` |
| VT5838 | `IVT5838`, `IVT5838Channel`, `IVT5838AInChannel`, `IVT5838AOutChannel`, `IVT5838DIOChannel` |
| VT6104 / VT6204 / VT6306 | `IVT6104`, `IVT6104Channel`, `IVT6204`, `IVT6204Channel`, `IVT6306`, `IVT6306Channel`, `IVT6306ResistorChannel` |
| VT7001 / VT7101 | `IVT7001`, `IVT7001Channel`, `IVT7001SupplyInternal`, `IVT7001SupplyExternal`, `IVT7001Supply1`, `IVT7001Supply2`, `IVT7001Supply`; the same names with `7101`; and the shared `IVT7x01`, `IVT7x01Channel`, `IVT7x01Supply`, `IVT7x01SupplyInternal`, `IVT7x01SupplyExternal`, `IVT7x01Supply1`, `IVT7x01Supply2` |
| VT7900 | `IVT7900` |

The names above were checked with a compile test and by reading `Vector.CANoe.VTS.dll`. There is also `I`/`IVT2704Channel`. The full list is in the CANoe .NET API help under the `Vector.CANoe.VTS` namespace. Search the Vector AI Knowledge Server with `programming_apis: [".net"]`.

## Exceptions

| Exception | Cause |
|---|---|
| `VTModuleNotFoundException` / `VTChannelNotFoundException` | wrong name |
| `VTValueAccessException` | the value is not activated in the VT configuration (checked: reading `AvgVoltage.Value` of a channel without that active value throws it, and `.IsAvailable` is `false`) |
| `VTValueNotFoundException` | the value does not exist on this module or channel |
| `VTFunctionCallException` | the hardware call failed |
| `VTSystemException` | base class of all exceptions above: catch it last |

## Waiting

Use `Vector.CANoe.Threading.Execution.Wait(ms)`, or the TFS wait functions. Never use `Thread.Sleep`.

## Run it as a test unit (tested on a VT7001A)

Put the C# class in a `.cs` file and list it, with a tree file, in a `vtestunit.yaml`. Test cases are `public static` methods with `[Export]` and `[TestCase]` inside a `[TestClass]`; the tree references them as `dotnet-test-case`:

```yaml
# MyPower.vtestunit.yaml
version: 3.0.0
sequential-tests:
  - source-file-path: MyPower.vtesttree.yaml
  - source-file-path: MyPower.cs
```

```yaml
# MyPower.vtesttree.yaml
version: 2.5.0
test-tree:
  - dotnet-test-case: InternalSupply
    title: Internal supply 5 V on OUT1
```

A complete example is `examples/vt7001-check/VT7001Net.cs`. Observed on the VT7001A with an open output: 4.977 V at a 5 V set point; `clamp30.Active.Value` reads back as the enum member (`Active`); `AvgVoltage.TransferCycle` is `0.1` and `IntegrationTime` is `0.01` (seconds) for the values activated in the example `.vtcfg`. Restore the outputs in a `finally` block so that a failed assertion does not leave the supply on.
