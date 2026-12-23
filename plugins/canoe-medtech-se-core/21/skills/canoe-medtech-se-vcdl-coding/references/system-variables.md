# System Variables

A `sysvar` declares a system variable in the vCDL data model. Like every other artifact, a `sysvar` must live inside a `namespace`. This file covers authoring `sysvar` declarations only; reading and writing their values from CAPL or C# is a consumer-side concern (see the `canoe-medtech-se-capl-coding` / `canoe-medtech-se-csharp-coding` skills).

> A `sysvar` is a runtime-writable **variable**; a `const` (see `data-types.md`) is a read-only model-time **constant**. They are different artifacts — don't use one where you mean the other. A common reason to author sysvars in vCDL (rather than the GUI dialog) is to create types the dialog cannot, such as system-variable **struct arrays** and **multidimensional arrays**, e.g. `sysvar array<MyStruct, 10> items;` and `sysvar array<array<int32, 3>, 10> grid;`.

## Declaration syntax

A system variable is declared with the `sysvar` keyword, a type, and a name:

```vcdl
sysvar <type> name;
```

Most vCDL types are allowed — primitives (see `data-types.md`), containers (`array<>` / `list<>`, including nested ones), `struct` (including nested structs), `union`, `enum`, and `typedef` — but the CANoe validator restricts the **sysvar's own top-level type**:

- **Integers must be exactly 32- or 64-bit:** `int32`/`uint32`/`int64`/`uint64` (and `int`/`uint`, which are 64-bit aliases). Any other width — `sysvar uint8 x;`, `sysvar int16 y;`, **`sysvar bool b;`** (bool is a 1-bit integer here!), an enum with an 8/16-bit base type, or a `typedef` resolving to a narrow integer — fails with `Integer data types can only be used by system variables if they have bit widths of either 32 or 64 bit`. An enum with **no explicit base type** defaults to 64-bit and is accepted; an explicit `: int32`/`: uint32`/64-bit base also works.
- **Strings must be plain `string`** (unbounded, UTF-8). Encoded variants (`string_utf16`, `string_win1252`, …) fail with `String data types can only be used by system variables if they are unbounded and have UTF8 encoding`.
- **`map<>` is banned everywhere in the type** — as the sysvar type *and* nested inside a struct member: `Type Map is not allowed in System Variable context`.
- `float`, `double`, `time`, `bytes`, and unions are allowed.

The integer/bool/string restrictions apply **only to the top-level scalar type**, not to what's inside: `array<uint8, 3>`, `list<string, 3>`, `array<bool, 2>`, an array of 8-bit enums, and structs with `bool`/narrow-integer/8-bit-enum members all validate fine. Only the `map<>` ban is recursive.

An initial value is **optional**; omit it and the variable takes the type's default.

```vcdl
version 2.0;

namespace MyNamespace
{
    sysvar int32 name_1;                          // no initial value
    sysvar int32 name_3 = 42;
    sysvar string status = "OK";
    sysvar list<int32, 5> values = {1, 2, 3, 4, 5};
}
```

## Initial values

If you provide an initial value, it must be a **constant expression**. That does *not* mean "a single literal": a constant expression may use C-style operators (`+ - * / %`, bitwise, boolean, comparison, `?:`, string concatenation) and may **reference named `const` declarations** (see `data-types.md`). For example, `const int32 BASE = 42;` then `sysvar int32 doubled = BASE * 2;` is valid because `BASE` is a constant. What a constant expression must **not** do is reference another *variable* (another `sysvar`) or any runtime/computed value — there is no executable code in vCDL.

```vcdl
version 2.0;

namespace Telemetry
{
    sysvar int32 temperature = 25;
    sysvar double threshold = 3.5;
    sysvar uint32 enabled = 1;
    sysvar string label = "OK";
}
```

Container initializers use `{ ... }`:

```vcdl
version 2.0;

namespace Telemetry
{
    sysvar list<int32, 5> values = {1, 2, 3, 4, 5};
    sysvar array<uint8, 3> rgb = {255, 128, 0};
}
```

WRONG — `base` is a variable (a `sysvar`), and a constant expression may not reference another variable:

