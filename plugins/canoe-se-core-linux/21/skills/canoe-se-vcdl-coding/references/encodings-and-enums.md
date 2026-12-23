# Enums and Encodings

Enums and encodings describe how a value's raw representation maps to a physical or textual meaning. This file covers authoring `enum` declarations, linear and textual `encoding` declarations, and the encoding-related attributes you attach to a `typedef`. All of these are data types and must be declared inside a namespace; see `data-types.md` for the surrounding type system and `attributes-and-bindings.md` for attribute syntax.

## Enums

An `enum` declares a set of named literals. The base type after the colon is optional; specify it when you care about the on-the-wire size. Literal values auto-increment from the previous literal when not explicitly assigned.

```vcdl
version 2.0;

namespace MyNamespace
{
    enum MyEnum : int8
    {
        Literal1 = 1,
        Literal2,       // auto-assigned 2
        Literal3 = 5,
        Literal4        // auto-assigned 6
    }
}
```

Auto-increment always continues from the most recent value: `Literal2` becomes `2` (one past the explicit `1`), and `Literal4` becomes `6` (one past the explicit `5`). An enum is internally represented as a textual encoding — each literal name is the display text for its integer value — so the same coverage and uniqueness reasoning that applies to textual encodings applies here too.

More enum details:

- Enums must be declared at **namespace level** (not nested in a struct, interface, or service).
- The **default base type is unreliable — always specify it explicitly.** The vCDL 2.0 data-types page states `int64`, but DDS-mapping context reports 32-bit, and the 1.4 docs use a different rule entirely. The default is both version-dependent and context-dependent; never rely on it.
- A literal may carry a `[Display="..."]` attribute to give it a separate display string, e.g. `[Display="nothing to do"] Waiting = -2`.
- Enum literals are often written unqualified when context is unambiguous (`= RED`). If qualification is required, use dot notation (`= Color.RED`), not `Color::RED`.

## Linear encodings

A linear `encoding` defines a piecewise affine transformation from a raw input value to a physical value. The base type after the colon is the encoded data type. Since vCDL 2.0 the encoded data type must be **specified explicitly** and must be one of `int`, `int32`, `int64`, `uint`, `uint32`, `uint64`, `float`, or `double`. Each entry is an expression in `x` (the raw value) together with a `where` clause describing the input range over which that expression applies.

The ranges should be **contiguous, non-overlapping, and cover the entire input domain**. Overlapping ranges are a compile **error**; a gap (uncovered domain) does not block import but leaves values in the gap unmapped at runtime. The last entry may omit its `where` clause to act as the "everything else" branch and close the domain.

> The `where`-range rules below apply to **integer-typed** encodings. For **`float`/`double`-typed** encodings: `where` clauses produce a validation **warning** ("floating point based linear encoding may not contain ranges") but the file still loads successfully. A **default value** (a final entry with no `where` clause) on a float encoding is a hard **error** ("Float based encodings must not have a default value") that blocks import. The correct form for a float encoding is a single plain `a*x+b` entry with no `where` clause and no default value.

> An encoding is tied to one encoded data type and cannot be shared across members of different types (since vCDL 2.0): if you need the "same" mapping for both an `int32` and an `int64` member, declare two encodings with distinct names.

```vcdl
version 2.0;

namespace MyNamespace
{
    [Unit="°F"]
    encoding MyLinearEncoding : int32
    {
        10 * x      where x < -20,
        -x          where -20 <= x <= 20 [Unit="°C"],
        -20 * x - 30,
    }
}
```

Per-range attributes are allowed and are written after the `where` clause, for example `[Unit="°C"]` on the middle range above (so individual segments can carry their own unit while the encoding carries one for the rest).

### `where` range syntax

The single-bound forms compare `x` against one value:

```vcdl
where x < value
where x <= value
where x > value
where x >= value
```

The two-sided forms bound `x` on both ends in a single comparison, and every mix of `<` / `<=` is allowed:

