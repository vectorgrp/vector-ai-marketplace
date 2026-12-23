# system-variables.md

System variable access lives in `Vector.CANoe.Runtime`. Add this `using` directive:

```csharp
using Vector.CANoe.Runtime;   // DynamicSystemVariable, SystemVariableBase
```

Generated system variable classes (from `.vsysvar` files and vCDL data sources) are available under the user-chosen namespace without a `using` directive. Never invent a qualified name. If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it to find the namespace path and type. Otherwise read the project's own vCDL and `.vsysvar` files. If you cannot find the variable, ask the user.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Read or write a system variable value | `"system variable Value property"` |
| System variable name known at runtime | `"DynamicSystemVariable class"` |
| React to system variable change | `"OnChange system variable"` |
| React to system variable update | `"OnUpdate system variable"` |
| Array system variable (double array) | `"DynamicSystemVariable DoubleArrayValue"` |
| Array system variable (integer array) | `"DynamicSystemVariable IntegerArrayValue"` |
| Byte array system variable | `"DynamicSystemVariable ByteArrayValue"` |
| Struct system variable | `"DynamicSystemVariable BeginStructUpdate EndStructUpdate"` |
| Physical value access | `"DynamicSystemVariable PhysValue"` |
| System variable type | `"VariableType enumeration"` |
| Timestamp of last update | `"SystemVariableBase Timestamp"` |
| .NET 8+ static interface | `"ISystemVariableStatic"` |

---

## Generated System Variable Classes

For every system variable defined in a `.vsysvar` file, CANoe generates a concrete class under the user-chosen namespace. These are the classes used in everyday code - always prefer them over dynamic access.

### Reading and Writing

```csharp
// Write
MyNameSpace.MyVar.Value = 42;

// Read
double v = MyNameSpace.MyVar.Value;
```

### .NET 8+ Implicit Conversion (.Value omission)

On .NET 8+ you may omit `.Value` for system variables:

```csharp
// .NET 8+ only
MyNameSpace.MyVar = 42;
double v = MyNameSpace.MyVar;
```

On Framework 4.x, `.Value` is always required. Omitting it is a **compile error**.

### Two Patterns for Reacting to Changes

Both patterns are valid. The attribute form is for always-active handlers in the main class. The event subscription form is for conditionally attached or helper-class handlers.

```csharp
// Pattern 1: attribute on main class method (always active)
[OnChange(typeof(MyNameSpace.MyInt))]
public void MyIntChanged()
{
    MyNameSpace.MyInt2.Value = MyNameSpace.MyInt.Value;
}

[OnUpdate(typeof(MyNameSpace.MyInt))]
public void MyIntUpdated()
{
    // fires on every update, even if value did not change
}

// Pattern 2: event subscription (dynamic, works from any class)
MyNameSpace.MyInt.OnChange += OnMyIntChanged;
private void OnMyIntChanged() { /* ... */ }
```

**`[OnChange]` vs `[OnUpdate]` for system variables:**
- `[OnChange]` - fires only when the value is **different** from the previous value.
- `[OnUpdate]` - fires on every assignment, even if the value is the same.
- Both work on **all .NET versions** for system variables - unlike signals where `[OnUpdate]` requires .NET 8+.

---

## SystemVariableBase Class

Abstract base class for all generated system variable classes and for `DynamicSystemVariable`. Never instantiated directly.

**Namespace:** `Vector.CANoe.Runtime`
**Implements:** `IRuntimeValue`
**Version:** .NET 4.x from CANoe 7.0 · .NET 8+ from CANoe 19.0

**Key members inherited by all system variable classes:**

| Member | Type | Description |
|---|---|---|
| `Timestamp` | `TimeSpan` | Timestamp of the last update |
| `TimestampOriginal` | `TimeSpan` | Timestamp before synchronization may have changed it |
| `VariableType` | `VariableType` | The type of this system variable (Integer, Float, String, Data, etc.) |
| `Is64BitInteger` | `bool` | For integer variables: whether the type is 64-bit (else 32-bit) |
| `IsSigned` | `bool` | For integer variables: whether the type is signed |

