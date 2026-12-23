# signals-and-frames.md

Signal and frame access spans two namespaces. Add the relevant `using` directives:

```csharp
using Vector.CANoe.Runtime;   // Signal, CANFrame, RuntimeObject<T>, DynamicSignal, RuntimeValueBuffer<T>, Networks, CANNetwork
using Vector.Tools;            // Measurement, Output, Timer
```

Type library classes (generated from `.dbc`, `.arxml`) are available without a `using` directive - they live under the user-configured namespace (e.g. `NetworkDB`).

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Read or write a signal value | `"signal Value property"` |
| Generic signal access across types | `"RuntimeObject generic IRuntimeValue"` |
| Signal name only known at runtime | `"DynamicSignal class"` |
| Buffer a value before sending | `"RuntimeValueBuffer class"` |
| CAN frame properties and payload | `"CANFrame class properties"` |
| Send a CAN frame | `"CANFrame Send"` |
| Copy frame data between instances | `"CANFrame CopyDataFrom"` |
| Frame namespace in type library | `"NetworkDB Frames namespace"` |
| Typed (non-double) runtime value access | `"Runtime GetValue SetValue ITypedRuntimeValue"` |
| Signal timestamp | `"Signal Timestamp"` |
| Current measurement time | `"Measurement CurrentTime"` |
| Register / unregister handlers dynamically | `"Runtime RegisterHandlers UnregisterHandlers"` |
| Get path to user file | `"Runtime GetUserFilePath"` |

---

## Generated Type Library Classes

For every signal, frame, system variable, and distributed object defined in a database, CANoe generates concrete classes in the type library. These are the classes used in everyday code - always prefer them over dynamic access.

### Namespace Rules

| Object type | Location |
|---|---|
| Signals | Directly under the configured namespace: `NetworkDB.LockState` |
| Frames | Under the `Frames` sub-namespace: `NetworkDB.Frames.WindowState` |
| System variables | Under the user-chosen namespace |
| Distributed objects | Under the user-chosen namespace |

Frames live under `Frames` specifically to prevent name conflicts between a signal and a frame of the same name in the same database.

Name ambiguities between signals or messages across databases: qualify with `DB.Node.Message.Signal`. The namespace structure is configurable in the CANoe Options dialog - after changing it, CANoe regenerates the type libraries automatically.

### Reading and Writing Signal Values

```csharp
// Write
LockingSystem.LockState.Value = 1;

// Read
double v = LockingSystem.LockState.Value;
```

**Critical:** setting `.Value` does **not** immediately update the current value on the bus. The value changes only after the containing frame is transmitted on the bus and received again. Reading `.Value` immediately after writing returns the **old** value.

### .NET 8+ Implicit Conversion (.Value omission)

On .NET 8+ you may omit `.Value` for **system variables and distributed objects**:

```csharp
// .NET 8+ only - system variables and distributed objects only
LightSimulation.Control.mainControl.buttonLight = 1;
double v = LightSimulation.Control.mainControl.buttonLight;
```

**Never omit `.Value` for bus signals** - implicit conversion is not supported for signals on any .NET version. On .NET 8+ omitting `.Value` on a signal compiles but reads the object reference, not the value.

---

## Signal Class

`Signal` is the abstract base class for all generated signal classes and for `DynamicSignal`. Never instantiated directly.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

**Key member:**

| Member | Type | Description |
|---|---|---|
| `Timestamp` | `TimeSpan` | Timestamp of the last update of this signal |

**Implements:** `IRuntimeValue`

```csharp
// Reading the timestamp of the last signal update
TimeSpan lastUpdate = LockingSystem.LockState.Timestamp;
```

---

## IRuntimeValue Interface

Tagging interface. No members. Marks a class as a value in the CANoe runtime (signals, environment variables, system variables). Used as a generic type constraint.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.0 SP3 · .NET 8+ from CANoe 19.0

```csharp
// Any method that accesses a signal generically needs this constraint
public void SetSignal<T>(double d) where T : class, IRuntimeValue
{
    RuntimeObject<T>.Value = d;
}
```

---

