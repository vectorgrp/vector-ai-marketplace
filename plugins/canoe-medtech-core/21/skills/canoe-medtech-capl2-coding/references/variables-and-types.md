# Variables and Types

This file OWNS variable declarations and lifetimes, primitive types and their operators, conversions, literals, `enum`, `struct`, tuples and type aliases. Optionals live in `optionals-and-pattern-matching.md`; lists/arrays/maps in `collections.md`; quantities in `units-and-quantities.md`; classes in `classes-and-interfaces.md`.

## Declaring variables

```capl2
int64 explicitType = 42;
var inferred = 42;                 // int64
bool b = true;
double d = 3.141;
const int64 a = 1;                 // compile-time constant, explicit type
const b2 = 2;                      // compile-time constant, inferred
```

- `var` infers the type from the initializer. Without an initializer the type must be written out.
- **Locals may be declared anywhere in a block** — there is no CAPL 1 "declare at the top" rule — but they **must be initialized before first use**. Reading a possibly-uninitialized variable is a compile error.
- Declaration and initialization can be separated:

```capl2
on start {
  int64 initializedLater;
  Write("Test");
  initializedLater = 42;
  Write("{initializedLater}");
}
```

### Globals and `static` locals

Global variables (and `static` properties) may only be initialized with a **constant expression**. Lists with only constant elements and classes with `const init` constructors may therefore be initialized globally; for other values, declare an optional and fill it in `on pre_start`.

```capl2
int64 gCount = 0;                  // fine
String gName = "node";             // fine
int[] gList = [1, 2, 3];           // list of constants: fine
Engine? gEngine;                   // class without const init -> optional

on pre_start { gEngine = Engine(); }
```

A local declared `static` keeps its value across calls; it lives from its first assignment until the program becomes inactive.

```capl2
on cyclic_timer 1s {
  int64 normalVariable = 2;
  static int64 staticVariable = 3;
  Write("local: {normalVariable}, static: {staticVariable}");
  normalVariable++;                // reset to 2 on every call
  staticVariable++;                // 3, 4, 5, ...
}
```

### Constants

`const` values are compile-time constants and require a constant initializer, which may reference other constants. Cyclic dependencies are a compile error.

```capl2
const a = b + 1;
const b = 1;

const c = d;     // error: cyclic
const d = c;
```

## Lifetimes

- A local lives from its first assignment until its enclosing scope (`{ }`) is left — **regardless of how** the scope is left (end of block, `return`, `break`, or an exception).
- A global lives while the program is active: for the whole measurement in application models and simulation nodes, for the duration of the test in tests.
- A parameter lives for the duration of the call.
- For **value types** the object's lifetime equals the variable's. For **reference types** the object lives while any variable still references it.

## Primitive types

| Type | Range |
|---|---|
| `int8` | −128 … 127 |
| `int16` | −32,768 … 32,767 |
| `int32` | −2,147,483,648 … 2,147,483,647 |
| `int64` | −9,223,372,036,854,775,808 … 9,223,372,036,854,775,807 |
| `uint8` | 0 … 255 |
| `uint16` | 0 … 65,535 |
| `uint32` | 0 … 4,294,967,295 |
| `uint64` | 0 … 18,446,744,073,709,551,615 |
| `float32` / `float64` | IEEE-754 |
| `bool`, `char` (`char32`), `String` | — |

Aliases: `int` = `int64`, `uint` = `uint64`, `double` = `float64`. **Prefer `int`** when the width does not matter, and prefer signed types unless you specifically need unsigned (e.g. binary compatibility with a C struct).

Integers are little-endian, negatives in two's complement.

### Conversions

Implicit conversions are widening only — there is deliberately no implicit sign conversion, and **unsigned types never convert implicitly to `double`**:

| From | Implicitly to (descending priority) |
|---|---|
| `uint8` | `uint16`, `uint32`, `uint64` |
| `uint16` | `uint32`, `uint64` |
| `uint32` | `uint64` |
| `int8` | `int16`, `int32`, `int64`, `double` |
| `int16` | `int32`, `int64`, `double` |
| `int32` | `int64`, `double` |

