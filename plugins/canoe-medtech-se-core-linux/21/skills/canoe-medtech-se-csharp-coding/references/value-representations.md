# value-representations.md

Value representation interfaces and enumerations live in `Vector.CANoe.Runtime`:

```csharp
using Vector.CANoe.Runtime;   // IPhysValue<T>, IRawValue<T>, ISymbValue<T>, ValueRepresentation, ValueState
```

These apply primarily to **communication object (CO) and distributed object (DO) value entities** - not to bus signals or system variables, which use `.Value` directly.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Physical value access on a value entity | `"IPhysValue interface"` or `"IPhysValueReadOnly"` |
| Raw value access on a value entity | `"IRawValue interface"` or `"IRawValueReadOnly"` |
| Symbolic value access | `"ISymbValue interface"` or `"ISymbValueReadOnly"` |
| Implementation value access | `"IImplValue interface"` or `"IImplValueReadOnly"` |
| Value representation enumeration | `"ValueRepresentation enumeration"` |
| Value state (measured vs offline) | `"ValueState enumeration"` |
| Optional value access | `"IOptionalValue interface"` |
| Scalar value entity access | `"IScalarValueEntityReadOnly IScalarValueEntityReadWrite"` |
| Typed value entity access | `"ITypedValueEntityReadOnly ITypedValueEntityReadWrite"` |
| Value entity status | `"IValueEntityStatus interface"` |
| Reset value state | `"ValueEntityBase ResetValueState"` |

---

## ValueRepresentation Enumeration

Specifies which value representation to use when accessing numerically encoded data types.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 12.0

| Member | Value | Description |
|---|---|---|
| `Default` | 0 | Default value representation |
| `Impl` | 1 | Implementation value representation |
| `Raw` | 2 | Raw value representation (wire value, before conversion) |
| `Phys` | 3 | Physical value representation (engineering units, after conversion) |

```csharp
// Specifying representation when accessing encoded data types
// (exact usage depends on the specific value entity API - search docs for context)
ValueRepresentation rep = ValueRepresentation.Phys;
```

---

## ValueState Enumeration

Indicates whether a value entity has received a value from the network or still holds its default value.

**Namespace:** `Vector.CANoe.Runtime`
**Version:** .NET 4.x from CANoe 10.0 · .NET 8+ from CANoe 19.0

| Member | Value | Description |
|---|---|---|
| `OfflineValue` | 0 | The value still has its default value, or value state has been reset |
| `MeasurementValue` | 1 | The value was measured from the network |

```csharp
// Check value state via IValueEntityStatus
IValueEntityStatus status = Runtime.GetStatus(someValueEntity);
// search docs for ValueState property on IValueEntityStatus: "IValueEntityStatus ValueState"

// Reset value state explicitly - resets to OfflineValue and resets counters/timestamps/flags
someValueEntity.ResetValueState();
```

**Critical:** `OfflineValue` means the entity has not yet received data. Reading a value in this state returns the default (usually 0). Always check `ValueState` when the first received value matters - especially at measurement start before the network has populated values.

---

## IPhysValue\<T\> Interface

Read/write access to the **physical value** - the value in engineering units after conversion factors are applied.

**Namespace:** `Vector.CANoe.Runtime`
**Extends:** `IPhysValueReadOnly<T>`
**Version:** .NET 8+ from CANoe 19.0 - **not available on Framework 4.x**

| Member | Description |
|---|---|
| `PhysValue` | Gets or sets the physical value |

```csharp
// .NET 8+ only
if (myMember is IPhysValue<double> physAccess)
{
    double phys = physAccess.PhysValue;    // read
    physAccess.PhysValue = 42.0;           // write
}
```

For read-only access, use `IPhysValueReadOnly<T>`. Search the docs: `"IPhysValueReadOnly interface"`.

---

## IRawValue\<T\> Interface

Read/write access to the **raw wire value** - the value before any conversion factors are applied.

**Namespace:** `Vector.CANoe.Runtime`
**Extends:** `IRawValueReadOnly<T>`
**Version:** .NET 8+ from CANoe 19.0 - **not available on Framework 4.x**

| Member | Description |
|---|---|
| `RawValue` | Gets or sets the raw value |

```csharp
// .NET 8+ only
if (myMember is IRawValue<long> rawAccess)
{
    long raw = rawAccess.RawValue;    // read
    rawAccess.RawValue = 1000L;       // write
}
```

For read-only access, use `IRawValueReadOnly<T>`. Search the docs: `"IRawValueReadOnly interface"`.

---

## ISymbValue\<T\> Interface

Read/write access to the **symbolic (textual) value** - typically the enum name or text label associated with a value.

**Version:** Search the docs for version info: `"ISymbValue interface version"`.

```csharp
if (myMember is ISymbValue<string> symbAccess)
{
    string name = symbAccess.SymbValue;    // e.g. "Active", "Inactive"
    symbAccess.SymbValue = "Active";
}
```

---

## IImplValue\<T\> Interface

Read/write access to the **implementation value** - the internal representation used by the binding implementation.

**Version:** Search the docs for version info: `"IImplValue interface version"`.

Search for full interface: `"IImplValue interface"`.

---

