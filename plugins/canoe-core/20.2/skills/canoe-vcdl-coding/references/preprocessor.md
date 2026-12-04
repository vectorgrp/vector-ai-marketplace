# Preprocessor

vCDL ships with an integrated preprocessor, similar to the one in C/C++/C# but with a **reduced feature set**: conditional parsing, regions, and pragmas. It has **no macros** and **no `#include`** — file inclusion is done with vCDL's own `import` statements (see `file-structure.md`).

## Ground rules

- Every directive starts with `#` followed by the directive name. Any whitespace may precede it (for indentation).
- **One directive per line.**
- The preprocessor runs **before** the vCDL parser and works **sequentially top-to-bottom**, so a constant must be `#define`d **before** its first use, and only **within the same file** (preprocessor constants do not cross `import`).
- Because it runs first, directives are not bound by vCDL's syntactic structure — they can even appear inside a block comment — but preprocessor constructs themselves must be **properly nested** (e.g. a `#region` opened inside a conditional must close inside it).

## Directives

| Directive | Example | Meaning |
|---|---|---|
| `#define` | `#define CANOE_VERSION 15` / `#define DEBUG` / `#define C2 (C1 + 1)` | Define a constant; sets its value, or `0` if none given. |
| `#undef` | `#undef CANOE_VERSION` | Remove a constant's definition (no effect if undefined). |
| `#if` | `#if CANOE_VERSION > 13` | Open a conditional; passes the following code to the parser if true. |
| `#ifdef` | `#ifdef DEBUG` | Shortcut for `#if defined(DEBUG)`. |
| `#ifndef` | `#ifndef RELEASE` | Shortcut for `#if !defined(RELEASE)`. |
| `#elif` | `#elif DEBUG != 0` | `#if` for the next branch (only if earlier conditions were false). |
| `#elifdef` / `#elifndef` | `#elifdef CANOE_VERSION` | `#elif defined(...)` / `#elif !defined(...)`. |
| `#else` | `#else` | Entered if no earlier condition matched. |
| `#endif` | `#endif` | Closes a conditional block (always required). |
| `#region` / `#endregion` | `#region Data Types` | Named, collapsible, nestable editor region. |
| `#pragma` | `#pragma encoding UTF-7` | Compiler pragma (e.g. source-file encoding). |

## Conditional expressions

`#if`/`#elif` expressions support boolean and integer arithmetic, with integers and booleans interchangeable (an integer is `true` if non-zero; `true`/`false` evaluate to `1`/`0`). An **undefined** constant used in an expression evaluates to `0`.

Operator precedence, highest to lowest: `(x)`, `defined(c)` / `defined c` → unary `+x`, `-x`, `!x` → `* / %` → `+ -` → `< <= >= >` → `== !=` → `&&` → `||`.

> `#ifdef` vs `#if`: `#ifdef X` is true whenever `X` is defined, **even if its value is `0`**; `#if X` tests the value, so `#if X` is false when `X` is `0`.

## Example: select the binding at parse time

```vcdl
version 2.1;

#ifdef SCENARIO_MQTT
import module "MQTT";
#else
import module "Abstract";
#endif

namespace Content
{
    #region Data Types
    typedef IntType   = int16;
    typedef FloatType = float;
    #endregion

    #ifdef SCENARIO_MQTT
    const string BindingName = "MQTT";
    #else
    const string BindingName = "Abstract";
    #endif

    [Binding=BindingName]
    interface DOInterface
    {
        provided data IntType Member;
    }
}
```

## Defining constants outside the file

Besides `#define`, preprocessor constants can be supplied externally — via the **CANoe Options** dialog or a **`venvironment.yaml`** file — which is how the same vCDL file can be parsed differently per configuration without editing it.

## Don't confuse it with the encoding `where` clause

The preprocessor's conditional expressions *do* support `&&` / `||`. This is unrelated to the encoding `where` clause (see `encodings-and-enums.md`), which is a single chained comparison and has **no** `&&`. They are different sub-languages.

## When in doubt

Confirm exact directive behavior with the CANoe documentation search MCP tool (e.g. `preprocessor`) and validate a minimal file with `ValidateAndImport` (`validateOnly: true`) — the validator is authoritative.

## Common Mistakes

### Using `#if` to test existence of a constant instead of `#ifdef`

```vcdl
// WRONG — evaluates to false when DEBUG is defined but set to 0
#if DEBUG
```

```vcdl
// RIGHT — true whenever DEBUG is defined, regardless of its value
#ifdef DEBUG
```

`#ifdef X` is true as long as `X` has been defined; `#if X` tests the integer value and is false when `X` equals `0`.

### Expecting preprocessor constants to be visible across files

```vcdl
// file_a.vcdl — WRONG assumption
#define PROTOCOL_VERSION 3

// file_b.vcdl — WRONG: PROTOCOL_VERSION is not defined here
#if PROTOCOL_VERSION > 2
import module "SomeModule";
#endif
```

```vcdl
// file_b.vcdl — RIGHT: define the constant in every file that needs it,
// or supply it externally via CANoe Options / venvironment.yaml
#define PROTOCOL_VERSION 3
#if PROTOCOL_VERSION > 2
import module "SomeModule";
#endif
```

Preprocessor constants do not cross `import` boundaries; each file is preprocessed independently.

### Omitting `#endif` for every `#if` / `#ifdef` / `#ifndef`

```vcdl
// WRONG — missing #endif causes a parse error
#ifdef DEBUG
const string Mode = "debug";
```

```vcdl
// RIGHT
#ifdef DEBUG
const string Mode = "debug";
#endif
```

Every conditional block must be explicitly closed with `#endif`; there is no implicit closing at end-of-file.

### Using `#include` to share constants across files

```vcdl
// WRONG — #include does not exist in the vCDL preprocessor
#include "common_defines.vcdl"
```

```vcdl
// RIGHT — supply shared constants externally via CANoe Options or
// venvironment.yaml, or repeat the #define in each file that needs it
#define SHARED_CONSTANT 42
```

The vCDL preprocessor has no `#include` directive; file composition is done exclusively through vCDL `import` statements, which do not carry preprocessor state.

### Mis-ordering `#define` and its first use

```vcdl
// WRONG — constant used before it is defined; evaluates to 0
#if CANOE_VERSION > 13
import module "NewFeature";
#endif
#define CANOE_VERSION 15
```

```vcdl
// RIGHT — define before first use
#define CANOE_VERSION 15
#if CANOE_VERSION > 13
import module "NewFeature";
#endif
```

The preprocessor works sequentially top-to-bottom; a constant that has not yet been `#define`d evaluates to `0` in any expression.

### Trying to use preprocessor constants as vCDL values

```vcdl
// WRONG — preprocessor constant is not a vCDL identifier;
// it is not visible after preprocessing
#define TIMEOUT 500
timeout = TIMEOUT;
```

```vcdl
// RIGHT — use a vCDL const declaration for runtime values
const int Timeout = 500;
timeout = Timeout;
```

Preprocessor constants exist only during the preprocessing phase and are not available as vCDL identifiers at parse or runtime; use `const` declarations for values that must appear in vCDL expressions.
