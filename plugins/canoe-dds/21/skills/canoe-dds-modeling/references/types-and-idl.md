# Types and IDL mapping

The binding derives the DDS type of each DO member from its vCDL type. The real system usually defines its types in IDL, so the job is to write vCDL that produces **the same type name and a compatible layout**. CANoe's DDS Converter (Tools ribbon tab) generates a first version from IDL or RTI system XML files.

## Type name

The DDS type name is the **full vCDL path** of the member's type: `Vehicle::WheelSpeed` for `struct WheelSpeed` inside `namespace Vehicle`.

- Mirror the IDL `module` nesting with vCDL `namespace` nesting, so that IDL `module A { module B { struct T` becomes vCDL `namespace A { namespace B { struct T`.
- If the vCDL namespaces cannot mirror the IDL (for example because the types live under a project namespace), set `[DDS::Topic::Typename="A::B::T"]` on every member that uses the type.
- Two different vCDL types that share one topic name in one domain are a hard error. The error message itself suggests `Topic::Typename`.

## IDL to vCDL

| IDL | vCDL | Notes |
|---|---|---|
| `module M { … }` | `namespace M { … }` | Keeps the type name identical |
| `struct S { … };` | `struct S { … }` | No trailing `;` after the closing brace in vCDL |
| `boolean` | `bool` | |
| `octet` / `uint8` | `uint8` | |
| `char` / `int8` | `int8` | |
| `short` / `unsigned short` | `int16` / `uint16` | |
| `long` / `unsigned long` | `int32` / `uint32` | Not `int`: vCDL `int` is `int64` |
| `long long` / `unsigned long long` | `int64` / `uint64` | |
| `float` / `double` | `float` / `double` | |
| `string` | `string` | DDS gets `string<255>` |
| `string<N>` | See *Bounds* below | |
| `T name[N]` | `array<T, N> name;` | Multi-dimensional arrays nest |
| `sequence<T, N>` | `list<T, N>` | |
| `sequence<T>` | `list<T>` | DDS gets `sequence<T, 100>` unless `EnableUnlimitedLists` is set |
| `enum E { A, B };` | `enum E : int32 { A = 0, B = 1 }` | DDS enums are always int32. Another base type produces a warning and is mapped to int32 anyway |
| `@key T m;` | `[DDS::Key=true] T m;` | |
| `@optional T m;` | `T m [Optional];` (see `canoe-vcdl-coding` `data-types.md`) | Requires XCDR2 on both writer and reader |
| `@id(n)` | `[DDS::ID=n]` | n must be in [0, 268435455] |
| `@hashid` / `@hashid("s")` | `[DDS::AutoID=HASH]` / `[DDS::HashID="s"]` | |
| `@final` / `@appendable` / `@mutable` | `[DDS::Extensibility=FINAL]` / `APPENDABLE` / `MUTABLE` | Default `APPENDABLE`. Targets are struct and union **members** |
| `union U switch (long) { case 1: … }` | vCDL `union` with `[DDS::DiscriminatorType=INT32]` and `[DDS::DiscriminatorValue=1]` on each member | Every member needs a unique discriminator value that is in range for the discriminator type |

## Bounds

Bound mismatches change the type, and an RTI reader with default type-consistency settings may refuse to match.

- **Lists**: always write the IDL bound, as `list<T, N>`.
- **Unbounded IDL sequences**: use `list<T>` together with `[DDS::Settings::EnableUnlimitedLists=true]` at module scope. Without that setting the binding silently caps the list at 100.
- **Strings**: an unbounded vCDL `string` becomes `string<255>`. This skill does not confirm a vCDL syntax for a bounded string, so look it up in the vCDL data-types documentation before using one, and never invent a `DDS::MaxLength` attribute. If the bounds cannot be made equal, relax the matching on the CANoe reader instead: `[DDS::Reader::TypeConsistency_ignoreStringBounds=true]` and `[DDS::Reader::TypeConsistency_ignoreSequenceBounds=true]`.

## Keys

- `DDS::Key` is allowed on struct members only. It is rejected on arrays, on lists, together with `[Optional]`, and on union members.
- A keyed type and a keyless type with the same name do not match, so copy every `@key` from the IDL.
- For keys inside nested structs that must interoperate with other DDS vendors, set `[DDS::Settings::KeyPropagation=true]` at module scope.

## Rejected outright (reported as validator errors)

- A top-level member type that is not a struct or union. Plain scalars, lists, strings and enums all have to be wrapped in a struct.
- Empty structs or unions, including nested ones.
- Integer widths other than 8, 16, 32 or 64.
- `void` or unknown member types.
- A union member with a missing, duplicated or out-of-range discriminator value.
- A member ID outside [0, 268435455].

## Worked example

IDL:

```idl
module Vehicle {
  enum Gear { PARK, DRIVE, REVERSE };
  struct WheelSpeed {
    @key unsigned short wheelId;
    float speed_kmh;
    Gear gear;
    sequence<double, 8> history;
  };
};
```

vCDL:

```vcdl
namespace Vehicle
{
  enum Gear : int32
  {
    PARK = 0,
    DRIVE = 1,
    REVERSE = 2
  }

  struct WheelSpeed
  {
    [DDS::Key=true]
    uint16 wheelId;
    float speed_kmh;
    Gear gear;
    list<double, 8> history;
  }
}
```

Keep the IDL member names as they are. With `MUTABLE` or `APPENDABLE` types, names and member IDs take part in matching.

## Common mistakes

- Wrapping the types in a project namespace (`namespace types { namespace Vehicle {…} }`) without setting `Typename`. The type name becomes `types::Vehicle::WheelSpeed` and the real system never matches it.
- Using `int` for IDL `long`, which turns a 32-bit field into a 64-bit one.
- Dropping `@key` because "CANoe does not need it". The type then no longer matches.
- Leaving `sequence<T>` as `list<T>` without `EnableUnlimitedLists`, so samples are silently truncated at 100 elements.
