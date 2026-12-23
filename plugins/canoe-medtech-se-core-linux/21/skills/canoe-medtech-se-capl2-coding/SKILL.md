---
name: canoe-medtech-se-capl2-coding
description: Use this skill when writing, reviewing, debugging, or refactoring CAPL 2 for Vector CANoe Server Edition — `.capl` files with modules, classes, interfaces, generics, optionals, pattern matching, exceptions, `async`/`await`, units and quantities, lists/maps/slices, event handlers (`on start`, `on timer`, `on cyclic_timer`, `on sysvar_change`, `on value_change`, `on fct_called`, `on can::frame`), test cases in test units, CAPL 2 build errors, or interop with CAPL 1 (`.can`/`.cin`) and native `.vmodule` libraries. Do NOT use for classic CAPL (`.can`, `.cin`) — that is `canoe-medtech-se-capl-coding` — and not for generic C#/Swift/Rust even though CAPL 2 borrows from them.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# canoe-medtech-se-capl2-coding

CAPL 2 is a **new language**, not a new version of CAPL. It shares the domain (events, buses, simulation values, CANoe) and nothing else: it is not backwards compatible, it has no `includes {}` / `variables {}` blocks, no `msTimer`, no `$signal` notation, no `write("%d", ...)` format strings. Most CAPL 2 mistakes come from writing CAPL 1 with a `.capl` extension. This skill exists so you stop doing that.

The second source of mistakes is the opposite reflex: CAPL 2 borrows syntax from C#, Swift, Rust and Kotlin, so it *looks* familiar — but `++i` returns no value, integer overflow is a runtime error, `null` is only reachable through optionals, `switch` must cover every case, and strings cannot be indexed.

> **Preview status.** CAPL 2 is officially in *preview*. Future versions may introduce **incompatible** changes, and the runtime library is not yet on par with CAPL 1 (no test service library, limited bus-system coverage). Say this plainly when a user asks whether to use CAPL 2 for production code. Several documented features are **not yet available** — see *Not yet available* below; never emit them.

## File-Edit Conventions

- CAPL 2 source files use the extension **`.capl`** (CAPL 1 uses `.can`/`.cin`). A `.capl` file can be configured anywhere a CAPL 1 file can: application model, simulation node, test unit.
- Files are **UTF-8**. There is no encoding directive to preserve. Non-ASCII identifiers, unit symbols (`°C`, `Ω`, `µs`) and string content are all legal — keep them byte-for-byte.
- Preserve the `module <Name>;` declaration, every `import` / `using import` / `using namespace` statement, and all `#define` directives at the top of the file — their **position is significant** (see `references/program-structure-and-modules.md`).
- **Never add or remove a `module` declaration as a side effect.** It decides whether the file is a library or a node's program (see *Program or library* below); adding one to a node program makes CANoe reject it as a main file, and removing one from a library takes away the namespace its importers qualify with.
- Preserve existing handlers, functions and types that are not part of the requested change.
- Keep the `public` / `internal` / `private` markers as they are; changing visibility silently changes the module's API.

## Program or library: what the `module` declaration decides

Every `.capl` file is exactly one of two things, and the presence of a `module` declaration is what decides which:

| | **Program** — no `module` declaration | **Library** — `module <Name>;` as first code line |
|---|---|---|
| What it is | *the behaviour of one CANoe entity* | reusable code other files call |
| How CANoe reaches it | configured as the program file of an application model, a simulation node, or a file of a test unit | not configured anywhere — reached only by `import`, or by `#pragma capl2library` from CAPL 1 |
| Event handlers | belong here: `on start`, `on can::frame`, … run for that node | may be declared here, but normally belong in the program file |
| What it offers others | its `[TestCase]`-marked functions to the test tree, and (in a test unit) exported functions to the other files of the unit | every `public` member, in the namespace `<Name>` (renameable with `as`) |
| Compilation | compiled as part of the node it is assigned to | compiled as needed by its importers; CANoe may share compilation between configurations or compile separately for different architectures |
| Consumed by | CANoe itself | `import` / `using import` from CAPL 2, `#pragma capl2library` from CAPL 1 |

