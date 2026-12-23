# Program Structure and Modules

This file OWNS file layout, the module system, imports, namespaces, visibility, the preprocessor, compiler macros and documentation comments. Event handler *semantics* live in `events-and-timers.md`; interop `import` of `.cin` / `.vmodule` files lives in `interop.md`.

## The one decision to make first: program or library?

A `.capl` file is either a **program** or a **library**, and the `module` declaration is the only thing that distinguishes them. Decide this before writing anything else in the file.

| | **Program** — no `module` declaration | **Library** — `module <Name>;` as first code line |
|---|---|---|
| Role | *is* the behaviour of one CANoe entity | reusable code that programs and other libraries call |
| Reached by CANoe through | being configured as the program file of an application model / simulation node, or as a file of a test unit | nothing — it is reached only by an `import` from other CAPL 2 code, or by `#pragma capl2library` from CAPL 1 |
| Event handlers | belong here | may be declared here, but normally belong in the program file (see below) |
| Visible to others | its `[TestCase]`-marked functions, callable from the test tree; in a test unit, exported functions are callable from the other files of the unit | every `public` member, in the namespace `<Name>` |
| Compiled | as part of the node it is assigned to | as needed by its importers; CANoe may share compilation between configurations or compile separately for different architectures |
| Typical content | handlers, node state, the wiring between library calls | types, classes, functions, constants, `extend` blocks |

Consequences of that table, in the order they bite:

- **A simulation node or application model must not declare `module`.** CANoe reports an error when a file declared as a module is used as a main file. See *Common Mistakes*.
- **Normally keep `on <event>` handlers out of libraries.** A module may syntactically contain handlers, but handlers usually belong in the program file for the node that owns them.
- **A library is the unit of reuse for building larger workflows**: factor the shared types and functions into modules, then let one small program per node import them and own the handlers. The CAPL 2 runtime API (`io`, `math`, `concurrency`, `testing`, …) and the symbol sets for system variables and distributed objects are shipped to you as modules for the same reason.
- **A library is also how CAPL 2 is exposed to CAPL 1**: `#pragma capl2library` makes the `public` functions of a module available to a `.can` program, in a namespace named after the module (`interop.md`).

## File layout

A CAPL 2 file (`.capl`, UTF-8) has this order. Everything is optional except that the order is fixed:

1. `#define` directives — **must be at the top of the file**.
2. `module <Name>;` — if present, the **first code line** of the file; it makes the file a library instead of a node program.
3. `import` / `using import` statements.
4. `using namespace ...;` and `using <Alias> = <Type>;` declarations.
5. Top-level declarations in any order: globals, `const`, functions, `class` / `interface` / `struct` / `enum`, `extend` blocks, and `on <event>` handlers.

There is no `includes {}` block and no `variables {}` block. Globals are declared at file scope; `import` replaces `#include`.

```capl2
#define WITH_DIAGNOSTICS

module Diagnostics;                      // library — omit this line in a node program

import "Helpers.capl";
using import concurrency;
using namespace units::si;
using Milliseconds64 = int64;

int64 gCounter = 0;

public void Reset() { gCounter = 0; }
public void Count() { ++gCounter; }
```

The same file layout without the `module` line is a node program — and that is where the `on <event>` handlers go:

```capl2
import can;                              // 'can' is not auto-imported
using import "Diagnostics.capl";

on start { Reset(); }
on can::every_frame { Count(); }
```

## Modules

A module is a compiled `.capl` file — the CAPL 2 mechanism for **organizing and reusing code**. CANoe may share its compilation between configurations or compile it separately for different architectures.

- Declare it with `module <Name>;` as the first code line.
- Only members marked `public` are visible outside the module; everything else stays inside it.
- Convention (not a rule): name the module like its file, so modules are easy to find. The module name must be a valid identifier; the file name need not match.
- A module is a **library, not a program**: nothing in CANoe points at it, so it only ever runs because a program (or another module) imported it and called into it. Put the reusable parts here — types, classes, functions, constants, `extend` blocks — and normally leave event handlers to the program file.
- Consequently a file that is configured as a node's program file must **not** declare `module`, or CANoe reports that a module cannot be used as a main file (see *Common Mistakes*).

```capl2
// MyModule.capl — a library
module MyModule;

public int64 SomeFunction() { return 1; }
```

```capl2
// Node.capl — a program: no module declaration, owns the handlers
import "MyModule.capl";

on start { Write("{MyModule::SomeFunction()}"); }
```

### Importing a module

```capl2
import "MyModule.capl";                 // symbols appear in namespace MyModule
import "MyModule.capl" as Helpers;      // rename the namespace
using namespace MyModule;               // drop the qualification
using import "MyModule.capl";           // import + using namespace in one step

on start {
  var a = MyModule::SomeFunction();     // after plain import
  var b = Helpers::SomeFunction();      // after 'as Helpers'
  var c = SomeFunction();               // after using namespace / using import
}
```