## ITypedRuntimeValue\<T\> Interface

Extends `IRuntimeValue`. Implemented by generated classes where the value is not simply `double` (e.g. string system variables). Provides `TypedValue` property for type-safe access.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.2 · .NET 8+ from CANoe 19.0

| Member | Description |
|---|---|
| `TypedValue` | The value in the CANoe runtime, typed as `T` |

Used together with `Runtime.GetValue<T, U>` and `Runtime.SetValue<T, U>` for non-double types:

```csharp
// Read a string system variable generically
string current = Runtime.GetValue<SVs.StringSV, String>();

// Write a string system variable generically
Runtime.SetValue<SVs.StringSV, String>("New Value");

// Type-safe generic test utility
public static void VerifyStringValue<T>(string expected)
    where T : class, ITypedRuntimeValue<String>
{
    Runtime.SetValue<T, String>(expected);
    Execution.Wait(100);
    if (Runtime.GetValue<T, String>() != expected)
        Report.TestStepFail("Value mismatch");
}
```

---

## RuntimeObject\<T\> Class

Static generic class. Provides `double`-typed access to any runtime object in generic code.

**Namespace:** `Vector.CANoe.Runtime`
**Type constraint:** `T : class, IRuntimeValue`
**Version:** .NET 4.x from CANoe 7.0 SP3 · .NET 8+ from CANoe 19.0

| Member | Description |
|---|---|
| `RuntimeObject<T>.Value` | Gets or sets the current value (`double`) in the CANoe runtime |
| `RuntimeObject<T>.Name` | The name of the object in the CANoe runtime |
| `RuntimeObject<T>.Instance` | Creates a `DynamicSignal`, `DynamicEnvironmentVariable`, or `DynamicSystemVariable` from the type |

```csharp
// Generic setter - works for any signal type
public void SetSignal<T>(double d) where T : class, IRuntimeValue
{
    RuntimeObject<T>.Value = d;
}

// Zero-initializer
public void ZeroInitialize<T>() where T : class, IRuntimeValue
{
    RuntimeObject<T>.Value = 0;
}

// Call sites
SetSignal<LockState>(1);
ZeroInitialize<NetworkDB.LightSwitch.OnOff>();
```

**`RuntimeObject<T>` is double-only.** For string system variables or other non-double types, use `ITypedRuntimeValue<T>` with `Runtime.GetValue<T, U>` / `Runtime.SetValue<T, U>` instead.

---

## DynamicSignal Class

Provides access to a signal whose name is only known at runtime. Must be disposed when no longer needed.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.5 · .NET 8+ from CANoe 19.0

### Constructors

| Constructor | Description |
|---|---|
| `DynamicSignal(Signal)` | Wraps an existing `Signal` instance |
| `DynamicSignal(String)` | By signal name - signal must be on CAN 1 |
| `DynamicSignal(String, BusType, Int16)` | By name on a specific bus type and channel |
| `DynamicSignal(String, String, String, String)` | By network-based path: network, node, message, signal name |

### Key Members

| Member | Description |
|---|---|
| `Value` | Gets or sets the physical value of the signal |
| `Timestamp` | Timestamp of the last update |
| `ValueChanged` | Event fired when the signal value changes |
| `GetValueTable()` | Returns the value table / textual encoding of the signal |
| `Dispose()` | Frees resources - **must be called** |

```csharp
// Preferred: network-based addressing, explicit Dispose via using
using (DynamicSignal sig = new DynamicSignal("Engine", "ECU", "EngineData", "RPM"))
{
    double rpm = sig.Value;
    Output.WriteLine("RPM: " + rpm);
}

// Simple name on CAN 1
using (DynamicSignal sig = new DynamicSignal("RPM"))
{
    sig.Value = 3000;
}

// Subscribe to value changes (remember to Dispose the signal when done)
DynamicSignal sig = new DynamicSignal("RPM");
sig.ValueChanged += (s, e) => Output.WriteLine("RPM: " + sig.Value);
// ...later:
sig.Dispose();
```

**Single-string constructor assumes CAN 1.** Use `DynamicSignal(string, BusType, Int16)` or the four-string constructor for signals on other buses.