A module is therefore a **library**: the building block you factor shared types, classes, functions and constants into so that several programs — or a larger workflow — can reuse them. The runtime API (`io`, `math`, `concurrency`, …) and the symbols for system variables and distributed objects are delivered to you as modules for exactly that reason.

**The file CANoe has configured on a simulation node or application model must not declare `module`.** CANoe reports an error when a file declared as a module is used as a main file. The same holds for the test-unit file that declares the test cases: it is a program, not a library.

To keep code reusable *and* have handlers run, split the file — the library holds the parts, the program owns the handlers:

```capl2
// EngineModel.capl — library: no handlers
module EngineModel;
public class Engine { public void Tick() { /* ... */ } }

// Engine.capl — the node's program file: no module declaration
using import "EngineModel.capl";
Engine? engine;
on pre_start { engine = Engine(); }
on cyclic_timer 100ms { engine!.Tick(); }
```

Full rules — submodules, namespaces, visibility: `references/program-structure-and-modules.md`.

## Program structure: what a `.capl` file contains

There are no mandatory blocks. A CAPL 2 file is, in order:

1. Optionally `#define` directives (must be at the top of the file).
2. Optionally `module <Name>;` — if present, it must be the **first code line**, and it makes the file a library rather than a node program.
3. Zero or more `import` / `using import` statements, then `using namespace` / `using` alias declarations.
4. Top-level declarations in any order: global variables, `const`s, functions, `class` / `interface` / `struct` / `enum` declarations, `extend` blocks, and event handlers `on <event> [<filter>] { }`.

Global variables live at file scope — there is no `variables {}` block, and no `includes {}` block (`import` replaces `#include`).

```capl2
module MyModule;                       // first code line — only in a library, never in a node program

import "Helpers.capl";
using import concurrency;              // import + using namespace in one
using namespace units::other;          // for the rpm unit

int64 counter = 0;                     // global: constant initializer only
Timer t = Timer();

on start {
  t.SetCyclic(100ms);
}

public int64 Doubled(int64 x) => x * 2;
```

## Cross-cutting rules you apply to every CAPL 2 task

Internalize these before you open any reference file.

### 1. Globals take constant initializers; locals must be initialized before use

Global variables (and `static` properties) may only be initialized with **constant expressions**. Lists whose elements are constant and classes with `const init` constructors may therefore be initialized globally; for other values, declare an **optional** and fill it in `on pre_start`.

```capl2
String greeting = "Hello";             // simple constant: fine
int[] limits = [10, 20, 30];           // list of constants: fine
Engine? engine;                        // class without const init -> optional

on pre_start {
  engine = Engine();                   // non-constant value: initialize here
}
```

Locals may be declared anywhere in a block (no CAPL 1 "declare at top" rule) but **must be initialized before first use** — the compiler rejects reads of a possibly-uninitialized variable. Declaration and initialization may be separated; if they are, the type cannot be inferred, so write it out.

### 2. Value types vs. reference types decide copy semantics

| Category | Types | Assignment |
|---|---|---|
| **Value types** | integers, floats, `bool`, `char`, `enum`, `struct`, `array` (`T[N]`), tuple, `value class` | contents are **copied** |
| **Reference types** | normal `class`, list (`T[]`), map (`V[K]`) | reference count is increased, **no copy** |
| **Special** | `String` | immutable; behaves like a value type, internally shared and reference-counted |

Reference-counted objects are destroyed deterministically when the last reference goes away; a cycle detector frees reference cycles. Details, `deinit`, and `defer`: `references/classes-and-interfaces.md`.

### 3. `null` exists only inside optionals

Class instances can never be `null`. A value that may be absent has an optional type `T?`. Access it with pattern matching (`is`), `!` (unwrap — runtime abort if empty), `?.` (optional chaining) or `??` (null coalescing). Optionals do **not** implicitly convert to `bool`: write `if (x != null)`, never `if (x)`. Full rules: `references/optionals-and-pattern-matching.md`.

### 4. Arithmetic is strict: no silent conversions, no silent overflow

