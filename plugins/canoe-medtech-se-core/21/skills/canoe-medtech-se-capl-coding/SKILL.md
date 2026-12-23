---
name: canoe-medtech-se-capl-coding
description: Use this skill when writing, reviewing, debugging, or refactoring CAPL for Vector CANoe Server Edition, including .can/.cin files, event procedures, timers, messages, system variables, test units, simulation nodes, vCDL distributed objects, EthernetPacket logic, signal access with $-notation, or CAN/LIN/FlexRay/Ethernet bus simulation. Do not use for generic C/C++ unless the task is specifically CAPL, and do not use for CAPL 2 (`.capl`) — that is `canoe-medtech-se-capl2-coding`.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# canoe-medtech-se-capl-coding

CAPL looks like C but is not C. Many CAPL mistakes come from assuming C semantics apply. This skill exists so you stop doing that.

## File-Edit Conventions

- Carry forward the `includes {}` block, `variables {}` block, functions, and event handlers, even when a block is empty.
- Start every CAPL file with `/*@!Encoding:65001*/` as its first line, saved as UTF-8 — needed for the file to work on Linux SE.

## Program structure: the four blocks

A CAPL file is built from:

- Zero or one `includes { }` block.
- Zero or one `variables { }` block.
- Zero or more function definitions: `<return-type> <name>(<params>) { }`.
- Zero or more event handlers: `on <event-id> { }`.

That's the whole menu. No file-level statements. No top-level code outside these blocks.

## Cross-cutting rules you apply to every CAPL task

These rules cut across every sub-topic. Internalize them before you open any reference file.

### 1. Local variable declaration discipline

CAPL uses C89-style block scoping: all local variables must be declared at the very top of the `{ }` block they belong to, **before any statement, assignment, or function call in that block**. The relevant block is not always the whole function - a nested block opened by `if`, `else`, `while`, `for`, or `switch` is its own scope, so a variable used only inside that nested block may be declared at the top of this block instead of at the top of the function. What you cannot do is declare a variable mid-block (after a statement in the same `{ }` block), or declare one inside a `for` loop header.

Separately, for locals that receive a *computed* value, separate declaration from assignment. CAPL locals are `static` by default (their value persists across calls unless the declaration uses the `stack` keyword). Because of that lifetime surprise, writing the assignment as a later statement keeps intent clear.

```capl
void exampleFunction()
{
    int i, idx, length;            // all function-level declarations first
    qword result;
    int arr[3] = {1,2,3};          // literal-initialized array is fine here

    idx = 0;                       // assignments after
    length = elcount(arr);
    result = someFunctionCall();

    for (i = 0; i < 10; i++)
    {
        int doubled;               // scope: the for-body, declared at the top of *this* block
        doubled = i * 2;
    }
}
```

The one place declaration-plus-initialization is always allowed is `variables { }`, and the one kind of assignment that *must* happen at declaration is a literal initializer (string literals for `char[]`, brace-initialized arrays).

### 2. Use `variables { }` only for globals, timers, and message instances

Don't promote function-local variables into `variables { }` just to avoid the "declare at top" rule. That changes their lifetime and scope. Put in `variables { }` only what has to be global: timers, message instances used across events, sysvar mirrors, state shared by multiple handlers. And as noted above, don't add entries beyond what the user's file already has unless the feature truly requires a global.

### 3. Parameter passing: when things are by reference

CAPL's pass-by-reference story is different from C and easy to get wrong. The short version:

| Type category | Passing | How to override |
|---|---|---|
| Scalars (`int`, `long`, `float`, `char`, etc.) | By value | Prefix with `&` in the parameter list to get by-reference |
| Arrays (`int a[]`, `byte buf[]`) | By reference (automatic) | N/A; you get it whether you want it or not. Declare array parameters with empty brackets only: `int a[]`, never `int a[10]`. A fixed size in the parameter list is a compile error. |
| Structs | By reference (automatic) | N/A |
| Associative fields (`int m[float]`) | By reference (automatic) | N/A |
| Messages, signals, diag objects, db objects, timers | By reference; wildcard form uses `*` | N/A |

`&` means "by reference." `*` means **wildcard** (any instance of that type); it is **not** a pointer. CAPL has no pointers and no pointer arithmetic. Anything that looks like `&array[i]` or `array + offset` is a syntax error.

Full parameter-type tables: `references/functions-and-parameters.md`.

### 4. CAPL is not C: assumptions that will burn you

- Do not assume built-in C functions to be available. CAPL provides its own library.
- No `unsigned` keyword. Use `word` (2-byte unsigned), `dword` (4-byte unsigned), `qword` (8-byte unsigned), `byte` (1-byte unsigned).
- No `static` keyword in declarations (locals are already static by default; writing `static` is a compile error). Use `stack` to opt out.
- No variable declarations inside `for (...)` headers.
- No `char[] s = "...";` without a size. Write `char s[5] = "test";`. The size must include the null terminator.
- No pointer arithmetic anywhere. No `s + i`, no `&s[i]`.
- No indexing string literals directly: `"test"[i]` is invalid. Index a `char[]` variable instead.
- No multi-counter `for` loops: only one counter variable in the init clause.

### 5. Reserved keywords

The following keywords are reserved in CAPL and must not be used for variable or function names:
- message
- key
- timer, msTimer
- signal
- sysvar
- pi
- testcase, testfunction
- built-in data types

### 6. Event-name cheatsheet

Use the exact event keyword from the help doc. Valid vCDL method events: `on fct_called`, `on fct_calling`, `on fct_returned`, `on fct_returning` (and `on any_fct_*` variants). Valid Ethernet handler is `on ethernetPacket <name>;` — camelCase, one word, no space. Other camelCase forms: `on ethernetErrorPacket`, `on ethernetStatus`, `on someipMessage`, `on sysvar_update`. Do not invent `on ethernet packet`, `on ethernet_packet`, or hyphenated variants.