```vcdl
where -20 <= x <= 20
where -20 <= x <  20
where -20 <  x <= 20
where -20 <  x <  20
```

Rules for `where` clauses:

- **WRONG:** `where -20 <= x && x <= 20` — do not split a two-sided range with `&&`.
- **RIGHT:** `where -20 <= x <= 20` — write it as a single chained comparison.
- The variable is always `x`; no other name is permitted.
- `x` must be on the **left** of each comparison. **WRONG:** `where 20 >= x`. **RIGHT:** `where x <= 20`.

## Textual encodings

A textual `encoding` maps discrete raw values to text. Each entry is a string literal with a `where x == value` clause; an optional per-entry `[Display="..."]` attribute supplies a separate display string.

```vcdl
version 2.0;

namespace MyNamespace
{
    encoding MyTextualEncoding : int16
    {
        "one" where x == 0 [Display="Display value for one"],
        "two" where x == 1,
    }
}
```

## Implementation, raw, and physical values

The encoding attributes below only make sense against vCDL's three value domains:

- **Implementation value** — the value the application/ECU code works with; its data type is the one declared.
- **Raw value** — the value on the wire/bus; if not defined explicitly it equals the implementation value.
- **Physical value** — the decoded physical quantity (e.g. °C) the encoding produces.

`Impl2Phys` maps implementation→physical, `Raw2Phys` maps raw→physical, and `RawType` sets the raw type. The remaining cross-domain conversion is derived from these two mappings, so the mappings must be invertible over the value ranges you actually use. Access details are consumer-side and out of scope here; for runtime access patterns, see the consumer-side coding agents.

## Typedef encoding attributes

A `typedef` can carry attributes that wire encodings and raw/physical conversion onto a type. The relevant attributes are `Impl2Phys` (the implementation-to-physical encoding(s), referencing the encodings by name), `Raw2Phys` (a raw-to-physical expression in `x`), `RawType` (the raw integer type), and `Unit`. This is the preferred style when several members should share the same semantics. A linear encoding may also be written **inline** instead of by name; if both `Impl2Phys` and `Raw2Phys` are inline, an inline `Unit` applies to both.

```vcdl
version 2.0;

namespace MyNamespace
{
    encoding LinearEncoding : int32
    {
        x,
    }

    encoding TextualEncoding : int32
    {
        "off" where x == 0,
        "on"  where x == 1,
    }

    [Impl2Phys={LinearEncoding, TextualEncoding}, Raw2Phys=3 * x + 2, RawType=int32, Unit="°C"]
    typedef Temperature = int32;
}
```

You can also attach encoding attributes directly to a specific declaration (member/variable) instead of introducing a reusable typedef:

```vcdl
version 2.0;

namespace MyNamespace
{
    interface IValues
    {
        [Impl2Phys=0.02 * x, Raw2Phys=0.1 * x, RawType=int16, Unit="°C"]
        provided data int32 inlineTemperature;
    }
}
```

Inline attachment is valid, but in CANoe it typically materializes as a generated encoded type distinct from the plain declared base type. Use a named `typedef` when you want explicit reuse and stable, intentional type naming.

Note the `typedef Name = Type;` order (name first), which is the reverse of C/C++ — see `data-types.md`. For general attribute placement, inheritance, and namespace-qualified attribute names, see `attributes-and-bindings.md`.

## When a detail is uncertain

The exact set of attributes accepted on a typedef, and the precise semantics of combining multiple `Impl2Phys` encodings, can vary by CANoe version. If you need a guarantee, do not invent syntax: query the Vector AI Knowledge Server (e.g. `linear encoding`, `textual encoding`) and read the top hits, then confirm with a minimal build (see `references/data-sources-and-validation.md`) — the build's errors are authoritative.

## Common Mistakes

### `&&` in a `where` range

A linear/textual `encoding` range is a single chained comparison, not a boolean expression. There is no `&&`.

