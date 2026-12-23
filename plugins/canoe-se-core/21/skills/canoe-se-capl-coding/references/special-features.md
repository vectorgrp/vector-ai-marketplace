# Special Features

## Include Files

Place an `includes {}` section at file scope; each `#include` names an existing `.cin`/`.can`
file (the placeholder name below will not compile until the file exists).

```text
includes
{
    #include "myInclude.cin"
}
```

## Compiler Commands

These `#pragma` forms are not confirmed in the CAPL help docs and do not compile standalone --
treat the list as a reference of pragma names, not as copy-pasteable code, and verify the exact
form before use.

```text
#pragma message("Debug message")
#pragma warning(disable: 2005)
#pragma library("myLibrary.dll")
#pragma netlibrary("myDotNetLibrary.dll")
```

## Conditional compilation

Conditional compilation directives must be placed inside a CAPL section/block, such as a function or event handler.
They cannot wrap complete top-level function declarations.

```capl
void logBuildContext()
{
#if MEASUREMENT_SETUP
    write("measurement setup");
#elif SIMULATION
    write("simulation");
#else
    write("other context");
#endif
}

// Custom condition
void logDebug()
{
#define DEBUG_MODE
#if DEBUG_MODE
    write("debug");
#endif
}

// WRONG -- a directive may not wrap a whole top-level function declaration.
// Put the #if INSIDE the function body (as above), not around it.
// #if DEBUG_MODE
// void logDebug() { write("debug"); }
// #endif
```

On Linux CANoe Server Edition, the preprocessor predefines `LINUX`. Use `#if LINUX` / `#endif` (same
placement rules as above -- inside a function or event handler body) to guard code paths that only
apply on the Linux SE host.

```capl
void platformSpecificSetup()
{
#if LINUX
  write("running on Linux SE");
#else
  write("running on Windows");
#endif
}
```

## Delegates (Anonymous Functions)

A `delegate` is an inline callback passed where a function pointer is expected (the shape below is a
placeholder; `someFunction` and the parameter type must match a real callback signature -- see the
`sysExec` form-3 example below for a compiling delegate).

```text
someFunction(delegate (callContext context) {
    // Function body
});
```

## runError vs write

`runError(errNum, reserved)` prints `errNum` to the Write Window AND TERMINATES the measurement --
it is NOT a debug print. `errNum` below 1000 is reserved for Vector internals; the second argument
is reserved for future use. For ordinary debug output use `write(...)`, which keeps the measurement
running.

```capl
// CORRECT -- debug output, measurement keeps running
on key 'r'
{
  long rpm;
  rpm = -5;
  if (rpm < 0) write("rpm out of range: %d", rpm);
}

// WRONG -- runError stops the run; you lose the rest of the measurement
// if (rpm < 0) runError(1001, 1);
```

## Write Family (output to the Write Window)

Decision guide: plain log line -> `write`. Own page / colored / logged-to-file output ->
`writeCreate` once, then `writeLineEx`/`writeEx`. Same-line update (no newline) -> `writeEx`.

`write` is based on the C function `printf` (see format table below). The compiler does NOT
check the format string; a wrong specifier gives undefined output. Each `write` call starts on
a new line.

| Function | Signature | Purpose |
|---|---|---|
| `write` | `void write(char format[], ...)` | One line to the Write Window (System page). |
| `writeEx` | `void writeEx(long sink, dword severity, char format[], ...)` | Append to the LAST line of a sink (no new line). |
| `writeLineEx` | `void writeLineEx(long sink, dword severity, char format[], ...)` | New line on a sink. |
| `writeCreate` | `dword writeCreate(char name[])` | Create a page; returns its sink id. |
| `writeConfigure` | `void writeConfigure(dword sink, dword lines, dword logEnable, char file[])` | Configure buffer size / file logging of a page. |
| `writeClear` | `void writeClear(dword sink)` | Clear a page (`-1` clears all tabs). |
| `writeDestroy` | `void writeDestroy(dword sink)` | Remove a page created by `writeCreate`. |
| `writeToLog` | `void writeToLog(char format[], ...)` | One line to the ASCII/BLF logging file; prepends `//` comment chars + a timestamp. Result limited to 1024 chars. |
| `writeToLogEx` | `void writeToLogEx(char format[], ...)` | Same, but NO comment chars and NO timestamp. Result limited to 1024 chars. |

Sink ids differ by function -- do not reuse one list for all three:
- `writeEx`/`writeLineEx` accept `-4`=Trace Window+logging file, `-3`=Trace Window, `-2`=logging file,
  `0`=System page, `1`=CAPL page, `4`=Test page (`-1` is Reserved -- not a usable sink).
- `writeClear` accepts `0`=System page, `1`=CAPL page, any id returned by `writeCreate`, and
  `-1`=clear all tabs. It does NOT take `-4`/`-3`/`-2`/`4`.

