# Interop: CAPL 1, Native Libraries, C# and Python

CAPL 2 does not replace existing code — it is designed to be added next to it. This file OWNS the boundaries: CAPL 1 in both directions, native `.vmodule` libraries, and the DO-method bridge to other languages.

## Calling CAPL 2 from CAPL 1

Reference the `.capl` file from the CAPL 1 program with `#pragma capl2library`. The directive must stand **at the end of the `includes` section**.

```capl2
// the CAPL 2 file: MyLibrary.capl
module MyLibrary;

public int64 NumberOfChars(String input) {
    return input.CharCount();
}
```

```c
// the CAPL 1 program: OldProgram.can
includes {
  #pragma capl2library("MyLibrary.capl")
}

void SomeFunction(char s[]) {
    stack int64 n;
    n = MyLibrary::NumberOfChars(s);
    Write("'%s' has %I64d characters", s, n);
}

on start { SomeFunction("Grüße aus Stuttgart"); }
```

The **public** functions of the CAPL 2 module appear in a namespace named after the module. Functions that use features CAPL 1 does not know — optional parameter types, complex return types — are **not** exported and simply do not appear.

The referenced `.capl` file is a **library**, so it needs the `module <Name>;` declaration: the pragma exposes "the public functions of the CAPL 2 module" in a namespace named after the module, and without the declaration there is no such name. This is the one case where a CAPL 2 file contributes to a node's behaviour while being a module — the node's program is the `.can` file, and the `.capl` file only supplies functions to it. Keep the event handlers in the `.can` program (`program-structure-and-modules.md`).

## Calling CAPL 1 from CAPL 2

`import` the `.can` / `.cin` file. Its functions appear in a namespace named after the file; rename it with `as`.

```capl2
// the CAPL 1 file: MyLibrary.cin
// int64 Square(long x) { return x*x; }

import "MyLibrary.cin";

on start {
    var squared = MyLibrary::Square(4);
    Write("4 squared is {squared}");
}
```

### Passing strings

CAPL 1 has no `String`, only `char[]`, and does not declare parameter directions.

| The CAPL 1 function… | Pass… |
|---|---|
| only reads the `char[]` | the `String` directly; add `in` for non-literal values to silence the warning |
| writes into the `char[]` | a `StringBuilder` with reserved space, then `ToString()` |

```capl2
import "Write.cin" as CAPL1Write;

on start {
    var s = "Hello, World!";
    CAPL1Write::WriteTheString(in s);       // 'in' = "I know it won't be modified"
}
```

The warning exists because the compiler cannot know whether the CAPL 1 side modifies the buffer. Literals and unmodifiable expression results (e.g. a concatenation) never warn.

### Passing arrays and lists

A CAPL 1 array parameter is presented to CAPL 2 as a **slice**. A list or an array converts to a slice automatically; use the slicing operator to pass a part.

```capl2
// CAPL 1: void CalcSum(char buffer[], dword numbers[])
import "arrays.cin" as ArrayHelpers;

on start {
    var sb = StringBuilder(20);
    uint32[] numbers = [1, 2, 3, 4];
    ArrayHelpers::CalcSum(sb, numbers);        // whole list -> slice
    Write(sb.ToString());                      // "Sum: 10"
    ArrayHelpers::CalcSum(sb, numbers[1:3]);   // part of the list
    Write(sb.ToString());                      // "Sum: 5"
}
```

`StringBuilder` copies its internal buffer on `ToString()` and can be reused for the next call.

## Native libraries (`.vmodule`)

Native libraries — historically "CAPL DLLs" — must be provided as a `.vmodule` file and export an *export table* (search the CANoe help for "CAPL DLL"). They can be written in C, C++, Rust or anything with a C interface.

```capl2
import "capldll.vmodule" as MyLibrary;

uint32 gHandle;

on pre_start {
  gHandle = capldll::Register();
}

on start {
  MyLibrary::dllInit(gHandle);
}

on key '1' {
  MyLibrary::dllPut(36);
  Write("Result: 0x{MyLibrary::dllGet():X}");

  uint8[10] dataToPut = [ 9, 8, 7, 55, 66, 77, 0, 0, 0, 0 ];
  MyLibrary::dllPutDataOnePar(dataToPut[:]);        // array -> slice
  uint8[10] buffer = [0;10];
  MyLibrary::dllGetDataOnePar(buffer[:]);
  Write("Data received: {buffer}");
}

on stop {
  MyLibrary::dllEnd(gHandle);
}
```