```vcdl
// WRONG
... where -20 <= x && x <= 20

// RIGHT
... where -20 <= x <= 20
```

Write both bounds as one chained expression; splitting them with `&&` is a syntax error.

### `x` placement in a range

`x` must be on the **left** of each simple comparison, and `x` is the only variable name allowed as the range variable. Do not rename it or put it on the right.

```vcdl
// WRONG: x on the right
... where 20 >= x

// WRONG: a different variable name
... where -20 <= t <= 20

// RIGHT
... where x <= 20
... where -20 <= x <= 20
```

Valid forms: `where x < v`, `where x <= v`, `where x > v`, `where x >= v`, and the chained `where lo <= x <= hi` (with `<` / `<=` in either or both positions).

### Encoding ranges that leave gaps or overlap

The set of `where` ranges in a linear encoding should be **contiguous, non-overlapping, and cover the entire input domain**. The vCDL compiler raises an error when ranges **overlap** (e.g. `where x >= 0` and `where x <= 10` co-exist). A **gap** (uncovered domain) does not always produce an error at import — but leaves values in the gap unmapped at runtime. The right form always closes the domain with an open final segment (no `where`).

```vcdl
// WRONG: the gap -20 <= x <= 20 is never covered, and there is no open final segment
encoding FahrenheitFromC : int32
{
    10 * x        where x < -20,
    -20 * x - 30  where x > 20,
}
```

```vcdl
// RIGHT: segments are contiguous and the final (open) segment closes the domain
encoding FahrenheitFromC : int32
{
    10 * x        where x < -20,
    -x            where -20 <= x <= 20,
    -20 * x - 30,   // open final segment covers x > 20
}
```

Overlapping or gapped ranges are a validation error for integer-typed encodings; a missing final open segment leaves the tail of the domain unmapped.

### `where` clause or default value on a `float`/`double` encoding

For **`float`/`double`-typed** encodings the rules differ from integer-typed ones. A `where` clause produces a validation **warning** and the file still loads, but a **default value** (final entry without `where`) is a hard **error** that blocks import entirely. The correct form is a single plain `a*x+b` entry with no `where` clause.

```vcdl
// WRONG: default (open) segment on a float encoding — hard error at import
encoding SpeedFloat : float
{
    0.01 * x  where x >= 0,
    0.0,                      // default segment — not allowed on float
}

// WRONG: where clause on float — produces a validation warning
encoding SpeedFloat : float
{
    0.01 * x  where x >= 0,
}

// RIGHT: single expression, no where, no default
encoding SpeedFloat : float
{
    0.01 * x,
}
```

Always use a plain scalar expression without `where` for `float` and `double` encodings.

### Missing or implicit encoded data type

Since vCDL 2.0 the encoded data type must be **stated explicitly** after the colon and must be one of `int`, `int32`, `int64`, `uint`, `uint32`, `uint64`, `float`, or `double`. Omitting it or relying on a default produces version-dependent and context-dependent behaviour.

```vcdl
// WRONG: no explicit type
encoding MyEncoding
{
    x,
}

// RIGHT
encoding MyEncoding : int32
{
    x,
}
```

Always write the type explicitly; the default differs between vCDL versions and mapping contexts.

### Reusing one encoding across members of different types

An encoding is tied to the single encoded data type in its declaration and cannot be shared across members whose declared types differ. If you need the same mapping for both an `int32` and an `int64` member, declare two encodings with distinct names.

```vcdl
// WRONG: trying to attach an int32 encoding to an int64 member
encoding MyScale : int32 { 0.1 * x, }

interface IValues
{
    [Impl2Phys=MyScale]
    provided data int64 bigValue;   // type mismatch
}

// RIGHT: declare a matching encoding for each type
encoding MyScale32 : int32 { 0.1 * x, }
encoding MyScale64 : int64 { 0.1 * x, }
```

Declare a separate encoding for each distinct encoded data type you need.