- No implicit signed↔unsigned conversion; unsigned types do not implicitly convert to `double`. Widening conversions only (`int32`→`int64`, `uint8`→`uint16`, …). Everything else needs a cast.
- `+`, `-`, `*`, `**`, `++`, `--` **abort at runtime on overflow**. Use the wrapping operators `+%`, `-%`, `*%` (and `+%=`, `-%=`, `*%=`) when wrap-around is intended.
- `++i` and `i++` are **statements, not expressions** — they return nothing, and there is no pre/post difference.
- Explicit casts abort at runtime if the value is not representable in the target type (except casts to `bool`, which are `!= 0`).

### 5. Errors are either exceptions or aborts — they are not the same thing

Exceptions (`throw`, `try` / `catch`, `throws`) are for recoverable conditions and are cheap (implemented as an early return, no real-time penalty). Programming errors — unwrapping an empty optional, an out-of-bounds index, an overflow — **abort** the current handler or test case; the measurement keeps running and a test reports "error in test system". Details: `references/error-handling.md`.

### 6. Waiting requires `async`, and `async` is contagious

`await` is only legal inside an `async` function/handler or a `testcase` (test cases are implicitly `async`). An `async` function can only be called from another `async` context. Mark a handler `async on <event> { }` when it must wait — the mark costs a thread switch, so do not add it by reflex.

```capl2
async on key 'n' {
  var ret = await Methods::Client.Method1.CallAsync("Test") for 500ms;   // ret is optional
  if (ret is null) Write("timed out");
}
```

Wait functions and test cases have extra restrictions — `references/async-and-waiting.md` and `references/testing.md`.

### 7. Units are types, and time is a unit

`100ms`, `23.0°C`, `2000rpm` are not numbers with a comment — they are typed quantities, and mixing them is a compile error. Time is `units::Time` (int64 nanoseconds); every other quantity is float64-based. `Time.Now` gives the simulation time; `.As<Seconds>()` converts. Never pass a bare integer where an API expects a `Time`. See `references/units-and-quantities.md`.

### 8. String interpolation replaces format strings

There is no `write("%d", x)`. Use `Write("value is {x}")` — braces work for any expression whose type implements `IPrintable`, with optional format specifiers (`{v:X}`, `{v:.3}`, `{v:>5}`). To write a literal brace or backslash, escape it with `\` or use a raw string `r"test {"`. See `references/strings.md`.

### 9. `switch` must cover every case

A `switch` expression is exhaustive-checked: patterns must cover all possible values or the compiler errors. Use `case _ =>` (anything pattern) as the default. Unreachable or already-subsumed branches produce warnings.

### 10. Reserved keywords

Reserved and not usable as identifiers: `void`, `int8`/`int16`/`int32`/`int64`, `uint8`/`uint16`/`uint32`/`uint64`, `float32`, `float64`, `bool`, `char`, `never`, `ThisType`, `String`, `abstract`, `class`, `struct`, `interface`, `extend`, `enum`, `event`, `on`, `using`, `const`, `var`, `public`, `export`, `private`, `readonly`, `throws`, `static`, `suffix`, `embed`, `tagging`, `internal`, `async`, `in`, `inout`, `out`, `import`, `module`, `init`, `deinit`, `override`, `final`, `referring`, `mutating`, `new`, `this`, `super`, `as`, `true`, `false`, `null`, `try`, `switch`, `is`, `typeid`, `if`, `else`, `for`, `while`, `do`, `case`, `default`, `return`, `break`, `continue`, `throw`, `catch`, `or`, `where`, `defer`, `flag`, `get`, `set`, `implement`, `by`, `namespace`, `pure_value`, `backing`, `reference`, `fixed_layout`.

A keyword can be used as an identifier by escaping it with a backtick — `` int64 `double(int64 x) => x * 2; `` — but that exists for generated code, not for hand-written code.

## Not yet available — do not emit

The documentation describes these, but they are **not implemented in the current version**. If a task needs one, say so and offer the documented workaround.