> **For .NET 8+** also see `ISystemVariableStatic` - the static interface for generated system variable classes. Search: `"ISystemVariableStatic"`.

---

## DynamicSystemVariable Class

Provides access to a system variable whose name is only known at runtime. Must be disposed when no longer needed.

**Namespace:** `Vector.CANoe.Runtime`
**Implements:** `SystemVariableBase`, `IDisposable`, `IStructMember`, `IDynamicArray`
**Version:** .NET 4.x from CANoe 7.5 · .NET 8+ from CANoe 19.0

### Constructors

| Constructor | Description |
|---|---|
| `DynamicSystemVariable(SystemVariableBase)` | Wraps an existing system variable instance |
| `DynamicSystemVariable(String, String)` | By namespace name and variable name |

The two-string constructor takes **(namespace, variableName)**. Both are required - there is no single-string constructor.

### Key Properties

| Property | Type | Description |
|---|---|---|
| `Value` | `double` | The value of the system variable (read/write) |
| `Int64Value` | `long` | For 64-bit integer variables |
| `UInt64Value` | `ulong` | For 64-bit unsigned integer variables |
| `StringValue` | `string` | For string variables |
| `DoubleArrayValue` | `double[]` | For double array variables |
| `IntegerArrayValue` | `long[]` | For integer array variables |
| `ByteArrayValue` | `byte[]` | For byte array (data) variables |
| `PhysValue` | `double` | Physical value of the system variable member |
| `PhysValueArray` | `double[]` | Physical value array |
| `CurrentArrayLength` | `int` | Current length of a dynamic array variable |
| `IsValid` | `bool` | Whether the value of a struct member is currently valid |
| `Timestamp` | `TimeSpan` | Timestamp of the last update (inherited) |
| `VariableType` | `VariableType` | The variable type (inherited) |

### Key Methods and Events

| Member | Description |
|---|---|
| `Dispose()` | Frees resources - **must be called** |
| `GetValueTable()` | Returns the value table / textual encoding |
| `BeginStructUpdate()` | Starts a batch update of a struct or generic array variable |
| `EndStructUpdate()` | Ends the batch update and applies changes |
| `ValueChanged` | Event fired when the variable value changes |

### Basic Access

```csharp
// Access by namespace and variable name
using (DynamicSystemVariable sysVar = new DynamicSystemVariable("Tester", "Enabled"))
{
    sysVar.Value = 1;
    Output.WriteLine("Enabled: " + sysVar.Value);
}

// Wrap an existing system variable instance
using (DynamicSystemVariable dyn = new DynamicSystemVariable(MyNameSpace.MyVar))
{
    dyn.Value = 42;
}
```

### Typed Value Access

Use the typed properties when the variable type is not `double`:

```csharp
using (DynamicSystemVariable sv = new DynamicSystemVariable("NS", "MyString"))
{
    sv.StringValue = "Hello";
    Output.WriteLine(sv.StringValue);
}

using (DynamicSystemVariable sv = new DynamicSystemVariable("NS", "MyInt64"))
{
    sv.Int64Value = 100L;
}

using (DynamicSystemVariable sv = new DynamicSystemVariable("NS", "MyDoubleArray"))
{
    double[] arr = sv.DoubleArrayValue;
    sv.DoubleArrayValue = new double[] { 1.0, 2.0, 3.0 };
}
```

### Struct System Variable Update

Use `BeginStructUpdate` / `EndStructUpdate` when updating multiple members of a struct variable atomically:

```csharp
using (DynamicSystemVariable sv = new DynamicSystemVariable("NS", "MyStruct"))
{
    sv.BeginStructUpdate();
    // set individual struct members here
    sv.EndStructUpdate();  // changes applied atomically
}
```

### Subscribing to Value Changes