- Paths may be relative or absolute; **prefer relative** — an absolute path prevents moving the module. A relative path is resolved first against the importing `.capl` file, then against the module folders configured in CANoe.
- Language-provided modules are known to the compiler and are imported **by name, without quotes and without an extension**: `import io;`, `import math;`, `using import concurrency;`. See `runtime-api-modules.md`.
- `using namespace` must stand either at the top of the file after the imports, or directly after an opening brace at the start of a scope.
- Symbols for simulation values (system variables, distributed objects) are also provided as modules, so `using namespace` works for their namespaces too.

### Submodules

Split a large module across files. One file is the main module; the others declare a hierarchical name below it.

```capl2
// MyModule.capl — main module
module MyModule;
import "MyModule_SubModule.capl";
public void Foo() { Submodule::Bar(); }

// MyModule_SubModule.capl — submodule
module MyModule::Submodule;
public void Bar() {}
public enum SomeEnum { Option1, Option2, Option3 }

// Client.capl
import "MyModule.capl";
import "MyModule_SubModule.capl";       // only needed to call Submodule directly
on start {
  MyModule::Foo();
  MyModule::Submodule::Bar();
}
```

A client that only uses a submodule **type** through the main module's public API does not need to import the submodule explicitly:

```capl2
// Main module
public Submodule::SomeEnum Foo() { return Submodule::SomeEnum.Option1; }

// Client — no import of the submodule required
import "MyModule.capl";
on start { var val = MyModule::Foo(); }
```

## Visibility

| Modifier | Visible to |
|---|---|
| `private` (default for class members) | only the methods of the declaring class |
| `internal` | code in the same module |
| `public` | any code |

All declarations inside an `interface` are implicitly `public`; a visibility modifier there is a compile error (`error[1238]`).

Type aliases, `extend` blocks and enums can be exported with `public` too. An `extend` block that is used from another module additionally needs a `using namespace` / `using import` for that module's namespace at the use site, because an extension cannot be namespace-qualified.

## Preprocessor

The preprocessor runs after lexical analysis. Every directive occupies its own line and may be preceded only by whitespace. Comments are removed **before** the preprocessor runs, so a directive inside a block comment is already gone.

| Directive | Purpose |
|---|---|
| `#define SYMBOL` | Define a preprocessor symbol. **No value can be assigned.** Must be at the top of the file. |
| `#if <expr>` / `#elif <expr>` / `#else` / `#endif` | Conditional compilation. |
| `#ifdef SYMBOL` | Shorthand for `#if defined(SYMBOL)`. |
| `#pragma warning(<behavior>:<number>)` | `disable` / `enable` / `default` / `error` for one warning number, from that line onward. |
| `#message("...")` | Emit a message during compilation. The argument must be a string literal. |

There is **no `#undef`** and there are **no macros**: `#define` symbols exist only for `#if` / `#elif` and are not available to later compilation phases. Use `const` for values that must appear in code.

```capl2
#define WITH_SOME_VALUE

#if defined(WITH_SOME_VALUE)
on value_change SomeValue { /* ... */ }
#endif

on start {
  #ifdef WITH_SOME_VALUE
  SomeValue = 1;
  #endif
}

#pragma warning(disable:5057)          // unused-variable warning off from here
  var a = 1;                           // (or name it _a to avoid the warning)
```

### Defines provided by CANoe

Preprocessor symbols can also come from `venvironment.yaml` (CANoe Server Editions) or the Options dialog (Desktop Editions); those apply to all programs, not only CAPL 2. CANoe additionally provides these:

| Symbol | Meaning |
|---|---|
| `MEASUREMENT_SETUP` | program is part of the Measurement Setup |
| `SIMULATION` | program is *not* part of the Measurement Setup |
| `ANALYSIS` | same as `MEASUREMENT_SETUP` in CANoe (may differ in CANalyzer) |
| `TEST` | program is part of a Test Unit |
| `CANOE` | compiled for CANoe |
| `EXTENDED_REAL_TIME` | compiled for the Extended Real Time part |
| `TOOL_MAJOR_VERSION` | CANoe major version, e.g. `20` |
| `TOOL_SERVICE_PACK` | CANoe service pack, e.g. `3` |
| `DEBUG` | CAPL debugging is active |
| `X64` | 64-bit RT kernel (Simulation/Test Setup) |
| `LINUX` | Linux RT kernel (Simulation/Test Setup) |
| `MULTI_CANOE` | Multi CANoe is active in the configuration |

> **These symbols always exist**, with value `0` or `1` for the boolean ones. `#if defined(LINUX)` is therefore *always true*. Test the value: `#if LINUX == 1`.

## Compiler macros

