# System Variables (sysvars)

A system variable lives in CANoe's value pool (not in CAPL memory). You reach it
either by the typed `sysGet/Set` functions or, inside an event handler, by `@this`.
CAPL looks like C, but a sysvar is NOT a C variable: you cannot read or assign it by
its bare name. Every access is fully qualified with its namespace path.

## Decision: how was the variable created?

| Situation | How you access it | Allowed forms |
|---|---|---|
| Declared before measurement start — in a `.vsysvar` file or a vCDL data source (`sysvar` keyword) | typed functions, `@this` in handlers, or direct `@sysvar::` | `sysGetVariable<Type>(...)`, `sysSetVariable<Type>(...)`, `@this`, direct `@sysvar::Ns::Var` (read/write — but see caveat below), also `sysvar::Ns::Var` as a function argument |
| Created at runtime via `sysDefineVariable<Type>(...)` | typed functions ONLY | `sysGetVariable<Type>("Ns","Var")`, `sysSetVariable<Type>("Ns","Var", v)` |

Never guess a declared sysvar's qualified name, regardless of whether the variable came from a `.vsysvar` file or a vCDL data source. If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it to find the namespace path and type. Otherwise read the project's own vCDL and `.vsysvar` files. If you cannot find the variable, ask the user. Note: a vCDL-encoded sysvar reads/writes its **implementation** value through `@` (representation specifiers are never valid on sysvars, see the caveat below).

Rule of thumb: when in doubt, use the **typed `sysGet/sysSet` function form**. It is
correct for every case and is the safest default (see the caveat below). Always
confirm a function exists in topic "System Variables CAPL Functions" before using it.
<!-- Source: System Variables CAPL Functions (topic index) -->

## Direct `@` access vs the function form

`@` reads *and* writes a sysvar directly (the value moves both ways), so it is a peer of
the typed functions, not just a write shortcut. Three flavours — `@this`, bare
`@sysvar::Ns::Var`, and the function form — all interoperate freely (read with one, write
with another; see the mixed example).

```capl
// Inside an event handler, @this is the triggering variable. CLEAN and idiomatic.
on sysvar Eng::Gear
{
  long g;
  g = @this;            // read the value that fired this handler
}
```

```capl
// Direct @sysvar:: access (vsysvar-declared variable). The @-form reads on the right of
// an assignment and writes on the left. Valid CAPL; see the caveat below.
// requires: vsysvar with float Eng::Speed (static "not found" under standalone /r3)
void DirectAccess()
{
  double speed;
  speed = @sysvar::Eng::Speed;       // direct READ (not only writes)
  @sysvar::Eng::Speed = speed + 1.0; // direct WRITE
}
```

```capl
// Function form is the recommended default everywhere. CLEAN with a known sysvar.
// Source: sysGetVariableFloat / sysSetVariableFloat
speed = sysGetVariableFloat(sysvar::Eng::Speed);   // read
sysSetVariableFloat(sysvar::Eng::Speed, 88.5);     // write
```

```capl
// Mixing forms is fine — they target the same value pool slot.
// requires: vsysvar with float Eng::Speed
void MixForms()
{
  double s;
  s = @sysvar::Eng::Speed;                      // @-form read
  sysSetVariableFloat(sysvar::Eng::Speed, s*2); // function-form write of the same var
}
```