---

## RuntimeValueBuffer\<T\> Class

Buffers a runtime value locally so it can be modified and stored back to CANoe at a chosen moment. Does not trigger a value change in CANoe until `Store()` is called.

**Namespace:** `Vector.CANoe.Runtime`
**Type constraint:** `T : class` (typically also `IRuntimeValue`)
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

### Constructors

| Constructor | Description |
|---|---|
| `RuntimeValueBuffer<T>()` | Initialises buffer to the **current value in the CANoe runtime** at construction time |
| `RuntimeValueBuffer<T>(double)` | Initialises buffer to an explicit value |

### Key Members

| Member | Description |
|---|---|
| `Value` | The locally buffered value - read/write, does not affect CANoe runtime until `Store()` |
| `Name` | Descriptive name of the object |
| `Retrieve()` | Reads the current value from the CANoe runtime into `Value` |
| `Store()` | Writes `Value` back to the CANoe runtime - **this is what triggers the value change** |

```csharp
// Buffer with explicit initial value
IRuntimeValueBuffer lightStateBuffer = new RuntimeValueBuffer<NetworkDB.LightSwitch.OnOff>(1);

// Modify locally without affecting the bus
lightStateBuffer.Value = 0;

// Push to runtime - triggers the value change / frame transmission
lightStateBuffer.Store();

// Sync from runtime
lightStateBuffer.Retrieve();
double current = lightStateBuffer.Value;
```

**Default constructor reads from runtime at construction time.** If the runtime value is not yet initialised, you may get 0 or an unexpected value. Use `RuntimeValueBuffer<T>(double)` to set a known initial value.

---

## CANFrame Class

Represents a CAN, CAN FD, or CAN XL frame. Marked as **legacy** - will not be extended. For new code, prefer generated type library frame subclasses.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 7.1 · .NET 8+ from CANoe 19.0

### Constructors

| Constructor | Description |
|---|---|
| `CANFrame()` | Default - for internal use; avoid in application code |
| `CANFrame(int id, CANDataSize dlc)` | Standard constructor - always provide ID and DLC |
| `CANFrame(int id, CANDataSize dlc, bool extended)` | With extended 29-bit ID flag |
| `CANFrame(int id, CANDataSize dlc, CANFrame.FrameFormat format)` | With explicit frame format |

### Key Properties

| Property | Type | Description |
|---|---|---|
| `ID` | `int` | Frame ID (read-only) |
| `DLC` | `CANDataSize` | Data length code (read/write) |
| `Bytes` | `byte[]` | Payload as raw byte array |
| `DataLength` | `int` | Length of the payload byte array |
| `Channel` | `byte` | Channel number (read/write) |
| `Direction` | `CANFrame.FrameDirection` | Rx, Tx, TxRequest (read/write) |
| `Type` | `CANFrame.FrameType` | Combination of RTR and DIR |
| `Flags` | `CANFrame.FrameFlags` | Special frame flags |
| `Format` | `CANFrame.FrameFormat` | Frame format (read-only) |
| `TimeNS` | `long` | Timestamp in nanoseconds (read-only) |
| `Simulated` | `bool` | Whether sent by a simulated node |
| `EDL` / `FDF` | `bool` | Whether this is a CAN FD frame |
| `XLF` | `bool` | Whether this is a CAN XL frame |
| `BRS` | `bool` | Bit Rate Switch (CAN FD) |
| `Extended` | `bool` | Whether ID is a 29-bit extended ID |
| `RTR` | `bool` | Whether this is a remote transmission request (read-only) |

### Key Methods

| Method | Description |
|---|---|
| `Send()` | Sends the frame on the bus |
| `SendTo(byte channel)` | Sends the frame on the specified channel |
| `CopyDataFrom(CANFrame)` | Copies DLC, payload, timestamp, flags, direction, RTR - **not** the ID |
| `Block()` | Prevents the frame from being forwarded further in the measurement setup |

### Enumerations