Macros are written in `ALL_CAPS` between `%` signs. Unlike CAPL 1, they are **not textually substituted** — they behave like global constants, so inside a string you must interpolate them.

| Macro | Value |
|---|---|
| `%BUS_TYPE%` | bus system of the channel the node is assigned to |
| `%CHANNEL%` | channel number the node is assigned to |
| `%FILE_NAME%` | source file name, e.g. `SomeFile.capl` |
| `%FILE_NAME_NO_EXT%` | source file name without extension |
| `%LINE_NUMBER%` | line number of the macro |
| `%NETWORK_NAME%` | network the node is assigned to |
| `%NODE_NAME%` | node name |

```capl2
Write("In file {%FILE_NAME%}, line {%LINE_NUMBER%}");
```

## Comments and documentation comments

`//` line comments and `/* ... */` block comments; block comments **do not nest**.

A documentation comment starts with `///` or `//!` and may only precede a top-level or member definition — anywhere else it produces `warning[5006]`. Consecutive documentation comments are merged, and their Markdown content is rendered by the IDE and the documentation generator.

```capl2
/// Description of MyFunc
///
/// @param p Description of p
/// @returns twice p
///
/// @example
/// ```
/// MyFunc(42);
/// ```
int32 MyFunc(int32 p) => 2 * p;
```

Recognized tags: `@param`, `@return` / `@returns`, `@throws`, `@abort`, `@see`, `@example`, `@typeparam`.

## Common Mistakes

### Using a CAPL 1 `includes` / `variables` block

```capl2
// WRONG — CAPL 1 structure in a .capl file
includes { #include "Helpers.cin" }
variables { int counter = 0; }
```

```capl2
// RIGHT
import "Helpers.cin";
int64 counter = 0;
```

CAPL 2 has no block structure: dependencies come in through `import`, and globals are plain file-scope declarations.

### Putting the `module` declaration after an import

```capl2
// WRONG — module must be the first code line
import "Helpers.capl";
module MyModule;
```

```capl2
// RIGHT
module MyModule;
import "Helpers.capl";
```

The `module` declaration must precede all other code, including imports.

### Declaring `module` in a file that is used as a node program

```capl2
// WRONG — a module cannot be used as the simulation node's main file
module FrameCounterModel;

on start { Write("started"); }
on can::every_frame { Count(this); }
```

```capl2
// RIGHT — a node program has no module declaration
import can;
on start { Write("started"); }
on can::every_frame { Count(this); }
```

`module <Name>;` makes the file a **library**, so CANoe reports `file declared as a module cannot be used as a main file` when it is configured as a node program. To keep the reusable part in a module, configure a separate plain `.capl` program file that imports it.

To keep the reusable part in a module, split the file: the module holds the types and functions, and a plain node `.capl` imports it and owns the handlers.

```capl2
// FrameCounterModel.capl — library, no handlers
module FrameCounterModel;
public class FrameCounter { /* ... */ }

// FrameCounter.capl — node program, no module declaration
import can;
using import "FrameCounterModel.capl";
FrameCounter? frameCounter;
on pre_start { frameCounter = FrameCounter(); }
on can::every_frame { frameCounter!.Record(this.ID.Value); }
```

### Assigning a value in `#define`

```capl2
// WRONG — a preprocessor symbol cannot carry a value
#define TIMEOUT 500
on start { t.Set(TIMEOUT); }
```

```capl2
// RIGHT — use a const for values, #define only for conditional compilation
const TIMEOUT = 500ms;
on start { t.Set(TIMEOUT); }
```

`#define` only introduces a symbol for `#if` / `#ifdef`; the symbol is invisible to later compilation phases, so it can never appear in executable code.

### `#if defined(...)` on a CANoe-provided symbol

```capl2
// WRONG — LINUX always exists, so this branch is always taken
#if defined(LINUX)
  // Linux-specific code
#endif
```

```capl2
// RIGHT — test the value
#if LINUX == 1
  // Linux-specific code
#endif
```

CANoe defines its boolean symbols permanently with a value of `0` or `1`; only the value distinguishes the platforms.

### Expecting a macro to be substituted textually

```capl2
// WRONG — prints the literal text, not the node name
Write("%NODE_NAME%");
```

```capl2
// RIGHT — macros are constants, interpolate them
Write("{%NODE_NAME%}");
```

Contrary to CAPL 1, CAPL 2 macros are compile-time constants rather than text replacements, so they must be interpolated into a string like any other value.

### Forgetting that only `public` members leave a module

```capl2
// WRONG — module MyModule
module MyModule;
int64 SomeFunction() { return 1; }      // no visibility -> not exported

// client
import "MyModule.capl";
on start { var v = MyModule::SomeFunction(); }   // compile error
```

```capl2
// RIGHT
module MyModule;
public int64 SomeFunction() { return 1; }
```

Module members are internal unless marked `public`; without the marker the symbol does not exist for importers.
