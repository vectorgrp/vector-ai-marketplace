# Data Types

vCDL's type system looks like C/C++ at a glance — `int32`, `struct`, braces — but the resemblance hides traps: `typedef` reads backwards, containers use angle brackets instead of `T[]`, and unlike CAPL, vCDL has true unsigned integer types. This file covers the types you compose when authoring a vCDL file: primitives, containers, structs, and typedefs. Every type must be declared inside a namespace.

## Primitive types

| Type | Description |
|------|-------------|
| `void` | No value (used as a method return type) |
| `bool` | Boolean (`true` / `false`) |
| `int<n>` (`n = 1..64`, e.g. `int8`, `int16`, `int32`, `int64`) | Signed integers of the given bit width |
| `int` | Signed integer — an **alias for `int64`** (fixed 64-bit), not a platform-dependent width |
| `uint<n>` (`n = 1..64`, e.g. `uint8`, `uint16`, `uint32`, `uint64`) | Unsigned integers of the given bit width |
| `uint` | Unsigned integer — an **alias for `uint64`** (fixed 64-bit), not a platform-dependent width |
| `float` | Single-precision floating point |
| `double` | Double-precision floating point |
| `string` | Character string |
| `time` | Time value |
| `bytes` | Binary blob (raw byte data) |

> vCDL **has** unsigned integer types (`uint8`..`uint64`, `uint`). This is unlike CAPL, where there is no `unsigned` keyword and you reach for `word`/`dword`/`qword` instead. In vCDL, write the unsigned type directly.

> The width-less `int` / `uint` are **fixed 64-bit** (`int` = `int64`, `uint` = `uint64`). The docs state these were introduced in vCDL 2.0 specifically to remove a pitfall for developers used to C/C#/Java where a bare `int` is platform/compiler dependent. Do not treat `int`/`uint` as "platform width" — if you need a specific on-the-wire size, write `int8`..`int64` / `uint8`..`uint64` explicitly.

### `bytes` vs `list<uint8>`

`bytes` is an opaque blob: you cannot index individual elements, but the whole value can be copied in and out in bulk, which is much faster. A `list<uint8>` carries internal control data and supports per-element access. Prefer `bytes` over `list<uint8>` for larger raw payloads where you do not need per-element access.

### Encoded `string` variants

`string` is `string_utf8`. vCDL also defines encoding-tagged string types whose character encoding is part of the type: `string_utf8`, `string_utf16`, `string_win1252`, `string_iso88591`, `string_iso88592`. Use a tagged variant when you need a specific character encoding without setting a separate `Encoding` attribute.

```vcdl
version 2.0;

namespace SensorModel
{
    struct SensorData
    {
        uint8  channelCount;
        int32  offset;
        double temperature;
        string label;
        bytes  rawFrame;
    }
}
```

## Container types

Containers wrap an element type `T` in **angle brackets**. There are two kinds: fixed-length arrays and variable-length lists.

```vcdl
version 2.0;

namespace Buffers
{
    struct Examples
    {
        // Array: fixed length N
        array<uint8, 64> frame;

        // List: variable length
        list<float>        samples;        // unbounded
        list<float, 20>    bounded;        // at most 20 elements
        list<float, 5, 20> ranged;         // at least 5, at most 20 elements
        list<float, 5, _>  minOnly;        // at least 5, no upper bound (underscore = open)

        // Lengths may be integer expressions or named constants:
        array<uint8, 5+7>      sized;       // expression length
        array<bool, (32 >> 1)> shifted;     // parentheses REQUIRED around shift / non +-*/% expressions

        // Map: associative key -> value
        map<int32, string> labels;         // keyed by int32, string values
    }
}
```

| Form | Meaning |
|------|---------|
| `array<T, N>` | Fixed length, exactly `N` elements |
| `list<T>` | Variable length, unbounded |
| `list<T, max>` | Variable length, up to `max` elements |
| `list<T, min, max>` | Variable length, between `min` and `max` elements |
| `list<T, min, _>` | Variable length, only a minimum (`_` = open upper bound) |
| `map<K, V>` | Associative map from key type `K` to value type `V` (nests, e.g. `map<string, map<string, int32>>`) |

Container lengths need not be literals: they may be integer expressions or references to named `const` declarations (see Constants below). Any length expression using an operator other than `+ - * / %` (e.g. a shift `>>`) must be parenthesized: `array<bool, (32 >> 1)>`.

Do not use C-style `T[]` array syntax — use the angle-bracket forms.

```vcdl
// WRONG — C-style array syntax
uint8 frame[64];
list samples<float>;

// RIGHT — angle brackets, element type first, sizes after
array<uint8, 64> frame;
list<float> samples;
```

## Structs

A `struct` is a composite type whose members may be primitives, container types, or other structs — so structs can nest.

```vcdl
version 2.0;

namespace Diagnostics
{
    struct ErrorInfo
    {
        uint64 ErrorCode;
        string ErrorMessage;
    }

    struct DeviceInfo
    {
        string StationName;
        string VendorName;
        uint32 VendorId;
        uint32 DeviceId;
        string MacAddress;
    }
}
```