| Enum | Values |
|---|---|
| `CANFrame.FrameFormat` | Standard, Extended, FD, FD_BRS, XL, ... |
| `CANFrame.FrameDirection` | Rx, Tx, TxRequest |
| `CANFrame.FrameFlags` | Combination flags for special frame types |
| `CANFrame.FrameType` | Combination of RTR and DIR properties |
| `CANFrame.ByteOrder` | Intel, Motorola (used by `SignalAttribute`) |

### Working with Frames

```csharp
// [OnCANFrame] with generated subclass - type inferred, cleanest approach
[OnCANFrame]
public void LightStateReceived(LightState frame)
{
    double turnSignal = frame.TurnSignal.Value;
}

// [OnCANFrame] with specific channel and ID
[OnCANFrame(1, 500)]
public void Frame500Received(CANFrame frame)
{
    byte firstByte = frame.Bytes[0];
}

// [OnAnyCANFrame] - must use CopyDataFrom to get signal access
[OnAnyCANFrame]
public void AnyCANFrameReceived(CANFrame frame)
{
    if (frame.ID == LightState.Definition.ID)
    {
        LightState lightState = new LightState();
        lightState.CopyDataFrom(frame);         // copies payload but NOT the ID
        double turnSignal = lightState.TurnSignal.Value;
    }
}

// Creating and sending a frame manually
CANFrame msg = new CANFrame(0x123, new CANDataSize(8));
msg.Bytes[0] = 0xFF;
msg.Bytes[1] = 0x00;
msg.Channel = 1;
msg.Send();

// Sending on a specific channel
msg.SendTo(2);

// Using Block() to filter frames
[OnCANFrame]
public void FilterUnwantedFrame(LightState frame)
{
    if (shouldFilter)
        frame.Block(); // prevents forwarding through this branch
}
```

### CopyDataFrom Does Not Copy the ID

```csharp
// WRONG - ID is not copied, may compare stale frame.ID after CopyDataFrom
LightState lightState = new LightState();
lightState.CopyDataFrom(frame);
if (lightState.ID == LightState.Definition.ID) // ID comes from lightState, not frame!

// CORRECT - check frame.ID before calling CopyDataFrom
if (frame.ID == LightState.Definition.ID)
{
    LightState lightState = new LightState();
    lightState.CopyDataFrom(frame);
    // now use lightState signals
}
```

---

## Output Class

Writes text to the Write window of the CANoe tools. The primary debugging and logging mechanism in simulation nodes and test units.

**Namespace:** `Vector.Tools`
**Assembly:** `Vector.Tools.dll`
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

| Method | Description |
|---|---|
| `Output.WriteLine()` | Writes an empty line |
| `Output.WriteLine(string)` | Writes a text line |
| `Output.WriteLine(string, object[])` | Writes a formatted text line (same format as `String.Format`) |
| `Output.WriteLine(string, string)` | Writes to a named tab; creates the tab if it does not exist |
| `Output.WriteLine(string, string, object[])` | Writes a formatted line to a named tab |
| `Output.WriteLine(object)` | Calls `obj.ToString()` and writes the result |
| `Output.WriteLine(object, string)` | Calls `obj.ToString()` and writes to a named tab |
| `Output.Clear()` | Clears all content in the Write window |
| `Output.Clear(string)` | Clears a specific named tab |
| `Output.LogLine(string)` | Writes a comment line (with `//` prefix and timestamp) to ASCII log files |
| `Output.LogLineRaw(string)` | Writes raw text to ASCII log files without comment prefix or timestamp |

```csharp
// Simple string
Output.WriteLine("Measurement started");

// Formatted output
Output.WriteLine("RPM: {0}, Speed: {1}", rpm, speed);

// Write to a named tab (creates tab if missing)
Output.WriteLine("Threshold exceeded", "Warnings");

// Log to ASCII log file
Output.LogLine("Calibration complete");    // writes: // <timestamp> Calibration complete
Output.LogLineRaw("raw,csv,data");         // writes: raw,csv,data
```

**`Output` requires `using Vector.Tools;`**

---

## Networks Class

Provides access to all networks in the CANoe configuration. Used when you need to find a network by channel number or name, or iterate over all networks.

