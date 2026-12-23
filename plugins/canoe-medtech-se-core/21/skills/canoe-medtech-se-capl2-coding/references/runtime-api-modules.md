# Runtime API Modules

The CAPL 2 runtime library is organized into modules. Knowing which module owns a symbol tells you whether you need an `import` and how to qualify the name — the two most frequent causes of "unknown identifier" in CAPL 2.

## How to use a module

```capl2
import math;                   // language modules: name, no quotes, no extension
on start { var r = math::Sqrt(2.0); }

using namespace math;          // ... or make the whole namespace available
on start { var r = Sqrt(2.0); }

using import math;             // import + using namespace in one statement
```

Submodules are addressed with `::`: `import testing::waitfunctions;`, `units::si`, `core::string`.

## Modules you must import explicitly

| Module | Contains |
|---|---|
| `analysis` | Write Window (`WriteWindow`, `WriteWindowPage`, `WriteSeverity`), `TraceWindow`, `DataWindow`, `GraphicsWindow`, `CreateGlobalMarker` |
| `application_layer` | `LookupSysvar`, `LookupSignal`, `ResetSysvarValue(s)`, `ResetDistObjValues`, signal value descriptions, `OriginalTimestamp` |
| `color` | `Color` (RGBA) |
| `io` | `Path`, `TextFile`, `BinaryFile`, `IniFile`, `FileMode`, `IOException`, `GetAbsolutePath`, `GetUserFilePath`, `RegisterUserFile` |
| `logging` | `LoggingBlock`, `MacroFile`, `SetLogFileName`, pre/post trigger, `StartLogging` / `StopLogging` / `Trigger`, `WriteToLog` |
| `math` | `Abs`, `Min`, `Max`, `Round`, `Ceil`, `Floor`, `Sqrt`/`√`, `Exp`, `Log`/`Log2`/`Log10`, `Sin`/`Cos`/`Tan` (take an `Angle`), `Asin`/`Acos`/`Atan` (return an `Angle`), constants `PI`, `E` |
| `nodecontrol` | `SetNodeOnline` / `SetNodeOffline`, start delay, drift and jitter of a network node |
| `panels` | `Panel`, `PanelControl`, open/close panels, `SetControlProperty`, colors, visibility, clock and media controls, CAPL output view |
| `random` | `Random<T>()`, `Random(range)`, `DefaultGenerator`, `GLOBAL_GENERATOR` |
| `testing::waitfunctions` | classic `WaitFor*` functions, `TestException` |
| `times` | `DateTime`, `SteadyClock`, `Month`, `Weekday`, `SplitTimestamp`, timer accuracy monitoring |
| `utils` | `GetNetworkName`, `GetOSEnvironmentVariableValue`, `GetProductVersion`, `GetComputerName`, `IsRunningInStandaloneMode`, `IsRunningOnRemoteKernel`, `IsSimulated`, `GetConfigurationName`, `BusContext` |

## Modules imported by context

CANoe imports these modules when the corresponding program context provides their data or functionality. Import them explicitly when the condition does not apply.

| Module | Automatically imported when |
|---|---|
| `autosar` | PDUs are available |
| `bussystem` | in the simulation setup |
| `can` | in a CAN network |
| `concurrency` | in a test unit |
| `ethernet` | in an Ethernet network |
| `flexray` | in a FlexRay network |
| `j1939` | in a CAN network |
| `lin` | in a LIN network |
| `signal` | in the simulation setup |
| `testing` | in sequential and concurrent tests |
| `testing::concurrent` | in concurrent tests |
| `testing::sequential` | in sequential tests |

## Modules always imported automatically

These need no `import` and no qualification.