Severity (`writeEx`/`writeLineEx`): `0`=Success, `1`=Information, `2`=Warning, `3`=Error.
(Source: write, writeEx, writeLineEX, writeCreate, writeClear, writeDestroy.)

CANoe Server Edition is headless and has no Write Window: output of `write`/`writeEx`/`writeLineEx` is
collected in the instance's `writeLog` file -- read it back once the instance has ended.

```capl
// CORRECT -- own page, lifecycle in event handlers (sink id held in a global)
variables
{
  long mPage;
}

on key 'c'
{
  mPage = writeCreate("Diagnostics");
  writeConfigure(mPage, 200, 1, "/tmp/diag.txt");   // POSIX path on Linux SE -- no drive letters
  writeLineEx(mPage, 1, "Diagnostics page ready");
}

on key 's'
{
  char c;
  c = 'A';
  writeEx(mPage, 1, "%c ", c);   // appends, no new line
}

on key 'd'
{
  writeClear(mPage);
  writeDestroy(mPage);
}
```

## write / snprintf Format Specifiers

This is the canonical specifier table. `snprintf` uses the exact same format string as `write`
(see strings-and-arrays.md). Match the specifier to the CAPL type -- a mismatch compiles but
prints garbage.
Decision: "print an int64 -> `%lld`"; "print a qword as hex -> `%llX`".

| Specifier | Prints | Use for CAPL type |
|---|---|---|
| `%d` | signed decimal | `int`, `long`, `byte`, `word` |
| `%u` | unsigned decimal | `dword`, `word` |
| `%x` / `%X` | hex (lower / UPPER) | `dword`, `long` |
| `%ld` | signed long decimal | `long` |
| `%I64d` / `%lld` | signed 64-bit decimal | `int64` |
| `%I64u` / `%llu` | unsigned 64-bit decimal | `qword` |
| `%I64X` / `%llX` | unsigned 64-bit hex | `qword` |
| `%f` | fixed-point | `float`, `double` |
| `%e` | scientific notation | `float`, `double` |
| `%g` | shortest of `%f`/`%e` | `float`, `double` |
| `%c` | single character | `char` |
| `%s` | string | `char[]` |
| `%%` | literal `%` | (no argument) |

64-bit values: the length field is `I64` or `ll`, so both spellings are valid -- `%I64d`/`%I64u`/`%I64X`
(Windows alias) and `%lld`/`%llu`/`%llX`. Width/precision work as in C: `%7.3f` = min width 7,
3 decimals. (Source: write, snprintf, Write Format Expressions.)

On Linux CANoe Server Edition, prefer the `%lld`/`%llu`/`%llX` spellings over `%I64d`/`%I64u`/`%I64X` --
the latter are a Windows-only alias and are not guaranteed on the Linux toolchain.

```capl
// CORRECT -- each specifier matched to its CAPL type
on key 'p'
{
  long   i = 42;
  dword  d = 0x1234;
  qword  q = 0x1234567890ABCDEFLL;
  double f = 123.456;
  char   name[20] = "Vector";

  write("int=%d  uint=%u  hex=0x%X  char=%c", i, d, d, 'A');
  write("str=%s  float=%.3f  sci=%e  shortest=%g", name, f, f, f);
  write("int64=%lld  qword=%llu  qword hex=0x%llX", q, q, q);
  write("literal percent: 100%%");

  // WRONG -- %d on a qword truncates to 32 bits; use %llu/%lld
  // write("q=%d", q);
  // WRONG -- %f on an integer prints garbage; convert or use %d
  // write("i=%f", i);
}
```

## Math and Misc Built-Ins

| Function | Signature | Notes |
|---|---|---|
| `abs` | `long abs(long)` / `double abs(double)` | Overloaded; result type follows the argument type. |
| `_min` / `_max` | `T _min(T x, T y)` for `long`/`dword`/`int64`/`qword`/`float` | Both args same type. |
| `_pow` | `double _pow(double x, double y)` | x to the power y. |
| `sqrt` | `double sqrt(double x)` | Square root. |
| `_floor` | `float _floor(float x)` | Largest integer <= x. |
| `_ceil` | `float _ceil(float x)` | Smallest integer >= x. |
| `_round` | `long _round(double x)` | Symmetric arithmetic rounding; `_round64` returns `int64`. |
| `random` | `dword random(dword num)` | Random value in `[0, num-1]`. |
| `IsNaN` | `byte IsNaN(float x)` | Returns 1 if NaN. Do NOT test `x != x` -- unreliable in CAPL. |
| `IsInf` | `byte IsInf(float x)` | Returns 1 if +/- infinity. |

(Source: General "Trigonometric and Mathematical Functions"; abs, _min, _pow, sqrt, _floor, _round, random, IsNaN, IsInf.)

