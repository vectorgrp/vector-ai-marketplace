using System;
using System.Linq;
using Vector.CANoe.TFS;
using Vector.CANoe.Threading;
using Vector.CANoe.VTS;

[TestClass]
public class VT7001NetTests
{
  [Export]
  [TestCase]
  public static void LookupAndCollections()
  {
    IVTSystem vts = VTSystem.Instance;
    Report.TestStep("Modules: " + string.Join(", ", vts.ModuleNames));
    Report.TestStep("Channels: " + string.Join(", ", vts.ChannelNames));

    IVT7001 power = vts.GetModule("Power") as IVT7001;
    IVT7001SupplyInternal intSup = vts.GetChannel("Power_SupInt") as IVT7001SupplyInternal;
    IVT7001Channel clamp30 = vts.GetChannel("Clamp30") as IVT7001Channel;
    IVT7001Channel clamp30Generic = vts.GetChannel<IVT7001Channel>("Clamp30");

    if (power != null && intSup != null && clamp30 != null && clamp30Generic != null)
      Report.TestStepPass("Lookup returned IVT7001, IVT7001SupplyInternal and IVT7001Channel");
    else
      Report.TestStepFail("Lookup failed: power=" + (power != null) + " intSup=" + (intSup != null) + " clamp30=" + (clamp30 != null));

    if (clamp30 != null)
      Report.TestStep("ParentModule of Clamp30: " + clamp30.ParentModule.Name);
  }

  [Export]
  [TestCase]
  public static void Exceptions()
  {
    IVTSystem vts = VTSystem.Instance;
    try { vts.GetChannel("DoesNotExist"); Report.TestStepFail("no exception for unknown channel"); }
    catch (VTChannelNotFoundException) { Report.TestStepPass("VTChannelNotFoundException for unknown channel"); }
    catch (Exception e) { Report.TestStepFail("unexpected " + e.GetType().Name); }

    try { vts.GetModule("DoesNotExist"); Report.TestStepFail("no exception for unknown module"); }
    catch (VTModuleNotFoundException) { Report.TestStepPass("VTModuleNotFoundException for unknown module"); }
    catch (Exception e) { Report.TestStepFail("unexpected " + e.GetType().Name); }

    IVT7001Channel clamp15 = vts.GetChannel("Clamp15") as IVT7001Channel;
    Report.TestStep("Clamp15.AvgVoltage.IsAvailable = " + clamp15.AvgVoltage.IsAvailable + " (not activated in the .vtcfg)");
    try { double v = clamp15.AvgVoltage.Value; Report.TestStepFail("no exception, value " + v); }
    catch (VTValueAccessException) { Report.TestStepPass("VTValueAccessException for a value that is not activated"); }
    catch (Exception e) { Report.TestStepFail("unexpected " + e.GetType().Name + ": " + e.Message); }
  }

  [Export]
  [TestCase]
  public static void ValueObjects()
  {
    IVTSystem vts = VTSystem.Instance;
    IVT7001Channel clamp30 = vts.GetChannel("Clamp30") as IVT7001Channel;
    Report.TestStep("AvgVoltage.IsAvailable = " + clamp30.AvgVoltage.IsAvailable);
    Report.TestStep("AvgVoltage.TransferCycle = " + clamp30.AvgVoltage.TransferCycle + " s");
    Report.TestStep("AvgVoltage.IntegrationTime = " + clamp30.AvgVoltage.IntegrationTime + " s");
    if (clamp30.AvgVoltage.IsAvailable) Report.TestStepPass("activated value is available");
    else Report.TestStepFail("AvgVoltage should be available");
  }

  [Export]
  [TestCase]
  public static void InternalSupply()
  {
    IVTSystem vts = VTSystem.Instance;
    IVT7001 power = vts.GetModule("Power") as IVT7001;
    IVT7001SupplyInternal intSup = vts.GetChannel("Power_SupInt") as IVT7001SupplyInternal;
    IVT7001Channel clamp30 = vts.GetChannel("Clamp30") as IVT7001Channel;

    try
    {
      power.InterconnectionMode.Value = InterconnectionMode.SupInt;
      intSup.SetRefVoltageMode(RefVoltageMode.Constant);
      intSup.RefVoltage.Value = 5.0;
      Execution.Wait(500);
      clamp30.Active.Value = OutputMode.Active;
      Execution.Wait(500);
      double v = clamp30.AvgVoltage.Value;
      Report.TestStep("Clamp30 AvgVoltage = " + v.ToString("F3") + " V, AvgCurrent = " + clamp30.AvgCurrent.Value.ToString("F4") + " A");
      if (Math.Abs(v - 5.0) < 0.5) Report.TestStepPass("5 V reached");
      else Report.TestStepFail("expected 5 V, got " + v);
      Report.TestStep("Active read back: " + clamp30.Active.Value);
    }
    finally
    {
      clamp30.Active.Value = OutputMode.Inactive;
      intSup.RefVoltage.Value = 0.0;
      Execution.Wait(200);
    }
  }
}