**Namespace:** `Vector.CANoe.Runtime` - actual network accessors are in a **generated assembly** named after your CANoe configuration with the suffix `_networks.dll`. This means `Networks.MyNetwork` refers to a network called `MyNetwork` in your specific configuration.

**Version:** .NET 4.x from CANoe 13.0 SP2 · .NET 8+ from CANoe 19.2

### Static Access via Generated Namespace

```csharp
// Access a specific named network (generated, configuration-specific)
EthernetNetwork ethernet1 = Networks.MyNetwork.Instance;
BusType busType = Networks.MyNetwork.BusType;
byte channel    = Networks.MyNetwork.Channel;

// Access a hardware port on a port-based network
EthernetPort ecu1Port = Networks.MyNetwork.HardwarePorts.ECU_1.Instance;
```

### Find Networks by Channel or Name

```csharp
// Find a CAN network by channel number
CANNetwork canNetwork = Networks.CANNetworks.GetNetwork(1);
if (canNetwork != null)
    Output.WriteLine("Found: " + canNetwork.Name);

// Find any network by bus type and channel
INetwork anyNetwork = Networks.Networks.GetNetwork(BusType.CAN, 1);

// Find an Ethernet network by name
EthernetNetwork ethNetwork = Networks.EthernetNetworks.LookupNetwork("Ethernet1");

// Find any network by name
INetwork namedNetwork = Networks.Networks.LookupNetwork("MyNetwork");
```

### Iterate Over Networks

```csharp
// All CAN networks
foreach (CANNetwork can in Networks.CANNetworks.Networks)
    Output.WriteLine("{0}: {1}", can.Channel, can.Name);

// All networks regardless of bus type
foreach (INetwork net in Networks.Networks.AllNetworks)
    Output.WriteLine("{0} {1}: {2}", net.BusType, net.Channel, net.Name);
```

**`Networks.MyNetwork` is configuration-specific** - `MyNetwork` is the name of a network in your CANoe configuration, not a fixed API name. The generated assembly provides these typed accessors.

---

## Measurement Class

Provides access to the running measurement / simulation state.

**Namespace:** `Vector.Tools`
**Assembly:** `Vector.Tools.dll`
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

| Member | Type | Description |
|---|---|---|
| `Measurement.CurrentTime` | `TimeSpan` | Time elapsed since measurement start |
| `Measurement.IsRunning` | `bool` | Whether the simulation/measurement is currently running |
| `Measurement.StartTime` | `DateTime` | Absolute start time of the measurement |
| `Measurement.Start()` | method | Starts the simulation/measurement |
| `Measurement.Stop()` | method | Stops the simulation/measurement |

```csharp
// Check elapsed time in a timer handler
[OnTimer(1000)]
public bool RunForTenSeconds()
{
    Output.WriteLine("Elapsed: " + Measurement.CurrentTime.TotalSeconds + "s");
    return Measurement.CurrentTime < TimeSpan.FromSeconds(10); // .NET 8+ only
}

// Guard against operating when measurement is not running
if (Measurement.IsRunning)
{
    msg.Send();
}
```

**`Measurement` requires `using Vector.Tools;`** - it is not in `Vector.CANoe.Runtime`.

---

## Runtime Class - Generic Value Access

`Runtime` in `Vector.CANoe.Runtime` provides generic typed value access and handler registration. Covered here because it is commonly needed alongside signal access.

**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

### Generic Value Get/Set (non-double types)

```csharp
// Read a string system variable
string current = Runtime.GetValue<SVs.StringSV, String>();

// Write a string system variable
Runtime.SetValue<SVs.StringSV, String>("New Value");
```

Type constraint: `T : class, ITypedRuntimeValue<U>`

### Dynamic Handler Registration

```csharp
// Register handlers in a helper class (not the main class)
MyHelperClass helper = new MyHelperClass();
Runtime.RegisterHandlers(helper);     // handlers in helper are now active

// Deregister when no longer needed
Runtime.UnregisterHandlers(helper);   // do NOT call in a finalizer
```

The main class (derived from `MeasurementScript`) and any `[TestClass]` do not need explicit registration - they are registered automatically.