```capl
// CORRECT -- result variable type matches the overload that is selected
on key 'm'
{
  long   li;
  dword  rnd;
  double r;
  float  y;

  li  = _min(3, 7);          // integer args -> long form
  li  = _max(3, 7);
  li  = _round(2.5);         // -> 3 (symmetric rounding)
  rnd = random(100);         // 0..99

  r = abs(-15.0);            // double arg -> double form
  r = sqrt(2.0);
  r = _pow(2.0, 10.0);
  r = _floor(3.6);           // 3.0
  r = _ceil(3.1);            // 4.0

  y = 0.0;
  if (IsNaN(y) == 1) write("is NaN");
  if (IsInf(y) == 1) write("is Inf");

  // WRONG -- abs(-15.0) returns double; assigning to long is a type error
  // li = abs(-15.0);
}
```

## System / Application Control

| Function | Signature | Effect |
|---|---|---|
| `sysExec` | `long sysExec(char cmd[], char params[])` (form 1); `long sysExec(char cmd[], char params[], char directory[])` (form 2) | Start an external executable. Returns 1 if started, else 0. Forms 1/2 do NOT wait for the process to finish (no exit code). |
| `sysExec` (callback) | `void sysExec(char cmd[], char params[], char directory[], dword timeoutMs, SysExecCallbackFunction callback)` (form 3) | Start an executable and run `callback(dword result, dword processReturnCode)` on termination (only while the measurement still runs; `timeoutMs` 0 = wait indefinitely). Returns nothing. |
| `sysExit` | `void sysExit()` | Exit the application. |
| `IsRunningInServerEdition` | `long IsRunningInServerEdition()` | Returns `1` when the running instance is CANoe/CANalyzer Server Edition (headless), `0` in the Desktop Edition. Use as a runtime guard to branch DE/SE-specific code paths. |

(Source: General "User Interactions"; sysExec/sysExecCmd, sysExit, msgBeep.)

`sysExecCmd` and `msgBeep` are not available in CANoe Server Edition (Windows and Linux) -- use `sysExec` instead of `sysExecCmd`; there is no equivalent for `msgBeep` (no audio device / GUI in SE). (Source: IsRunningInServerEdition.)

```capl
// CORRECT -- check the return value; SE is headless, so start a non-GUI program
on key 'x'
{
  long started;
  started = sysExec("/bin/true", "");
  if (started == 0) write("could not start process");
}
```

```capl
// CORRECT -- guard DE/SE-only code paths at runtime
void logRuntimeEdition()
{
  if (IsRunningInServerEdition() == 1)
    write("running headless (Server Edition)");
  else
    write("running with a GUI (Desktop Edition)");
}
```

## Common Mistakes

### Missing or stripped encoding directive

```capl
// WRONG — no encoding directive; the file may not work on Linux SE
variables { }
on start { write("hello"); }
```

```capl
// RIGHT — directive is the first line and the file is saved as UTF-8
/*@!Encoding:65001*/
variables { }
on start { write("hello"); }
```

On CANoe Server Edition every CAPL file must start with `/*@!Encoding:65001*/` as its first line and be saved as UTF-8. Add it if it is missing and never remove it (see SKILL.md File-Edit Conventions).

---

### Using `runError` as a debug print

```capl
// WRONG — runError terminates the measurement; not suitable for informational output
if (rpm < 0) runError(1001, 1);
```

```capl
// RIGHT — use write for diagnostics; only use runError when stopping is intentional
if (rpm < 0) write("unexpected rpm: %d", rpm);
```

`runError(N, 1)` terminates the measurement immediately; it is not a debug print. Use `write(fmt, ...)` for informational output. Only call `runError` when the user explicitly requests it or when halting the measurement is the intended behaviour. Reserve error numbers >= 1000 for user-facing errors; numbers below 1000 are reserved by Vector.

---

### Placing conditional compilation directives at the top level

```capl
// WRONG — #if cannot wrap complete top-level function declarations
#if DEBUG_MODE
void logDebug() { write("debug"); }
#endif
```

```capl
// RIGHT — conditional directives must be placed inside a CAPL block
void logDebug()
{
#if DEBUG_MODE
    write("debug");
#endif
}
```

CAPL's preprocessor directives (`#if`, `#elif`, `#else`, `#endif`) must appear inside a function or event handler body. Wrapping whole top-level declarations will cause a compiler error.

---

### Missing `includes` block for `.cin` files

```capl
// WRONG — bare #include outside the includes block is not valid CAPL
#include "myHelpers.cin"
variables { }
```

```capl
// RIGHT — all #include directives belong inside the includes block
includes
{
    #include "myHelpers.cin"
}
variables { }
```

CAPL requires all include directives to be placed inside the top-level `includes { }` section. A bare `#include` outside this block will not compile.