NO `.phys` / `.raw` on the `@sysvar::` scalar form. `@sysvar::Eng::Speed.phys` and
`.raw` are a **parse error** (the selector is rejected at compile time) — a scalar sysvar
exposes only its single value through `@` / `sysGetVariable<Type>`. There is no per-sysvar
factor/offset to apply at this level. The *physical* value exists only for **struct / generic-array
members**, reached with `sysGetVariableMemberPhys` / `sysSetVariableMemberPhys` (see "Struct
and array sysvars"), not with a `.phys` selector.

IMPORTANT: the bare direct form `@sysvar::Ns::Var` (both read and write) is valid CAPL
when the namespace is defined in a supplied `.vsysvar`. For maximum clarity and
tool-portability, prefer the typed function form (`sysGetVariable<Type>` /
`sysSetVariable<Type>`) or pass `sysvar::Ns::Var` as a function argument. Use `@this` only
inside `on sysvar` / `on sysvar_update` handlers.

## Typed-function matrix (logical type -> suffix)

There is NO `Int`, `Word`, `Bool`, `Double`, `Char`, or `Byte` family. Pick the suffix
by the variable's declared sysvar type, not by your CAPL local's type.
<!-- Source: System Variables CAPL Functions (topic index): exact suffixes that exist -->

| Variable's sysvar type | Define | Get / Set suffix | CAPL value type |
|---|---|---|---|
| Integer (`int`/`word`/`byte`/`bool`, signed or unsigned 32-bit) | `sysDefineVariableLong` | `Long` | `long` (for an unsigned view, read with the `DWord` suffix or assign into a `dword`) |
| 64-bit integer (`int64`) | `sysDefineVariableLongLong` | `LongLong` | `int64` |
| unsigned 32-bit (read-as-unsigned) | (define as Long) | `DWord` | `dword` |
| unsigned 64-bit (`qword`) | (define as LongLong) | `QWord` | `qword` |
| Float / double | `sysDefineVariableFloat` | `Float` | `double` (note: `sysGetVariableFloat` returns `double`) |
| String | `sysDefineVariableString` | `String` | `char[]` buffer (Get needs buffer + size) |
| Data (byte blob) | `sysDefineVariableData` | `Data` | `byte[]` buffer + length |
| Float array | `sysDefineVariableFloatArray` | `FloatArray` | `double[]` / `float[]` |
| Long array | `sysDefineVariableLongArray` | `LongArray` | `long[]` |

Get forms differ by family — do NOT assume a value-return form for the buffer/array types:

- **Scalar numeric** (`Long`, `LongLong`, `Float`, `DWord`, `QWord`): two get shapes —
  `sysGetVariable<Type>(SysVarName)` *returns the value* (or 0 on error), and
  `sysGetVariable<Type>(SysVarName, <type>& out)` *returns a status code* (0 = ok, 2 = not
  found, 4 = wrong type) and writes the value into `out`.
- **Buffer / array** (`String`, `Data`, `FloatArray`, `LongArray`): NO value-return and NO
  `<type>& out` form. You pass a caller-provided buffer/array plus its size and read a `long`
  status code: `sysGetVariableString(name, char buf[], long size)`,
  `sysGetVariableData(name, byte buf[], long& copiedBytes)`,
  `sysGetVariableFloatArray(name, float vals[], long size)`,
  `sysGetVariableLongArray(name, long vals[], long size)`. Status: 0 ok, 1 namespace not found,
  2 var not found, 3 no write right, 4 wrong type (`Data` adds 5 = buffer too small).

Set forms (all families): `sysSetVariable<Type>("Ns","Var", value)` or
`sysSetVariable<Type>(sysvar::Ns::Var, value)`; the array/buffer setters also take a size
(e.g. `sysSetVariableFloatArray(name, vals, elcount(vals))`). All return 0 on success.

```capl
// Typed access, function form (CLEAN). Eng::Gear is int, Eng::Mode is string.
// Source: sysGetVariableLong, sysGetVariableDWord, sysGetVariableString
void TypedAccess()
{
  long  gear;
  dword uval;
  char  modeBuf[64];

  gear = sysGetVariableLong(sysvar::Eng::Gear);      // integer sysvar -> Long family
  sysSetVariableLong("Eng", "Gear", gear + 1);       // string-pair form is equivalent
  uval = gear;  // unsigned view: assign the long into a dword (CAPL converts on assignment; no (type) cast)

  sysGetVariableString(sysvar::Eng::Mode, modeBuf, elcount(modeBuf));  // string needs a buffer
  sysSetVariableString(sysvar::Eng::Mode, "run");
}
```

## Create variables at runtime (define + namespace)

Use `sysDefineNamespace` then `sysDefineVariable<Type>`. Long/Float arrays take
`(initialValues[], arraySize[, min, max])`; Long/Float take an optional `(min, max)`.
A runtime-defined variable must be reached through the functions, never through `::`.
<!-- Source: sysDefineNamespace, sysDefineVariableLong/Float/String -->

```capl
// Define, then access via functions. CANoe-runtime-only — do NOT expect standalone compile.
// requires: CANoe (sysDefine* rejected by standalone CANalyzer /r3:
//           "function is not allowed within the current context")
void SetupDynamicSysvars()
{
  long rc;
  sysDefineNamespace("Dyn");
  sysDefineVariableLong("Dyn", "Counter", 0);          // form: ("Ns","Var", initial)
  sysDefineVariableFloat("Dyn", "Temperature", 20.0);
  sysDefineVariableString("Dyn", "Mode", "init");

  sysSetVariableLong("Dyn", "Counter", 5);
  rc = sysGetVariableLong("Dyn", "Counter");
}
```

```capl
// WRONG -- you cannot use the :: / @sysvar:: notation on a runtime-defined variable.
//          That notation only exists for sysvars declared in a .vsysvar file.
sysDefineVariableLong("Dyn", "Counter", 0);
@sysvar::Dyn::Counter = 5;     // compile error: Dyn::Counter is not in any .vsysvar
```

## Struct and array sysvars

Struct/generic-array members use the `sysvarMember::` prefix (NOT `sysvar::`) and
`sysGetVariableMemberPhys` / `sysSetVariableMemberPhys` (physical value, `double`).
Wrap multi-member writes in `sysBeginVariableStructUpdate` / `sysEndVariableStructUpdate`
(both take the `sysvar::` struct name) so the variable never shows a half-updated state.
<!-- Source: sysSetVariableMemberPhys, sysBeginVariableStructUpdate, sysGetVariableArrayLength -->

For array sysvars, `sysGetVariableArrayLength(sysvar::Ns::Arr)` returns the element
count; index a single element with `sysvarMember::Ns::Arr[i]`.

```capl
// CORRECT: atomic struct update, member read, and array iteration. (CLEAN)
void UpdateCell()
{
  double v;
  dword  len, i;

  sysBeginVariableStructUpdate(sysvar::Bat::Cell);                 // sysvar:: for the struct
  sysSetVariableMemberPhys(sysvarMember::Bat::Cell.Voltage, 3.7);  // sysvarMember:: for members
  sysSetVariableMemberPhys(sysvarMember::Bat::Cell.Temp, 25.0);
  sysEndVariableStructUpdate(sysvar::Bat::Cell);                   // must pair with Begin
  sysGetVariableMemberPhys(sysvarMember::Bat::Cell.Voltage, v);    // out-param is double&

  len = sysGetVariableArrayLength(sysvar::Math::Vec);              // element count
  for (i = 0; i < len; i++)
    sysGetVariableMemberPhys(sysvarMember::Math::Vec[i], v);       // element by index
}
```

## Misc: limits, timestamps, reset

`sysGetVariableMin` / `sysGetVariableMax` write the bound into a reference parameter whose
type must match the variable (float -> `double&`, long -> `long&`). `sysGetVariableTimeNS`
returns the last-update time (`int64`, ns). `sysResetValue(sysvar::Ns::Var)` resets one
variable; `sysResetValues("Ns")` resets a whole namespace recursively to initial values.
<!-- Source: sysGetVariableMin, sysGetVariableTimeNS, sysResetValue, sysResetValues -->

```capl
// Eng::Speed is a float sysvar, so Min/Max use double out-params.
// requires: vsysvar with Eng::Speed (static "not found" under standalone /r3) AND
//           CANoe for the reset family — sysResetValues is rejected standalone
//           ("function is not allowed within the current context"); sysResetValue is
//           in the same context-restricted family.
void InspectMeta()
{
  int64  tsNs;
  double minV, maxV;
  tsNs = sysGetVariableTimeNS(sysvar::Eng::Speed);
  sysGetVariableMin(sysvar::Eng::Speed, minV);   // out-param type must match the sysvar
  sysGetVariableMax(sysvar::Eng::Speed, maxV);
  sysResetValue(sysvar::Eng::Speed);             // one variable
  sysResetValues("Eng");                         // entire namespace
}
```

## Events on system variables

This file owns sysvar event dispatch. Semantics:

- `on sysvar` and `on sysvar_change` fire only when the value actually changes.
- `on sysvar_update` fires on every update, even if the value is unchanged.

The event specifier is the full path with `::` separators (e.g. `Eng::Gear`), and the
variable must exist at compile time. Inside the handler, `@this` is the triggering
variable; `this.time_ns` is the change time (ns), `this.name` / `this.namespace` give its
name strings. One handler can cover several variables: `on sysvar (A::x | B::y)` (`@this`
usable only if all share a type). For a struct/array member, use `on sysvarMember`.
(For periodic actions, see `events-and-timers.md`.)
<!-- Source: on sysVar -->

```capl
// CORRECT (CLEAN).
on sysvar Eng::Gear
{
  write("Gear changed to %d at %d ns", @this, this.time_ns);
}

on sysvar_update Eng::Speed
{
  write("Speed updated (maybe unchanged): %.1f", @this);   // fires even with no change
}
```

## Anti-patterns

```capl
// WRONG -- these typed families do not exist.
gear = sysGetVariableInt(sysvar::Eng::Gear);    // no Int family
flag = sysGetVariableBool(sysvar::Eng::Flag);   // no Bool family
n    = sysGetVariableWord(sysvar::Eng::Count);  // no Word family
// CORRECT: integers use the Long family (read as DWord, or assign into a dword, for unsigned).
gear = sysGetVariableLong(sysvar::Eng::Gear);
```

```capl
// WRONG -- bare variable name; a sysvar has no C-style identifier.
Gear = 3;
value = Gear;
// CORRECT: fully qualified access through the function form.
sysSetVariableLong(sysvar::Eng::Gear, 3);
value = sysGetVariableLong(sysvar::Eng::Gear);
```

```capl
// WRONG -- inventing a namespace that is not in any .vsysvar and was never defined.
sysSetVariableLong(sysvar::MadeUp::Thing, 1);   // -> sysvar_namespace_not_found (blocker)
// CORRECT: use a namespace from the supplied .vsysvar JSON, or create it first
//          with sysDefineNamespace + sysDefineVariableLong.
```

Do not use `lookupSysvar` -- it is poorly documented; use the typed functions instead.

## Common Mistakes

### Using `sysvar::` notation for a runtime-defined sysvar

```capl
// WRONG — sysvar:: used for a runtime-defined variable; compiles but returns 0
sysDefineVariableLong("Runtime", "counter", 0);
@sysvar::Runtime::counter = 5;  // silently does nothing
```

```capl
// RIGHT
sysDefineVariableLong("Runtime", "counter", 0);
sysSetVariableLong("Runtime", "counter", 5);

long v;
v = sysGetVariableLong("Runtime", "counter");
```

The `sysvar::`-prefixed notation only works for sysvars declared in a vsysvar file. If the variable was created via `sysDefineVariable<Type>`, you must use `sysGetVariable<Type>("ns", "name")` / `sysSetVariable<Type>("ns", "name", value)`. Mixing these is a very common source of "compiles but returns zero" bugs.

### Using `lookupSysvar`

```capl
// WRONG — lookupSysvar behavior is poorly documented; failure modes are opaque
long h;
h = lookupSysvar(sysvar::MyNS::speed);
```

```capl
// RIGHT — explicit typed getter; well-defined behavior
long speed;
speed = sysGetVariableLong("MyNS", "speed");
```

`lookupSysvar` has thin documentation and unclear failure modes. Default to `sysGetVariable<Type>("ns", "name")`.

### Using `sysvar::` in an event handler for a runtime-defined variable

```capl
// WRONG — on sysvar with a runtime-defined variable is never triggered
sysDefineVariableLong("Runtime", "counter", 0);
on sysvar Runtime::counter { }  // never fires for runtime-defined vars
```

```capl
// RIGHT — on sysvar events only work for variables declared in vsysvar files
// For runtime-defined variables, poll or use a different signalling mechanism
```

Event handlers `on sysvar`, `on sysvar_change`, and `on sysvar_update` only fire for variables declared in a vsysvar file. They do not trigger for variables created with `sysDefineVariable<Type>`.

### Omitting the closing quote in `sysSetVariable<Type>` namespace argument

```capl
// WRONG — missing closing quote on namespace string causes a compile error
sysSetVariableLong("MyNamespace, "counter", 1);
```

```capl
// RIGHT
sysSetVariableLong("MyNamespace", "counter", 1);
```

Both the namespace and variable name must be properly quoted string literals. A missing quote is easy to miss and produces a confusing compile error.