### Server Edition: never generate `on key`

`on key` never fires in SE (no keyboard/GUI) — see `references/events-and-timers.md`. Some examples
elsewhere in this skill still use `on key` as an arbitrary trigger; for SE, mentally swap it for
`on start` (or `on sysvar` / a vCDL listener) and never carry it into generated code.

### Server Edition: build every change

Work in an edit → build → fix loop: change one logical unit, build, fix every reported error, and continue only when the build is clean. Before the first build, load the `canoe-medtech-se-tests` skill and call `Project_Open({projectDir})` (leave out the optional `workspaceDir`: it defaults to `<projectDir>/.vector/mcp`, and one that is or contains the project folder is rejected), then `Configuration_Create({environment: <env: handle>, testUnits: [<tu: handles>], edition, scenario?})` once (`Build` without a configuration is rejected with `NoConfiguration`; don't re-open the project between edits). Then `Configuration_Build({})`; while its `status` is not `Ended`, poll `Job_Wait({job, waitSeconds})`; on `outcome: "BuildFailed"` open each `buildFailures[].stderrFile`, which holds the compiler errors with file and line (`message` is only a one-line summary). Do a final build before considering the task done.

## Routing table

Open the matching reference *before* writing code in that area. The parameter tables, event signatures, and syntax variants in those files are not reproduced anywhere else, and guessing them from memory is how bugs get introduced. These references are curated for the most common CAPL tasks, not an exhaustive language spec; for anything they do not cover, rely on the official Vector CANoe/CAPL documentation.

| If the task touches | Open this reference |
|---|---|
| **Events & timers** — `on message`, `on timer`, `on key`, `on signal`, `on start`, catch-all events (non-vCDL only — see `vcdl-listeners.md` and `vcdl-methods.md` for vCDL events) | `references/events-and-timers.md` |
| **Functions & parameters** — Function signatures, parameter types, `&` / `*` semantics, wildcard parameters, `callContext` | `references/functions-and-parameters.md` |
| **Variables & locals** — Local declaration discipline, `static` / `stack`, globals in `variables { }`, scope, calls inside `variables { }` | `references/variables-and-locals.md` |
| **Strings & arrays** — `char[]` sizing, string literal rules, `strlen` vs `mbstrlen`, string functions (`strncpy`/`snprintf`/`strstr`/`strtol`, `_off` offset forms), arrays, associative fields (maps) | `references/strings-and-arrays.md` |
| **Messages & signals** — CAN message creation, `$signal` direct-access notation, signal qualification, `output()`, signal limits, `msg.byte/word/long` | `references/messages-and-signals.md` |
| **System variables** — `sysvar::`, `@sysvar::ns::var` direct-access notation (e.g. `@sysvar::ns::var = v;`), `sysDefineVariable*`, `sysGetVariable*`, `sysSetVariable*`, `on sysvar` / `sysvar_change` / `sysvar_update` | `references/system-variables.md` |
| **Ethernet & sockets** — `ethernetPacket`, `Init` / `CompletePacket`, `SetData`, raw vs protocol payloads, TCP/UDP socket API (`TcpOpen`/`UdpOpen`, `On*` callbacks), TCP/IP socket constants (`INVALID_SOCKET`, `SOCKET_ERROR`, `WSA_INVALID_PARAMETER`) | `references/ethernet.md` |
| **vCDL declarations** — vCDL file structure, namespaces, interfaces, member access (`::`, `.`, `$`, `[]`), enums, nested objects/structs | `references/vcdl-declarations.md` |
| **vCDL listeners** — vCDL listeners: `on value_change`, `on value_update`, `on any_value_change`, `on any_value_update`, `$this` / `this.object.Path` semantics | `references/vcdl-listeners.md` |
| **vCDL methods** — vCDL methods: `Call` / `CallAsync`, `reverse<>`, `callContext`, `on fct_called` / `fct_calling` / `fct_returning` / `fct_returned` (+ `any_` variants) | `references/vcdl-methods.md` |
| **vCDL object access** — `distObjRef` (typed/wildcard/`reverse<>`), `Connect`/`Disconnect`/`SubscribeAll`, `IsValid`, `resetDistObjValues`, `getAttribute`, `lookupDistObj` | `references/vcdl-object-access.md` |
| **Data types** — Exact scalar sizes / ranges, object class list, bus-specific message types, special types (timers, signals, sysvars), `.phys`/`.raw` and `(type)`-cast conversion | `references/data-types-reference.md` |
| **Special features** — `#include`, `#pragma`, `#if MEASUREMENT_SETUP` / conditional compilation, `delegate(...)` anonymous functions, full `runError` / `write` signatures, `write`/`snprintf` format specifiers, math built-ins | `references/special-features.md` |
| **Test units** — `export testcase`, verdicts and test-step reporting (`TestStep`, `TestStepPass`, `TestStepFail`, ...), waiting on signals / system variables / messages / distributed objects (`TestWaitForSignalMatch`, `TestWaitForSysVar`, `TestWaitForUpdate`, ...), joining several conditions, background checks (`ChkStart_*`), and concurrent test logic (`on testUnitStart`, `testPass(testCaseHandles::...)`) | `references/test-units.md` |
| **Test unit / test tree YAML** — `.vtestunit.yaml`, `.vtesttree.yaml`, sequential vs concurrent, parameterization, fixtures, traceability | the `canoe-medtech-se-tests` skill → `references/test-unit-yaml.md` |

If a task spans multiple areas — e.g. a test that uses a timer, sends a CAN message, and reacts to a sysvar — open each matching reference before you start writing. The context cost of reading references is low compared to the cost of producing wrong code.