| Module | Contains |
|---|---|
| `core::bytes` | `SwapBytes`, `ToBytesLE`/`ToBytesBE`, `FromBytesLE`/`FromBytesBE`, `BitcastUnsigned`/`BitcastSigned` |
| `core::capldll` | `Register()` for native libraries |
| `core::error` | `IException`, `Abort`, `Todo`, `Assert` |
| `core::future` | `Future<T>`, `WaitException` |
| `core::gc` | `CollectCycles`, `ConfigureGCTimer`, `GCState` |
| `core::interfaces` | `IEquatable`, `IComparable`, `ICloneable`, `IPrintable`, `IDebugPrintable`, `IIterator`, `IIterable`, `IHashable`, `IConvertibleFrom`, `FloatFormat` |
| `core::iterator` | iterator adapters: `Map`, `FlatMap`, `Filter`, `FilterMap`, `Enumerate`, `StepBy`, `Skip`, `Chain`, `Zip`, `Intersperse`, `CollectList`, `Fold`, `Reduce`, `Find`, `Count` |
| `core::list` | list members (`Size`, `Append`, `Insert`, `Remove`, `Find`, …), `Range`, `Slice`, `ReadonlySlice`, `Memcpy` |
| `core::map` | `UnorderedMap`, `OrderedMap`, their iterators, `KeyNotFoundException` |
| `core::option` | `Some<T>`, equality / printing / hashing for optionals |
| `core::primitive` | `int` / `uint` / `double` aliases, `ToString`, `ToUpperHexString`, `ToOctalString`, `ToBinaryString`, min/max and NaN/infinity constants |
| `core::string` | `String` methods, `StringBuilder`, `StringIterator` / `ReverseStringIterator`, `Codepage`, `ParseException`, `IParsable`, CAPL 1 string interop helpers |
| `data_model` | data-model APIs |
| `distobj` | distributed objects: member handles, call contexts, `IObject`, `MemberDirection`, events `value_change` / `value_update` / `fct_*` |
| `system` | `Stop`, `DeferStop`, `CompleteStop`, events `pre_start` / `start` / `pre_stop` / `stop` / `key` |
| `sysvar` | `Sysvar` and its typed variants, events `sysvar_update` / `sysvar_change` / `sysvar` |
| `timer` | `Timer`, events `timer` / `cyclic_timer` |
| `units` | quantities and units (`Time`, `Seconds`, `DegreeCelsius`, …) and the unit suffixes |
| `write` | `Write(String)` and `Write<T: IPrintable>(T)` |

## `Write` vs. the Write Window API

`Write(...)` from the auto-imported `write` module posts to the *Program / Model* page and needs no import. Use `analysis::WriteWindow` when you need a severity, a details text, a custom page, colors or page logging.

```capl2
import analysis;
using namespace analysis;

WriteWindowPage? newPage;

on start {
  newPage = WriteWindow.CreatePage("New Page");
  newPage?.SetLogFile(io::Path(r"C:\Temp\WriteLog.txt"));
  newPage?.StartLogging();
  WriteWindow.ProgramPage.Clear();
  newPage?.Write(WriteSeverity.Information, "Program started");
}

on key 'w' {
  newPage?.SetTextColor(Color.Red);
  newPage?.Write(WriteSeverity.Warning, "This is a warning", "Optional details.");
  newPage?.SetTextColor(Color.Black);
}

on stop {
  WriteWindow.DestroyPage(newPage!);
  newPage = null;
}
```

`WriteSeverity`: `Neutral` (0), `Information` (1), `Warning` (2), `Error` (3). Predefined pages: `SystemPage`, `ProgramPage`, `TestPage`.

## Availability

Every module page in the CAPL 2 documentation carries an **Availability** section listing the products (CANalyzer, CANoe DE / MedTech DE / 4SW DE, the Server Editions), the contexts (Measurement Setup, Simulation Setup, Communication Setup, Test Setup for test units and test modules) and the bitness in which it is usable. Before relying on a module in a specific node type or product, check that table — the runtime library is not uniformly available, and the CAPL 2 library is still being extended toward CAPL 1 parity (test service library and further bus systems are not there yet).

## Common Mistakes

### Quoting a language module name

```capl2
// WRONG — quotes and an extension are for files
import "math.capl";
```

```capl2
// RIGHT
import math;
```

Language-provided modules are known to the compiler and are imported by name; quotes mean "a file on disk".

### Using a symbol without importing its module

```capl2
// WRONG outside a test unit — Timeout lives in concurrency
async on key 'w' { await Timeout() for 50ms; }
```

```capl2
// RIGHT
using import concurrency;
async on key 'w' { await Timeout() for 50ms; }
```

Only always-imported modules, and context-dependent modules in their applicable context, are available unqualified; everything else needs an `import`.

### Qualifying an auto-imported symbol

```capl2
on start { write::Write("hello"); }
```

The `write` module is auto-imported, so its functions are available both with and without qualification.

### Reaching for CAPL 1 library functions

```capl2
// WRONG — CAPL 1 built-ins do not exist in CAPL 2
on start { setTimer(t, 100); putValue(sysvar, 1); elCount(arr); }
```

```capl2
// RIGHT — use the CAPL 2 module API
on start { t.Set(100ms); Namespace::MySysvar = 1; arr.Size; }
```

CAPL 2 has its own library with different names and shapes; when a CAPL 1 function is genuinely needed, call it through CAPL 1 interop (`interop.md`).

### Assuming a module is available everywhere

```capl2
// WRONG — assumes panels work in every node type and product
import panels;
on start { OpenPanel("Dashboard"); }
```

```capl2
// RIGHT — check the module's Availability table for the target product and
// node type first, and guard with the preprocessor where the code must be portable
```

Module availability varies per CANoe product, edition, node context and bitness; the documentation's Availability section is authoritative.
