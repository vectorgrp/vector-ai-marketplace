# CASL language essentials

What you need to write CASL that compiles and does what it says. Every example is quoted from
`examples.md` (same id), with its expected compile result and output there.

## Shape of a script

- A script is statements at top level, executed top to bottom. No `main`, no entry point.
  `script_check` and the task list compile code **as a script**.
- Statements end with `;`, blocks use `{ }`, comments are `//` and `/* */`.
- Functions may be defined in the script with `function` and called after their definition.
- A name in a call is resolved in this order: function defined in the script, project user
  function, built-in. A script function with a built-in's name hides the built-in.
- A call to a name that is none of these does not compile; the diagnostic names it.
- The script ends when the last statement ran (`FinishedReturn`), at `return expr;` (the value
  becomes `exitCode`), or at `cancel;` (`FinishedCancel`, `exitCode` 0). Only a natural end
  without `return` leaves no `exitCode`.

**VM-LANG-01** — declarations and `Write` · compiles

```casl
int i = 3;
double d = 2.5;
string s = "abc";
Write("i=%d d=%g s=%s", i, d, s);
```

**VM-LANG-20** — `return` value becomes `exitCode` · compiles

```casl
Write("done");
return 7;
```

**VM-LANG-21** — `cancel` · compiles

```casl
Write("before");
cancel;
Write("after");
```

**VM-LANG-14** — syntax error (negative) · does not compile

```casl
int broken = ;
```

## Names and case

- **Keywords and built-in names are case-insensitive** (`if`, `IF`; `Write`, `write`).
- **Variable names are case-sensitive.** `Count` and `count` are different; an undeclared name may
  silently resolve to a signal of that name in a device database.

**VM-LANG-02** — keywords and built-in names are case-insensitive · compiles

```casl
VAR x;
x = 1;
IF (x == 1) {
  write("upper ok");
}
```

**VM-LANG-03** — variable names are case-sensitive (negative) · does not compile

```casl
var Count;
count = 1;
```

## Types and declarations

| Keyword | Type |
|---|---|
| `var`, `double` | 64-bit floating point, the default choice |
| `float` | 32-bit floating point |
| `char` / `byte` | signed / unsigned 8 bit |
| `short` / `word` | signed / unsigned 16 bit |
| `int` / `unsigned int` | **16 bit** by default |
| `long` / `dword` | signed / unsigned 32 bit |
| `string` | text, grows as needed |
| `varref` | reference to a variable or signal |

- Use `var` for numbers and `long` for integers that may exceed 32767: `int` wraps silently
  (40000 becomes -25536).
- **A declaration initializer must be a constant.** Assign computed values in a separate
  statement. A non-constant initializer still compiles, with a diagnostic, and the variable
  holds 0 instead of the computed value.
- **Variables are static by default.** The initializer is applied once, not each time the
  declaration is reached: inside a function the value survives between calls. For a fresh
  value on every call declare `local var n;` and **assign** it: `local var n = 0;` compiles but
  leaves `n` uninitialized. `static` and `global` are the other storage classes.

**VM-LANG-24** — computed value assigned after the declaration · compiles

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

**VM-LANG-23** — non-constant declaration initializer (diagnostic) · compiles

```casl
var a = 2;
var b = a * 3;
Write("b=%g", b);
```

**VM-LANG-25** — `var` and `long` for integers · compiles

```casl
long big;
var v;
big = 100000;
v = 100000;
Write("long=%d var=%g", big, v);
```

**VM-LANG-26** — `int` is 16 bit · compiles

```casl
int small;
small = 40000;
Write("small=%d", small);
```

**VM-LANG-27** — locals are static by default · compiles

```casl
function double CountStatic()
{
  var n = 0;
  n = n + 1;
  return n;
}

function double CountLocal()
{
  local var n;
  n = 0;
  n = n + 1;
  return n;
}

CountStatic();
CountLocal();
Write("static=%g local=%g", CountStatic(), CountLocal());
```