For **constant expressions** an `int64` additionally converts implicitly to any type that can represent the value, and these conversions win in overload resolution.

Explicit casts `(int32)value` are available to any integer type, `double` and `bool`. A cast **aborts at runtime** if the value is not representable — except a cast to `bool`, which yields `true` for any non-zero value. To reinterpret the bits between same-size signed and unsigned types, use `.BitcastUnsigned()` / `.BitcastSigned()`.

### Operators

Binary operators in decreasing precedence: `**` · `*`, `*%`, `/`, `%` · `+`, `-`, `+%`, `-%` · `<<`, `>>` · `<`, `>`, `<=`, `>=` · `==`, `!=` · `&` · `^` · `|` · assignments. `≤`, `≥`, `≠` are accepted as alternatives. Bitwise `&`, `^`, `|`, `~` are defined for **unsigned** types only. Shifts are arithmetic for signed and logical for unsigned operands.

**Overflow in `+`, `-`, `*`, `**`, `++`, `--` (and their compound forms) is a runtime error.** Use `+%`, `-%`, `*%`, `+%=`, `-%=`, `*%=` when wrap-around is wanted.

`++` and `--` are **statements**: they do not return a value, and there is no semantic difference between `++i` and `i++`.

```capl2
// WRONG: var next = i++;      // ++ yields no value
i++;
var next = i;
```

## Literals

```capl2
var i1 = 42u16;                 // uint16 (suffix u/i + width 8/16/32/64)
var i2 = -128i8;                // int8
var i3 = 0;                     // int64 by default
var i5 = 0xFFFF_FFFF_FFFF_FFFF; // uint64 (too large for int64)
var i6 = 0o1234;                // octal
var i7 = 0b1100i32;             // binary
var f1 = 3.14f32;               // float32
var f2 = 2.71828;               // float64
var f3 = 1e-5f32;
var f5 = -2.718_28f64;          // '_' is a digit separator everywhere
```

An integer literal without a suffix is `int64`, or `uint64` when the value does not fit into `int64`. A value out of range for its suffix is `error[1178]`. A floating point literal needs a decimal point, an exponent or an `f32`/`f64` suffix — otherwise it is an integer literal.

Unit literals reuse the same numeric syntax with a **unit suffix instead of a type suffix** (`42s`, `3.14kg`, `123_456ns`) — see `units-and-quantities.md`.

String literals, raw string literals and interpolation are covered in `strings.md`.

## Enums

```capl2
enum Numbers { One, Two, Three }                                 // int-based, 0,1,2
enum Color : uint32 { Red = 0xFF0000, Green = 0x00FF00, Blue = 0x0000FF }

on start {
  var c = Color.Blue;
  var value = (uint32)c;        // enum -> underlying
  var c2 = (Color)value;        // underlying -> enum
}
```

Enumerators without an explicit value continue from the previous one, starting at `0`. Enum values are referenced as `EnumType.Value`. Enums are value types and can implement interfaces via `extend` — including `IException`, which makes them a very cheap exception type (see `error-handling.md`).

## Structs

Structs aggregate data with a defined layout. They exist mainly to exchange data with bus frames, other languages, or CAPL 1.

```capl2
struct Point {
    double x;
    double y;
}

on start {
    var p1 = Point { 2.0, 3.0 };             // positional initializer
    var p2 = Point { x: 4.0, y: 6.0 };       // named initializer
    var dy = p2.y - p1.y;
}
```

| Structs | Classes |
|---|---|
| always value types (copied on assignment) | normally reference types |
| may contain only value types | may contain anything |
| no methods, no getters/setters | methods and properties |
| all members are public | per-member visibility |
| no constructors, no destructors | `init` / `deinit` |
| no inheritance, no interfaces directly | inheritance and interfaces |

A struct can gain interface implementations through `extend` (see `classes-and-interfaces.md`).

