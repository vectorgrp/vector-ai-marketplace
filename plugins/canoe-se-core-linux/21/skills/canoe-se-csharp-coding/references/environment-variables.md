# environment-variables.md

Environment variable access lives in `Vector.CANoe.Runtime`:

```csharp
using Vector.CANoe.Runtime;   // EnvironmentVariable, DynamicEnvironmentVariable
```

Generated environment variable classes (from databases) are available under the user-chosen namespace without a `using` directive.

> **Important:** `DynamicEnvironmentVariable` is **Framework 4.x only** — there is no .NET 8+ support. On .NET 8+ projects, use generated environment variable classes directly or search the docs for the current recommended approach.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Read or write an environment variable | `"environment variable Value property"` |
| Environment variable name known at runtime | `"DynamicEnvironmentVariable class"` |
| React to environment variable change | `"OnChange environment variable"` |
| Environment variable type | `"VariableType enumeration"` |
| Timestamp of last update | `"EnvironmentVariable Timestamp"` |
| Difference from system variables | `"environment variable system variable difference"` |

---

## Environment Variables vs System Variables

Environment variables and system variables are separate concepts in CANoe. The key differences:

| Aspect | Environment Variables | System Variables |
|---|---|---|
| Source | Defined in databases (`.dbc`, `.arxml`) | Defined in `.vsysvar` files |
| Namespace | User-configured | User-configured |
| Dynamic class constructor | Single string (name only) | Two strings (namespace + name) |
| Typed properties | `Value`, `StringValue`, `ByteArrayValue` | `Value`, `Int64Value`, `StringValue`, `DoubleArrayValue`, etc. |
| Struct support | No | Yes (`BeginStructUpdate`/`EndStructUpdate`) |
| `DynamicEnvironmentVariable` .NET 8+ |  Not supported |  Supported |
| `[OnChange]` / `[OnUpdate]` |  Works |  Works |

---

## EnvironmentVariable Class

Abstract base class for all generated environment variable classes and for `DynamicEnvironmentVariable`. Never instantiated directly.

**Namespace:** `Vector.CANoe.Runtime`
**Implements:** `IRuntimeValue`
**Version:** .NET 4.x from CANoe 7.0

**Key members inherited by all environment variable classes:**

| Member | Type | Description |
|---|---|---|
| `Timestamp` | `TimeSpan` | Timestamp of the last update |
| `VariableType` | `VariableType` | The type of this environment variable |

---

## Generated Environment Variable Classes

For every environment variable defined in a database, CANoe generates a concrete class. Use these in all code where the name is known at compile time.

### Reading and Writing

```csharp
// Write
MyNameSpace.MyEnvVar.Value = 42;

// Read
double v = MyNameSpace.MyEnvVar.Value;
```

### Reacting to Changes

```csharp
// Attribute form — always active, main class only
[OnChange(typeof(MyNameSpace.MyEnvVar))]
public void OnMyEnvVarChanged()
{
    Output.WriteLine("EnvVar changed to: " + MyNameSpace.MyEnvVar.Value);
}

// Event subscription form — dynamic, works from any class
MyNameSpace.MyEnvVar.OnChange += OnMyEnvVarChanged;
private void OnMyEnvVarChanged() { /* ... */ }
```

---

## DynamicEnvironmentVariable Class

Provides access to an environment variable whose name is only known at runtime. Must be disposed when no longer needed.

**Namespace:** `Vector.CANoe.Runtime`
**Implements:** `EnvironmentVariable`, `IDisposable`
**Version:** .NET 4.x from CANoe 7.5 — **no .NET 8+ support**

### Constructors

| Constructor | Description |
|---|---|
| `DynamicEnvironmentVariable(EnvironmentVariable)` | Wraps an existing environment variable instance |
| `DynamicEnvironmentVariable(String)` | By variable name alone |

**Single-string constructor** — unlike `DynamicSystemVariable` which requires both namespace and variable name, `DynamicEnvironmentVariable` takes only the variable name.

### Key Properties

| Property | Type | Description |
|---|---|---|
| `Value` | `double` | The value of the environment variable (read/write) |
| `StringValue` | `string` | For string environment variables |
| `ByteArrayValue` | `byte[]` | For byte array (data) environment variables |
| `Timestamp` | `TimeSpan` | Timestamp of the last update (inherited) |
| `VariableType` | `VariableType` | The variable type (inherited) |

### Key Methods and Events