- `capldll::Register()` (auto-imported `core::capldll` module) returns a handle that lets the library keep per-node/per-program data.
- Array parameters of the library are slices in CAPL 2.
- On Windows, DLLs are only searched in a few directories — put the DLL somewhere on the `PATH`.
- **Not supported yet**: callback functions from the library into CAPL 2, and library versioning.
- Vector cannot support user-written native libraries; they bypass every safety guarantee of the language.

## C# and Python

Direct calls (`import "Helpers.dll" as CSharp;`) are **announced for a future version and not available now**. The supported bridge today is **internal DO methods**: they can be declared in vCDL with any vCDL data type, and both calling and implementing work in every CANoe programming language.

```text
// vCDL
namespace Interop {
    object ToCSharp {
        internal method int32 ConvertDouble(double param1, out double param2);
    }
    object ToCAPL2 {
        internal method int32 DoubleToString(double param1, out String param2);
    }
}
```

```capl2
// CAPL 2 side: implement one method and call the other
on fct_called Interop::ToCAPL2.DoubleToString {
    this.param2 = "{this.param1}";
    this.Result = 0;
}

on start {
    double original = math::consts::f64::PI;
    var ret = Interop::ToCSharp.ConvertDouble.Call(original, out var converted);
    Write("Result {ret}, original {original}, converted {converted}");
}
```

Choose the coupling deliberately:

| Method direction | Call style | Coupling |
|---|---|---|
| `internal` | synchronous `Call` | tight, no network involved |
| `provided` / `consumed` | asynchronous `CallAsync` | loose, survives a networked deployment |

Call mechanics and call contexts: `simulation-values.md`. Declaring the vCDL: the `canoe-medtech-se-vcdl-coding` skill.

## Exported functions in test units

Test units may aggregate files of all supported languages. Each file can export functions that other files of the same test unit — and, in vTESTstudio, test tables — can call. This is the natural way to mix a CAPL 2 test case with existing CAPL 1 helper code.

## Common Mistakes

### Putting `#pragma capl2library` in the wrong place

```c
// WRONG — must be at the END of the includes section
includes {
  #pragma capl2library("MyLibrary.capl")
  #include "other.cin"
}
```

```c
// RIGHT
includes {
  #include "other.cin"
  #pragma capl2library("MyLibrary.capl")
}
```

The directive is defined to appear last in `includes`; other positions are not supported.

### Expecting every CAPL 2 function to be callable from CAPL 1

```capl2
// WRONG — an optional parameter type is not representable in CAPL 1
public int64 Lookup(String? key) { /* ... */ }
```

```capl2
// RIGHT — expose a CAPL 1-compatible signature
public int64 Lookup(String key) { /* ... */ }
```

Only public functions whose signature uses types CAPL 1 understands are exported; the rest silently do not appear in the namespace.

### Passing a `String` to a CAPL 1 out-parameter

```capl2
// WRONG — Strings are immutable, there is no buffer to write into
String buffer = "";
CAPL1::FillBuffer(buffer);
```

```capl2
// RIGHT
var buffer = StringBuilder(64);
CAPL1::FillBuffer(buffer);
Write(buffer.ToString());
```

A CAPL 1 `char[]` out-parameter needs reserved, writable memory; `StringBuilder` is that buffer.

### Importing a C# assembly directly

```capl2
// WRONG — not available in the current version
import "Helpers.dll" as CSharp;
```

```capl2
// RIGHT — bridge through an internal DO method declared in vCDL
var ret = Interop::ToCSharp.ConvertDouble.Call(original, out var converted);
```

Direct C#/Python interop is documented as a future feature; DO methods are the working mechanism today.

### Forgetting `capldll::Register()` for a native library

```capl2
// WRONG — the library has no per-node data
on start { MyLibrary::dllInit(0); }
```

```capl2
// RIGHT
uint32 gHandle;
on pre_start { gHandle = capldll::Register(); }
on start { MyLibrary::dllInit(gHandle); }
```

`Register` is the mechanism by which a native library keeps separate state per program or simulated node; register in `on pre_start`, before the library is used.