### Value Entity Status

```csharp
IValueEntityStatus status = Runtime.GetStatus(someValueEntity);
```

### User File Access in Distributed Environments

```csharp
// Get the path to a file configured in Options → User Files
string path = Runtime.GetUserFilePath("myconfig.json");

// Register a file during measurement (for distributed environments)
bool ok = Runtime.RegisterUserFile("path/to/myfile.csv", false);
```

---

## Cross-Cutting Rules

### Signal write latency
Setting `Signal.Value = x` schedules a value change - it does not take effect immediately. The value updates only after the containing frame is transmitted on the bus and received again. Do not read `.Value` immediately after writing and expect the new value.

### `.Value` omission is .NET 8+ and sysvar/DO only
Omitting `.Value` is supported on .NET 8+ for system variables and distributed objects. It is **never** supported for bus signals on any version. Omitting `.Value` on a signal on .NET 8+ compiles but reads the object reference.

### `DynamicSignal` must be disposed
`DynamicSignal` allocates resources. Always use a `using` block or call `Dispose()` explicitly. Forgetting this is a resource leak with no compile error.

### `CopyDataFrom` does not copy the ID
Always check `frame.ID` **before** calling `CopyDataFrom`. Checking after means you are comparing the new frame's definition ID against itself, not against the received frame.

### `RuntimeObject<T>` is double-only
For string, integer, or struct system variables use `Runtime.GetValue<T, U>` / `Runtime.SetValue<T, U>` with `ITypedRuntimeValue<U>`.

### `Measurement` is in `Vector.Tools`, not `Vector.CANoe.Runtime`
Missing the `using Vector.Tools;` directive causes `Measurement` and `Output` to fail to resolve.

### Handler registration for non-main classes
Event handlers in helper classes are **not** activated automatically. Call `Runtime.RegisterHandlers(helperInstance)`. Do not call `Runtime.UnregisterHandlers` from a finalizer.

---

## Version Traps

### `.Value` omission on Framework 4.x
Omitting `.Value` for system variables or distributed objects is a compile error on Framework 4.x. Always use `.Value` explicitly.

### `CANFrame` is legacy
`CANFrame` will not be extended. For new CAN frame handling, use the generated type library subclasses directly. When receiving frames via `[OnCANFrame]`, use the generated subclass as the parameter type.

### `DynamicSignal` single-string constructor assumes CAN 1
Using `new DynamicSignal("RPM")` for a signal on a bus other than CAN 1 silently returns wrong data or does not find the signal. Use the three- or four-argument constructor.

### `RuntimeValueBuffer<T>()` default constructor reads from runtime
If the runtime value is not yet initialised at construction time, the buffer may start with 0 or an unexpected value. Use `RuntimeValueBuffer<T>(double)` for a known initial value.

---

## Common Mistakes

**1. Reading `.Value` immediately after writing it**
The new value is not available until the frame has been transmitted and received. Use a wait point if you need to confirm the value.

**2. Omitting `.Value` on a signal**
On .NET 8+, omitting `.Value` on a signal compiles but reads the object reference, not the value. Result is always 0 or incorrect.

**3. Forgetting `Dispose()` on `DynamicSignal`**
Resource leak. Always use `using`.

**4. Single-string `DynamicSignal` constructor for non-CAN-1 signals**
Use `DynamicSignal(string, BusType, Int16)` or the four-string network-based constructor.

**5. Checking `frame.ID` after `CopyDataFrom`**
You are comparing the destination frame's ID, not the received frame's ID. Always check `frame.ID` before copying.

**6. Using `RuntimeObject<T>` for string or non-double values**
`RuntimeObject<T>.Value` is always `double`. Use `Runtime.GetValue<T, U>` for typed non-double access.

**7. Missing `using Vector.Tools;`**
`Measurement` and `Output` are in `Vector.Tools`. Without the directive, they do not resolve.

**8. Using `[OnAnyCANFrame]` with a generated subclass parameter**
The parameter must be `CANFrame`. Using a generated subclass with `[OnAnyCANFrame]` compiles but the handler never fires.