**VM-LANG-29** — `local` declaration with an initializer (pitfall) · compiles

```casl
function double CountLocalBroken()
{
  local var n = 0;
  n = n + 1;
  return n;
}

Write("broken=%g", CountLocalBroken());
```

## Arrays

- `var a[5];` one dimension, `var m[2][3];` rows and columns, indices from 0.
- Initializer lists `{1, 2, 3}` are allowed (constants only).
- `xsizeof(a)` is the column count, `ysizeof(a)` the row count. `sizeof` on a local array is a
  runtime error.
- `string names[];` declares a dynamic string array for `StringArrayAppend` and friends
  (VM-STR-06).

**VM-LANG-04** — one-dimensional arrays · compiles

```casl
var a[5];
var b[3] = {1, 2, 3};
int i;
for (i = 0; i < 5; i++) {
  a[i] = i * i;
}
Write("n=%d last=%g sum=%g", xsizeof(a), a[4], b[0] + b[1] + b[2]);
```

**VM-LANG-05** — two-dimensional arrays · compiles

```casl
var m[2][3];
m[1][2] = 5;
Write("rows=%d cols=%d m12=%g", ysizeof(m), xsizeof(m), m[1][2]);
```

## Strings

- A `string` variable is passed wherever a signature says `BUFFER` (output) or `STRING`.
- Build strings with `StrCat`, `SPrint`, `StrCpy`, `StrReplace`; compare with `StrCmp`, which
  returns 0 for equal, -1 for less and **-2** for greater (1 means error).
- Format strings (`Write`, `Writef`, `SPrint`, `FPrint`, `SetScriptResult`) take `%d %i %u %x %X
  %o %c %f %e %g %s` with flags, width and precision; `%%` is a literal percent.
- **Escapes are only `\n`, `\r`, `\t`, `\"`.** Any other backslash sequence becomes one backslash
  and drops the next character. Write paths with `/` or `\\`.
- A literal holds at most 1024 characters; adjacent literals are joined into one.

**VM-STR-01** — `StrCat`, `StrLen`, `StrFind` · compiles

```casl
string s = "abc";
StrCat(s, "def");
Write("%s len=%d pos=%d miss=%d", s, StrLen(s), StrFind(s, "def"), StrFind(s, "xyz"));
```

**VM-STR-02** — `SPrint` · compiles

```casl
string out;
SPrint(out, "%03d|%.2f|%x", 7, 3.14159, 255);
Write("%s", out);
```

**VM-STR-03** — `StrCmp` return values · compiles

```casl
Write("eq=%d lt=%d gt=%d nocase=%d", StrCmp("a", "a"), StrCmp("a", "b"), StrCmp("b", "a"), StrCmp("ABC", "abc", -1, 0));
```

**VM-LANG-17** — escapes and adjacent literals · compiles

```casl
Write("tab[\t] quote[\"] "
      "joined");
```

**VM-LANG-28** — backslashes in paths · compiles

```casl
Write("%s|%s|%s", "C:/Temp/a.txt", "C:\\Temp\\a.txt", "C:\Data\a.txt");
```

## Operators

C precedence, loosest first: assignments `= += -= *= /= %= <<= >>= |= &= ^=`; `?:`; `||`; `&&`;
`|`; `^`; `&`; `== !=`; `> >= < <=`; `<< >>`; `+ -`; `* / %`; unary `! ~ - + ++ --` and casts.
`true` is 1, `false` is 0.

- **The conditional operator needs its condition in parentheses:** `(x > 1) ? a : b`.
- Division by zero ends the script with status `Failure`.

**VM-LANG-12** — conditional operator with a parenthesised condition · compiles

```casl
var x = 2;
var y;
y = (x > 1) ? 10 : 20;
Write("y=%g", y);
```

**VM-LANG-13** — conditional operator with a bare condition (negative) · does not compile

```casl
var x = 2;
var y;
y = x > 1 ? 10 : 20;
```

**VM-LANG-22** — division by zero · compiles