## Read-Only Variants

Every writable interface has a corresponding read-only variant:

| Read/Write | Read-Only |
|---|---|
| `IPhysValue<T>` | `IPhysValueReadOnly<T>` |
| `IRawValue<T>` | `IRawValueReadOnly<T>` |
| `ISymbValue<T>` | `ISymbValueReadOnly<T>` |
| `IImplValue<T>` | `IImplValueReadOnly<T>` |

Use read-only variants for consumer-side field access and measurement points where writing is not permitted.

---

## IOptionalValue\<T\> Interface

Represents a value that may or may not be present. Used for optional fields in DO interfaces.

```csharp
if (optionalField.HasValue)
{
    T val = optionalField.Value;
}
// If not present, accessing .Value throws
```

Search the docs: `"IOptionalValue interface"`.

---

## IScalarValueEntityReadOnly/ReadWrite Interfaces

Typed interfaces for scalar value entities. Implemented by generated classes for specific DO members.

```csharp
// Read-only
IScalarValueEntityReadOnly<double, double> readOnly = myField;
double val = readOnly.Value;

// Read-write - includes typed PhysValue access
IScalarValueEntityReadWrite<double, double> readWrite = myField;
readWrite.Value = 42.0;
```

The two type parameters are `<T, P>` where `T` is the value type and `P` is the physical type. Search for full signatures: `"IScalarValueEntityReadOnly"`.

---

## IValueEntityStatus Interface

Provides status information for a value entity - measured state, change/update counters, timestamps, and flags.

```csharp
IValueEntityStatus status = Runtime.GetStatus(someValueEntity);
// search docs for all properties on IValueEntityStatus
```

Used to check `ValueState` and to get counter values for use with `Execution.WaitForChangeCountGreater` and `RuntimeValue.ChangeCountGreater`.

---

## Practical Patterns

### Check Before Reading at Measurement Start

```csharp
// At measurement start, values may still be OfflineValue
IValueEntityStatus status = Runtime.GetStatus(MyDO.ConsumedTemperature);
// check status.ValueState == ValueState.MeasurementValue before trusting the value
```

### Wait for First Measurement

```csharp
// Wait until the value has been received at least once
int result = Execution.WaitForUpdateCountGreater(MyDO.ConsumedTemperature, 0, 5000);
if (result == Execution.WAIT_TIMEOUT)
    Report.TestStepFail("Setup", "Temperature not received within 5000ms");
```

### Accessing Physical vs Raw Value

```csharp
// For a DO member that implements both interfaces
double physVal = ((IPhysValue<double>)MyDO.Member).PhysValue;  // .NET 8+ only
long   rawVal  = ((IRawValue<long>)MyDO.Member).RawValue;      // .NET 8+ only
```

---

## Cross-Cutting Rules

### `IPhysValue<T>` and `IRawValue<T>` are .NET 8+ only
Both interfaces are unavailable on Framework 4.x. On Framework 4.x, use `ValueRepresentation` enum with the relevant value entity API to specify the representation. Search: `"ValueRepresentation Framework 4"`.

### `ValueState.OfflineValue` returns default, not an error
Reading a value entity in `OfflineValue` state does not throw - it returns the default value (usually 0). This is a silent logic error if unchecked.

### `ValueRepresentation` is available from CANoe 12.0 on Framework 4.x
Unlike `IPhysValue<T>` and `IRawValue<T>` which are .NET 8+ only, the `ValueRepresentation` enum is available from CANoe 12.0 on Framework 4.x.

### `ResetValueState` resets counters and timestamps too
Not just the value state - change counter, update counter, timestamps, and all flags are reset. Counter-based waits (`WaitForChangeCountGreater`) will see 0 after a reset.

### These interfaces apply to CO/DO value entities, not signals or sysvars
Bus signals use `.Value` (and `.Timestamp`). System variables use `.Value`, `Int64Value`, etc. The phys/raw/symb/impl interface family is specific to communication object value entities.

---

## Version Traps

### `IPhysValue<T>` and `IRawValue<T>` are .NET 8+ only
Both introduced in CANoe 19.0 for .NET 8+. Using them on Framework 4.x is a compile error.

### `ValueRepresentation` available from CANoe 12.0 (Framework 4.x)
Not available in CANoe versions before 12.0. `ValueState` is available from CANoe 10.0.

---

## Common Mistakes

**1. Using `IPhysValue<T>` or `IRawValue<T>` on Framework 4.x**
Compile error - these interfaces do not exist on Framework 4.x.

**2. Reading a value entity without checking `ValueState`**
Returns default (0) silently if `OfflineValue`. Always check when the first received value matters.

**3. Using `ResetValueState` while counter-based waits are active**
Resets the counters to 0, which can cause `WaitForChangeCountGreater(entity, 0)` to immediately succeed even if no new value has arrived.

**4. Using value representation interfaces on bus signals or system variables**
These interfaces are for CO/DO value entities. Signals use `.Value`; sysvars use `.Value`, `Int64Value`, etc.

**5. Casting to `IPhysValue<T>` without checking if the member supports it**
Not every DO member implements `IPhysValue<T>`. An invalid cast throws `InvalidCastException`. Check with `is` before casting.