```vcdl
sysvar int32 base   = 42;
sysvar int32 doubled = base * 2;   // ERROR: references a variable
```

RIGHT — reference a `const` (or use a literal); operators are fine:

```vcdl
const  int32 BASE    = 42;
sysvar int32 doubled = BASE * 2;   // OK: BASE is a constant
sysvar int32 fixed   = 84;         // OK: literal
```

## Containers and named types

A `sysvar` can hold a container or a previously declared named type. Keep the declared artifact in the same namespace (or import it; see `data-types.md` for type declarations and `interfaces-and-distributed-objects.md` for how artifacts compose).

```vcdl
version 2.0;

namespace Config
{
    enum Mode { Idle = 0, Active = 1 }
    typedef Temperature = int32;

    sysvar Temperature setpoint = 21;
    sysvar Mode currentMode = Idle;            // enum literal: no type prefix (not Mode.Idle)
    sysvar list<Temperature> history;          // empty list, no initial value
}
```

If you are unsure whether a particular type (for example a nested `struct` initializer) or an enum-value initializer form is accepted as a `sysvar`, do not guess the syntax — validate a minimal example, or query the Vector AI Knowledge Server (e.g. `system variables`).

## Authoring vs. accessing

This file is about *declaring* system variables in vCDL. Reading or writing their values at runtime is a consumer-side task covered by the `canoe-medtech-se-capl-coding` and `canoe-medtech-se-csharp-coding` skills, not vCDL authoring.

## Common Mistakes

### Using `sysvar` instead of `const` for a read-only value

WRONG:
```vcdl
namespace Config
{
    sysvar int32 MAX_RETRIES = 5;   // misleading: this is mutable at runtime
}
```

RIGHT:
```vcdl
namespace Config
{
    const int32 MAX_RETRIES = 5;    // compile-time constant, truly read-only
}
```

A `sysvar` is runtime-writable; if the value should never change, declare it as `const` instead. Mixing them up silently allows unintended runtime modifications.

### Referencing another `sysvar` in an initial value

WRONG:
```vcdl
namespace Telemetry
{
    sysvar int32 base    = 10;
    sysvar int32 doubled = base * 2;   // ERROR: base is a variable, not a constant
}
```

RIGHT:
```vcdl
namespace Telemetry
{
    const  int32 BASE    = 10;
    sysvar int32 doubled = BASE * 2;   // OK: BASE is a const
}
```

Initial values must be constant expressions. Referencing another `sysvar` is a reference to a runtime variable, which is not allowed in a constant expression.

### Using a type-qualified enum literal as an initial value

WRONG:
```vcdl
namespace Config
{
    enum Mode { Idle = 0, Active = 1 }
    sysvar Mode currentMode = Mode.Idle;   // ERROR: do not qualify the literal
}
```

RIGHT:
```vcdl
namespace Config
{
    enum Mode { Idle = 0, Active = 1 }
    sysvar Mode currentMode = Idle;        // OK: unqualified enum literal
}
```

vCDL enum initializers use the bare enumerator name without a type prefix — using `Mode.Idle` is a syntax error.

### Declaring a `sysvar` outside a `namespace`

WRONG:
```vcdl
version 2.0;

sysvar int32 counter = 0;   // ERROR: top-level declaration not inside a namespace
```

RIGHT:
```vcdl
version 2.0;

namespace MyNamespace
{
    sysvar int32 counter = 0;
}
```

Every artifact in vCDL, including `sysvar`, must be declared inside a `namespace` block. Top-level declarations are not valid.

### Using a `sysvar` type for compile-time `const` array sizes or template arguments

WRONG:
```vcdl
namespace Config
{
    sysvar int32 SIZE = 8;
    sysvar array<uint8, SIZE> buffer;   // ERROR: SIZE is not a constant
}
```

RIGHT:
```vcdl
namespace Config
{
    const  int32 SIZE   = 8;
    sysvar array<uint8, SIZE> buffer;   // OK: SIZE is a const
}
```

Array size arguments and other template parameters require constant expressions at compile time; a `sysvar` value is only known at runtime and cannot be used there.