| Feature | Syntax you must not emit | Use instead |
|---|---|---|
| Dynamic handler registration | `on can::frame X += MyHandler;` / `-=` | static `on` handlers |
| Background tasks / parallelism | `task { ... }`, `isolated`, `synchronized event` | `async`/`await` cooperative waiting |
| Variant types | `variant V { ... }` | optionals, or a `struct` / class hierarchy |
| Direct C# / Python calls | `import "Helpers.dll" as CSharp;` | internal DO methods (`references/interop.md`) |
| Compiler-generated `Clone` / copy constructor | relying on an implicit `Clone` | implement `ICloneable.Clone` yourself |
| Callbacks / versioning in native libraries | library callbacks into CAPL 2 | plain exported functions |

## Validation: build every change

A `.capl` file goes wherever a `.can` file would: the `file-path` of a `simulation-nodes:` or `application-models:` entry in `venvironment.yaml`, or a test unit's `.vtesttree.yaml` (`references/testing.md`). It needs `venvironment.yaml` `version: 5.0.0` or later; with an older version `Project_Open` lists the environment under `rejectedEnvironments`. Build it in an edit → build → fix loop. Before the first build, load the `canoe-medtech-se-tests` skill and call `Project_Open({projectDir})` (leave out the optional `workspaceDir`: it defaults to `<projectDir>/.vector/mcp`, and one that is or contains the project folder is rejected), then `Configuration_Create({environment: <env: handle>, testUnits: [<tu: handles>], edition, scenario?})` once (`Build` without a configuration is rejected with `NoConfiguration`; don't re-open the project between edits). Then `Configuration_Build({})`; while its `status` is not `Ended`, poll `Job_Wait({job, waitSeconds})`; on `outcome: "BuildFailed"` open each `buildFailures[].stderrFile`, which holds the compiler errors with file and line (`message` is only a one-line summary). Fix every error and rebuild until `outcome: "Built"`.

`on key` compiles but never fires in SE (no keyboard). Examples use it only as a stand-in trigger; generated code uses `on start`, `on timer` / `on cyclic_timer` or `on sysvar_change` instead.

Compiler diagnostics carry stable numbers (`error[1165]`, `warning[5062]`); look them up in `references/compiler-diagnostics.md` (if existing) before guessing at a fix.

## Routing table

Open the matching reference *before* writing code in that area. The syntax variants, API signatures and semantics in those files are not reproduced anywhere else, and C#/Rust/CAPL 1 memory is an unreliable guide here. These references cover the common CAPL 2 tasks, not the complete language specification; for anything they do not cover, use the CANoe/CAPL 2 documentation.