### `embed`

`embed` lifts an inner struct's members into the outer struct — the outer struct gets those members directly, **before** its own.

```capl2
struct Inner { int32 a; int32 b; }

struct Outer { embed Inner; int32 c; }

on start { var o = Outer { a: 1, b: 2, c: 3 }; }
```

Without `embed`, the inner struct becomes a normal member: `Outer { i: Inner { a: 1, b: 2 }, c: 3 }`.

## Tuples

Tuples are small, fast, local aggregations — think "a struct whose members are numbered".

```capl2
on start {
    (int32, double, bool) aTuple = (1, 2.3, true);
    var b = aTuple[2];                       // true
    var (val1, val2, val3) = aTuple;         // destructure into variables
}
```

Tuples are value types (copied on assignment). They are ideal for returning two values from a function; prefer a named `struct` when the values need names for readability.

```capl2
(SomeClass?, SomeErrorCode) SomeFunction() {
    if (SomeCondition) return (SomeClass(), SomeErrorCode.Success);
    else               return (null, SomeErrorCode.ConditionIsFalse);
}

on start {
    var (instance, ec) = SomeFunction();
    if (instance != null) UseInstance(instance!);
    else                  HandleError(ec);
}
```

A tuple type cannot be used in a type pattern — destructure it instead (see `optionals-and-pattern-matching.md`).

## Type aliases

```capl2
using MyType = int32;
public using Handle = uint64;      // exportable from a module
```

An alias does **not** create a distinct type; the alias and the underlying type are interchangeable. Use it to shorten long names or to isolate a type decision behind a name.

## Common Mistakes

### Initializing a global with a non-constant expression

```capl2
// WRONG — Engine() is not a constant expression
Engine gEngine = Engine();
```

```capl2
// RIGHT
Engine? gEngine;
on pre_start { gEngine = Engine(); }
```

Global variables are initialized before the program runs, so only constant expressions are allowed (simple values, lists of constants, `const init` constructors); everything else must be created in `on pre_start`.

### Using `++` as an expression

```capl2
// WRONG — increment returns nothing
var next = ++index;
```

```capl2
// RIGHT
++index;
var next = index;
```

CAPL 2 deliberately makes `++`/`--` statements to remove the pre/post-increment ambiguity; they cannot appear where a value is expected.

### Assuming unsigned arithmetic wraps

```capl2
// WRONG — aborts at runtime when the counter reaches 255
uint8 counter = 255;
counter += 1;
```

```capl2
// RIGHT — use a wrapping operator when wrap-around is intended
uint8 counter = 255;
counter +%= 1;                 // 0
```

Overflow on `+`, `-`, `*`, `**` is a runtime error in CAPL 2; the `%`-suffixed operators are the explicit opt-in to wrap-around semantics.

### Mixing signed and unsigned or unsigned and `double`

```capl2
// WRONG — no implicit sign conversion, no uint -> double
uint32 raw = 100;
int32 delta = -5;
var sum = raw + delta;
double scaled = raw * 0.5;
```

```capl2
// RIGHT — convert explicitly
uint32 raw = 100;
int32 delta = -5;
var sum = (int64)raw + delta;
double scaled = (double)(int64)raw * 0.5;
```

Implicit conversions are restricted to lossless widening within the same signedness, precisely so that mixed-sign expressions have to be made explicit.

### Declaring `var x = null;`

```capl2
// WRONG — the type cannot be inferred from null
var x = null;
```

```capl2
// RIGHT — name the optional type
int64? x = null;
```

`null` is assignable to every optional type, so it carries no type information — this is `error[1153]`.

### Putting a struct member of reference type into a struct

```capl2
// WRONG — structs may only contain value types
struct Sample { int64 id; String[] tags; }
```

```capl2
// RIGHT — use a class when reference-type members are needed
class Sample {
  public int64 id;
  public String[] tags = [];
}
```

Structs are value types with a defined layout, so every member must itself be a value type; lists, maps and normal classes require a class.