Structs nesting structs and containers:

```vcdl
version 2.0;

namespace Telemetry
{
    struct Sample
    {
        time   timestamp;
        double value;
    }

    struct Channel
    {
        string         name;
        list<Sample>   history;   // list of structs
        array<bool, 8> flags;     // fixed-length array member
    }
}
```

Member names follow the reserved-keyword rule below: a struct member cannot be named `data`.

A struct can also **`embed`** another struct, which splices all of that struct's members directly into the current one (distinct from declaring a struct-typed member, which nests it):

```vcdl
struct Header { uint16 id; time stamp; }

struct Message
{
    embed Header;        // id and stamp become members of Message itself
    bytes payload;
}
```

## Typedefs

A `typedef` gives a name to an existing type. The syntax is **`typedef Name = Type;`** — the name comes first, the type after the `=`. This is the **reverse** of C/C++ (`typedef Type Name;`). Typedefs are only allowed inside a namespace.

```vcdl
version 2.0;

namespace Aliases
{
    typedef Temperature    = int16;
    typedef RecordDataList = list<uint8>;
    typedef FloatList2D    = list<list<float>>;   // typedef of a nested container
}
```

```vcdl
// WRONG — C/C++ order (type first)
typedef int16 Temperature;

// RIGHT — vCDL order (name first, type after =)
typedef Temperature = int16;
```

Typedefs can also carry encoding attributes (`Impl2Phys`, `RawType`, `Unit`, and related) that define how a raw value maps to a physical value. Those attributes and the encodings they reference are covered in `encodings-and-enums.md` and `attributes-and-bindings.md` — not duplicated here.

## Constants (`const`)

A `const` declares a named, read-only model value. The syntax is `const <Type> NAME = <constant-expression>;`. Constants support both simple types (`int`, `double`, `float`, `bool`, `string`) and complex types (`array`, `struct`). Constants **must** be declared inside a namespace — a `const` at file scope (before any `namespace` block) fails validation.

```vcdl
version 2.0;

namespace Math
{
    const int32          arraySize    = 3;
    const string         appIdentifier = "MyApplication";
    const array<bool, 3> someArray    = {0, 0, 1};

    struct SomeStruct { int32 x; double y; }
    const SomeStruct     someStructValue = {12, 42.2};
}
```