```casl
var z = 0;
var r;
Write("before");
r = 1 / z;
Write("after");
```

## Control flow

`if`/`else`, `while`, `do … while`, `for`, `switch` with constant `case` labels and `default`,
`break`, `continue`, `return`, `cancel`. A `for` may declare its loop variable, which then needs
an initializer. **`goto` and labels do not compile.**

**VM-LANG-06** — control flow · compiles

```casl
var i = 0;
var evens = 0;
var n = 0;
while (i < 10) {
  i++;
  if (i % 2 == 1) {
    continue;
  }
  evens += i;
}
do {
  n++;
} while (n < 3);
switch (n) {
  case 1:
    Write("one");
    break;
  case 3:
    Write("three");
    break;
  default:
    Write("other");
}
Write("evens=%d n=%d", evens, n);
```

**VM-LANG-07** — `for` with a declared loop variable · compiles

```casl
var sum = 0;
for (int k = 0; k < 3; k++) {
  sum += k;
}
Write("sum=%d", sum);
```

**VM-LANG-08** — `for` declaration without initializer (negative) · does not compile

```casl
var sum = 0;
for (int k; k < 3; k++) {
  sum += k;
}
```

**VM-LANG-11** — `goto` (negative) · does not compile

```casl
var x = 0;
goto done;
```

## Functions

- `function <datatype> <Name>(<params>) { … }`; the data type is optional. Parameters may only be
  `var`, `double`, `varref` or `string` (or untyped); arrays as `name[]`.
- Math is part of the language, not of the built-in list: `sin cos tan asin acos atan sinh cosh
  tanh exp ln log sqrt sqr abs sgn ceil floor fmod pow isnan rnd()`. `log` is base 10,
  `ln` natural, `pow` (not `powf`), `rnd()` takes no argument.

**VM-LANG-09** — script-local function · compiles

```casl
function double Square(var x)
{
  return x * x;
}

Write("sq=%g", Square(3));
```

**VM-LANG-10** — function parameter of type `int` (negative) · does not compile

```casl
function double Twice(int a)
{
  return 2 * a;
}
```

**VM-LANG-16** — math keywords · compiles

```casl
Write("%g %g %g %g %g %g %g", sqrt(16), pow(2, 10), log(1000), ln(10), abs(-3), floor(2.7), fmod(7, 3));
```

## Preprocessor and structures

`#define`, `#undef`, `#ifdef`/`#ifndef`/`#else`/`#endif` and `#include "file"` are available.
`struct Name { members };` declares a structure type.

**VM-LANG-18** — `#define` · compiles

```casl
#define LIMIT 3
Write("limit=%d", LIMIT);
```

**VM-LANG-19** — `struct` · compiles

```casl
struct Point {
  var x;
  var z;
};
Point p;
p.x = 1;
p.z = 2;
Write("sum=%g", p.x + p.z);
```

## Devices and signals

- `<Device>.<Signal>` reads a signal's current value; `<Device>.<Builtin>(…)` calls a built-in
  marked `<device>.` in `functions.md`.
- `current_device.<Builtin>(…)` uses the device set with `SetCurrentDevice` or with
  `script_set_config {deviceName}`. **Set it first**: if none is set when the call runs, vMeasure
  asks the user in a dialog, which blocks an MCP-started script.
- The prefix is the device name in the project (the `device_*` tools list it), not the driver
  name.
- An unknown device name is a compile error; a `<device>.` built-in without a prefix too.

**VM-DEV-03** — direct signal access through the device · compiles if the project has the device

```casl
var v;
v = MyDevice.MySignal;
Write("MySignal=%g", v);
```

**VM-DEV-04** — call through `current_device` · compiles

```casl
SetCurrentDevice("MyDevice");
Write("online=%d", current_device.IsOnline());
```

**VM-DEV-02** — device-bound call on an unknown device (negative) · does not compile

```casl
Write("online=%d", NoSuchDeviceXyz.IsOnline());
```