```csharp
DynamicSystemVariable sv = new DynamicSystemVariable("Tester", "Enabled");
sv.ValueChanged += OnEnabledChanged;

private void OnEnabledChanged(object sender, EventArgs e)
{
    DynamicSystemVariable s = (DynamicSystemVariable)sender;
    Output.WriteLine("Enabled changed to: " + s.Value);
}

// Remember to dispose when done
sv.Dispose();
```

---

## Cross-Cutting Rules

### Always dispose `DynamicSystemVariable`
`DynamicSystemVariable` allocates resources. Always use a `using` block or call `Dispose()` explicitly. The remarks on the class state: *"Be sure to dispose the object when it is not needed any more."*

### Constructor requires both namespace and variable name
`DynamicSystemVariable` has no single-string constructor. Both `(string namespace, string variableName)` are always required. Passing the variable name alone as the namespace will not find the variable.

### Use the correct typed property for the variable type
`Value` returns and accepts `double`. For integer, string, array, or byte array variables, use the matching typed property (`Int64Value`, `StringValue`, `DoubleArrayValue`, etc.). Writing a string to `Value` is a compile error; writing it to `Value` via a cast may silently produce wrong results.

### `[OnUpdate]` works on all .NET versions for system variables
Unlike signals (where `[OnUpdate]` requires .NET 8+), `[OnUpdate]` works for system variables on Framework 4.x as well.

### `BeginStructUpdate` / `EndStructUpdate` must be paired
Calling `BeginStructUpdate` without a matching `EndStructUpdate` leaves the struct update open. Always pair them, preferably with a try/finally:

```csharp
sv.BeginStructUpdate();
try
{
    // update members
}
finally
{
    sv.EndStructUpdate();
}
```

### `.Value` omission is .NET 8+ only
On Framework 4.x, omitting `.Value` for system variables is a **compile error**. On .NET 8+ it is valid for system variables but **never** valid for signals.

---

## Version Traps

### `.Value` omission on Framework 4.x
Compile error. Always use `.Value` explicitly on Framework 4.x.

### `[OnUpdate]` behavior difference from signals
For signals on Framework 4.x, `[OnUpdate]` silently never fires. For system variables on Framework 4.x, `[OnUpdate]` works correctly. Do not assume signal and sysvar `[OnUpdate]` behavior is identical.

### `TimestampOriginal` vs `Timestamp`
`Timestamp` may reflect a synchronized time (e.g. in distributed CANoe setups). `TimestampOriginal` is the time before synchronization. Use `TimestampOriginal` when you need the raw receive time independent of synchronization.

### `ISystemVariableStatic` (.NET 8+ only)
On .NET 8+, generated system variable classes implement `ISystemVariableStatic`. This interface provides additional static access patterns. Search the docs for `"ISystemVariableStatic"` if you need them. Not available on Framework 4.x.

---

## Common Mistakes

**1. Omitting `.Value` on Framework 4.x**
Compile error. Always use `.Value` on Framework 4.x.

**2. Missing namespace in `DynamicSystemVariable` constructor**
`new DynamicSystemVariable("Enabled")` is a compile error - the constructor always requires two strings: namespace and variable name.

**3. Using `Value` for a non-double variable type**
`Value` is always `double`. For `string` variables use `StringValue`, for `long` use `Int64Value`, for arrays use `DoubleArrayValue` / `IntegerArrayValue`. Using the wrong property may compile but reads/writes incorrect data.

**4. Forgetting `Dispose()` on `DynamicSystemVariable`**
Resource leak. Always use `using`.

**5. Unpaired `BeginStructUpdate` / `EndStructUpdate`**
Leaves the struct update open. Wrap in try/finally.

**6. Expecting `[OnUpdate]` on a signal to behave like `[OnUpdate]` on a sysvar**
For signals on Framework 4.x, `[OnUpdate]` silently never fires. For system variables it works on all versions.

**7. Calling `OnChange` event subscription on a `DynamicSystemVariable` after `Dispose`**
The `ValueChanged` event and the underlying object are invalid after `Dispose`. Always unsubscribe before disposing if the subscriber outlives the `DynamicSystemVariable`.