In vCDL 2.x, `const` is not a classic compile-time constant in the vCDL 1.x sense; it is imported into the model as a named read-only value (`NamedConstantValue`). Its initializer still must be a constant expression (literals, other `const`s, operators — see `encodings-and-enums.md` and `system-variables.md` for the constant-expression rules). Constants can parameterize attributes (e.g. `[Binding=BindingName]`) and container lengths (e.g. `array<uint8, arraySize>`), and are referenced from application models by qualified name (CAPL `Math::arraySize`, C# `Math.arraySize.Value`). Note: C# currently supports only constants of **primitive** types. `const` is distinct from `sysvar` (a runtime-writable system variable — see `system-variables.md`).

## Enums

`enum` is its own kind of named type, internally backed by a textual encoding, with base-type and auto-increment rules that belong with encodings. Enums are documented in `encodings-and-enums.md`; use that reference when declaring an `enum`.

When an enum value is qualified, use dot notation (`EnumName.EnumValue`), not namespace notation (`EnumName::EnumValue`).

## Reserved keywords

`data` is a **contextual keyword** in vCDL — it is the member-type token in interface declarations (`provided data int32 x;`). The vCDL compiler currently accepts `data` as a struct-member name, sysvar name, or method-parameter name without error. To avoid ambiguity and future compatibility risk, this skill recommends **not using `data` as an identifier** where a more descriptive name is possible (e.g. `recordData` instead of `data` for a method parameter). If a future validator version tightens the restriction, `ValidateAndImport` will report the conflict — rename and re-validate.

```vcdl
version 2.0;

namespace Records
{
    typedef RecordDataList = list<uint8>;
    struct RecordIdentifier { uint32 id; }

    interface IRecordStore
    {
        // Accepted by validator, but avoid for clarity:
        // provided method void WriteNotification(RecordIdentifier identifier, RecordDataList data);

        // Preferred — descriptive name avoids any ambiguity:
        provided method void WriteNotification(RecordIdentifier identifier, RecordDataList recordData);
    }
}
```

## Unions

vCDL supports `union` — a composite type with exactly one active member at a time. Unions are declared at namespace level (named, never inlined). The active member is selected by a discriminator.

```vcdl
version 2.1;

namespace Demo
{
    union Location
    {
        Position RelativePos [ExplicitDiscriminatorValues={0, 3}];
        Position AbsolutePos [ExplicitDiscriminatorValues={4, 6}];
        float    Distance    [ExplicitDiscriminatorValue=7];
    }

    struct LocContainer { uint16 valid; [Discriminator=valid] Location loc; }
}
```

Version note: this snippet uses vCDL 2.1 attribute casing (`ExplicitDiscriminatorValue` / `ExplicitDiscriminatorValues`, `Discriminator`). Legacy variants (`discriminatorValues` in 1.4 and `DiscriminatorValue` / `DiscriminatorValues` in 2.0) may still be encountered in older models.

## Bitfields

Bitfields assign named interpretations to groups of bits. They are declared with `bitfields` at namespace level. A `group` can have an optional mask and maps values with `where x == ...` expressions.

Authoring guidance: avoid introducing new bitfields when possible. Prefer one of these alternatives for new models:

- `enum` / textual `encoding` when values represent named states.
- explicit integer or boolean members (for example separate flags) when individual bits are consumed independently.
- typed members plus linear/textual encodings when a physical/semantic mapping is required.

When an existing vCDL file already contains bitfields, keep and maintain them as-is unless the task explicitly includes a model refactoring.

```vcdl
bitfields Speakers
{
    group 0x0F { "FL" where x == 1 << 0 [Display="Front Left"], "All" where x == 0x0F, }
}
```

Rules to keep in mind:

- Group masks must not overlap.
- Item names are strings and may carry `[Display="..."]`.
- A bitfield is referenced from an integer-typed element via the `bitFields` attribute; it is not a standalone named type.

## Fixed-layout struct/union types

Structs and unions can use fixed memory/network layout attributes:

- `BitCount` / `RawBitCount`: internal vs network bit count for the type; must cover member layout.
- `RelOffset`: bit offset of a struct member relative to its predecessor (or to the start for the first member).
- `Optional`: marks a struct member as optional (`none` in literals).

Use these when an external protocol or memory contract requires exact layout semantics.

## Where these types are used

These types are the building blocks for interface members and distributed objects. For declaring `interface` members of these types (with `provided`/`consumed`/`internal` direction), embedded DOs, and DO instantiation, see `interfaces-and-distributed-objects.md`. (Accessing the resulting distributed objects from CAPL or C# is out of scope for this skill — see the `canoe-medtech-capl-coding` / `canoe-medtech-csharp-coding` skills.)

## Common Mistakes

### `typedef` written in C order

```vcdl
// WRONG
typedef int16 Temperature;

// RIGHT
typedef Temperature = int16;
```

`typedef` is name-first, type-after-`=` — the reverse of C/C++. This applies to container typedefs too: `typedef RecordDataList = list<uint8>;`.

---

### Using `data` as an identifier name

```vcdl
// Accepted by the vCDL compiler, but avoid for clarity:
provided method void WriteNotification(RecordIdentifier identifier, RecordDataList data);

// Preferred — descriptive and unambiguous:
provided method void WriteNotification(RecordIdentifier identifier, RecordDataList recordData);
```

`data` is the member-type keyword (`provided data int32 x;`). The vCDL compiler currently accepts it as a struct-member name, sysvar name, or method-parameter name, but using it as an identifier is confusing and risks future breakage if the restriction tightens. Prefer a descriptive name like `recordData`.

---

### C-style array syntax `T[]`

```vcdl
// WRONG: validation rejects this syntax
uint8 frame[64];
float[] samples;
int32[] values;

// RIGHT: angle-bracket containers with explicit sizes
array<uint8, 64> frame;       // fixed length
list<float> samples;           // unbounded
list<float, 20> capped;        // max 20 elements
list<float, 5, 20> ranged;     // min 5, max 20 elements
list<float, 5, _> minOnly;     // min 5, open upper bound
```

vCDL has no `T[]` arrays. Using C-style array syntax is a validation error — the parser rejects it. Always use angle-bracket syntax.

---

### `int` / `uint` treated as platform-width types

```vcdl
// WRONG assumption: int is 32-bit like in C or Java
int counter;   // actually int64 in vCDL

// RIGHT: use an explicit width when the on-wire size matters
int32 counter;
```

`int` and `uint` are fixed aliases for `int64` / `uint64` in vCDL — they are not platform-dependent. Write `int8`..`int64` / `uint8`..`uint64` explicitly when a specific bit width is required.

---

### Shift and non-arithmetic operators in container lengths not parenthesized

```vcdl
// WRONG: shift operator without parentheses
array<bool, 32 >> 1> flags;

// RIGHT: parenthesize any non +/-/*/% expression
array<bool, (32 >> 1)> flags;
```

Container length expressions that use operators other than `+ - * / %` (e.g. bitwise shift `>>`) must be wrapped in parentheses; the parser requires this.

---

### `const` declared at file scope (outside a namespace)

```vcdl
// WRONG: const at file scope fails validation
version 2.0;
const int32 MAX_SIZE = 64;

// RIGHT: const must be inside a namespace
version 2.0;
namespace Config
{
    const int32 MAX_SIZE = 64;
}
```

All `const` declarations must appear inside a `namespace` block. A `const` at file scope (before any `namespace`) fails validation.

---

### Enum value qualified with `::` instead of `.`

```vcdl
// WRONG: namespace-style separator
EnumName::EnumValue

// RIGHT: dot notation
EnumName.EnumValue
```

Enum values use dot notation for qualification, not the `::` namespace separator used elsewhere in vCDL.