| Member | Description |
|---|---|
| `Dispose()` | Frees resources — **must be called** |
| `ValueChanged` | Event fired when the variable value changes |

### Usage

```csharp
// Access by name
using (DynamicEnvironmentVariable ev = new DynamicEnvironmentVariable("SpeedLimit"))
{
    ev.Value = 130.0;
    Output.WriteLine("SpeedLimit: " + ev.Value);
}

// String environment variable
using (DynamicEnvironmentVariable ev = new DynamicEnvironmentVariable("DriverName"))
{
    ev.StringValue = "Alice";
    Output.WriteLine(ev.StringValue);
}

// Wrap an existing instance
using (DynamicEnvironmentVariable ev = new DynamicEnvironmentVariable(MyNameSpace.MyEnvVar))
{
    ev.Value = 99;
}

// Subscribe to value changes
DynamicEnvironmentVariable ev = new DynamicEnvironmentVariable("SpeedLimit");
ev.ValueChanged += (s, e) =>
{
    DynamicEnvironmentVariable d = (DynamicEnvironmentVariable)s;
    Output.WriteLine("SpeedLimit changed to: " + d.Value);
};
// remember to dispose
ev.Dispose();
```

---

## Cross-Cutting Rules

### Always dispose `DynamicEnvironmentVariable`
`DynamicEnvironmentVariable` allocates resources. Always use a `using` block or call `Dispose()` explicitly. The remarks state: *"Be sure to dispose the object when it is not needed any more."*

### Single-string constructor — name only, no namespace
`new DynamicEnvironmentVariable("SpeedLimit")` takes the variable name alone. This is different from `DynamicSystemVariable` which requires `(namespace, variableName)`. Do not pass a namespace as the first argument — it is not a namespace separator.

### `Value` is double-only
`Value` returns and accepts `double`. For string variables use `StringValue`; for byte array variables use `ByteArrayValue`. There is no `Int64Value` or array value property — environment variables have a simpler type set than system variables.

### `DynamicEnvironmentVariable` is Framework 4.x only
There is no .NET 8+ entry in the version information. On .NET 8+ projects, use generated environment variable classes directly. Do not use `DynamicEnvironmentVariable` in a .NET 8+ project.

### `[OnChange]` vs `[OnUpdate]` for environment variables
Both work for environment variables on Framework 4.x, same as system variables.
- `[OnChange]` — fires only when the value changes.
- `[OnUpdate]` — fires on every update regardless of whether the value changed.

---

## Version Traps

### `DynamicEnvironmentVariable` is not available on .NET 8+
The class has no .NET 8+ version entry. Using it in a .NET 8+ project will fail. Use generated classes directly or search the docs for the current .NET 8+ approach: `"environment variable .NET 8"`.

### `EnvironmentVariable` base class is also Framework 4.x only
The `EnvironmentVariable` base class version information only lists .NET 4.x from CANoe 7.0 — no .NET 8+ entry. On .NET 8+, the environment variable access model may differ. Search docs before using in a .NET 8+ project.

### No struct support
Unlike `DynamicSystemVariable`, there is no `BeginStructUpdate`/`EndStructUpdate` on environment variables. Environment variables do not support struct types.

### No `Int64Value` or array value properties
Environment variables have a simpler value type set than system variables. If you need typed integer or array access, you are likely dealing with a system variable, not an environment variable.

---

## Common Mistakes

**1. Passing a namespace to `DynamicEnvironmentVariable` constructor**
`new DynamicEnvironmentVariable("MyNameSpace", "MyVar")` is a compile error — only one string parameter is accepted. Use `new DynamicEnvironmentVariable("MyVar")`.

**2. Using `DynamicEnvironmentVariable` in a .NET 8+ project**
No .NET 8+ support. Use the generated class directly or search the docs for the .NET 8+ equivalent.

**3. Forgetting `Dispose()` on `DynamicEnvironmentVariable`**
Resource leak. Always use `using`.

**4. Using `Value` for a string environment variable**
`Value` is `double`-only. Use `StringValue` for string environment variables.

**5. Confusing environment variables with system variables**
Environment variables come from databases and use a single-string constructor. System variables come from `.vsysvar` files and use a two-string constructor (namespace + name). The typed property sets are also different.

**6. Expecting `DynamicEnvironmentVariable` to have `Int64Value` like `DynamicSystemVariable`**
Environment variables do not have `Int64Value`, `DoubleArrayValue`, or `IntegerArrayValue`. Only `Value` (double), `StringValue`, and `ByteArrayValue` are available.