| If the task touches | Open this reference |
|---|---|
| **Program structure & modules** — program vs. library (`module`) and which one a node needs, file layout, submodules, `import` / `using import` / `using namespace` / `using` aliases, visibility (`public` / `internal` / `private`), namespaces, `#define` / `#if` / `#pragma warning` / `#message`, CANoe-provided defines, `%NODE_NAME%`-style macros, doc comments | `references/program-structure-and-modules.md` |
| **Events & timers** — the event catalogue, `this` in handlers, `async on`, `on start` / `pre_start` / `stop` / `pre_stop` / `key`, the `Timer` class, `on timer` vs `on cyclic_timer`, `Time.Now`, measurement control | `references/events-and-timers.md` |
| **Variables & types** — `var` / `const` / `static`, global vs local initialization rules, integer types & operators & overflow, implicit/explicit conversions, literals (integer/float/string/raw/unit), `enum`, `struct` (`embed`), tuples, type aliases | `references/variables-and-types.md` |
| **Units & quantities** — unit literal suffixes, `Time` vs other quantities, `As<Unit>()`, `.Phys` / `.Raw`, arithmetic between quantities, the `units::si` / `imperial` / `other` namespaces | `references/units-and-quantities.md` |
| **Strings** — immutability & UTF-8, interpolation and format specifiers, `StringBuilder`, iterators / `Substring` / `Split` / `Find`, `Encode` / `Decode`, `Parse` / `IParsable`, passing strings to CAPL 1 | `references/strings.md` |
| **Collections** — lists `T[]`, arrays `T[N]`, slices `T[:]`, maps `V[K]` and `OrderedMap`, the `[o;n]` / `[k: v]` initializers, slicing operator, iterators and algorithms (`Map` / `Filter` / `Fold` / `Enumerate` / `CollectList`) | `references/collections.md` |
| **Optionals & pattern matching** — `T?`, `null`, `!`, `?.`, `??`, `is` expressions, `switch` expressions with `where` and coverage, constant / type / anything / `or` / destructuring patterns | `references/optionals-and-pattern-matching.md` |
| **Classes & interfaces** — `class` / `value class`, properties with `get` / `set` / `backing`, methods, `init` / `deinit`, constructor delegation, inheritance (`override` / `abstract` / `final` / `super`), interfaces (default implementations, `ThisType`, `implement ... by`), generics & constraints, `extend`, operator overloading, `defer`, reference counting | `references/classes-and-interfaces.md` |
| **Error handling** — `throw` / `throws(...)` / `try` / `catch` / `try?` / `try!`, `IException`, enum exceptions, exceptions in constructors, aborts vs exceptions, `Assert` / `Abort` / `Todo` | `references/error-handling.md` |
| **Async & waiting** — `async` functions and handlers, `await <event>` / `await <future> for <time>`, `Future<T>`, `Timeout()`, `ValueMatch` / `ValueInsideRange` / `ValueOutsideRange`, `SysExecAsync`, `DeferAnswer` / `Return` | `references/async-and-waiting.md` |
| **Simulation values** — system variables (`Value` / `.Phys` / `.Raw`), signals, distributed objects (members, `Connect`, methods `Call` / `CallAsync`, call contexts), CAN frames (`Frame`, `Output`, `on can::frame`), lookup functions | `references/simulation-values.md` |
| **Testing** — test units and `.vtestunit.yaml`, `testcase` declarations, sequential reporting (`TestStep*` / `Validate*`), `Check*` functions, concurrent tests and `TestCaseHandle`, classic `WaitFor*` functions | `references/testing.md` |
| **Interop** — calling CAPL 2 from CAPL 1 (`#pragma capl2library`), calling CAPL 1 from CAPL 2 (`import "x.cin"`), `char[]` / `StringBuilder` / slices at the boundary, native `.vmodule` libraries and `capldll::Register`, DO methods as the bridge to C#/Python | `references/interop.md` |
| **Runtime API modules** — which module holds which functionality, which modules are auto-imported, how to import and qualify | `references/runtime-api-modules.md` |
| **Compiler diagnostics** — how to read `error[NNNN]` / `warning[NNNN]` output, the documented error and warning catalogue, suppressing warnings | `references/compiler-diagnostics.md` |

If a task spans several areas — e.g. a test case that awaits a DO method call and formats the result into a report step — open each matching reference first. The context cost of reading them is low compared to the cost of a wrong API call.

## Skill boundary

- **Classic CAPL** (`.can`, `.cin`) → `canoe-medtech-se-capl-coding`. A task that only *calls into* CAPL 1 from CAPL 2 stays here (`references/interop.md`); a task that edits the `.can`/`.cin` file goes there.
- **vCDL** (`.vcdl`) → `canoe-medtech-se-vcdl-coding`. CAPL 2 *consumes* distributed objects; it does not declare them.
- Before referencing any signal, distributed object, DO member or system variable, find its path and metadata with `canoe-medtech-se-symbol-lookup`, and render the path per `references/simulation-values.md`. Never invent a symbol path.

## When you're stuck

Do not guess CAPL 2 syntax or API signatures. In order:

1. **Open the matching reference** from the routing table above.
2. **Search the CANoe documentation** with the Vector AI Knowledge Server (natural-language query, e.g. `CAPL 2 test unit`).
3. **Build a minimal example** with `Configuration_Build`. The build errors are the final word. Write the construct in isolation in a small `.capl` file, wire it in like any `.capl` file (a `simulation-nodes:` entry in `venvironment.yaml`, or a test unit for test code such as `[TestCase]`), build it, and read the failing target's `stderrFile`.
