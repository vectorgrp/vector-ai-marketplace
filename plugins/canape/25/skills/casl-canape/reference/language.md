# CASL language essentials

What you need to write CASL that compiles and does what it says. Every example is also in
`examples.md`, under the same id, with its expected output.

## Shape of a script

- A script is statements at top level, executed top to bottom. No `main`, no entry point.
  `script_check` and the task list compile code **as a script**.
- Statements end with `;`, blocks use `{ }`, comments are `//` and `/* */`.
- Functions may be defined in the script with `function` and called after their definition.
- A name in a call is resolved in this order: function defined in the script, project user
  function, built-in, DLL function. A script function with a built-in's name hides the built-in.
- The script ends when the last statement ran (`FinishedReturn`), at `return expr;` (the value
  becomes `exitCode`), or at `cancel;` (`FinishedCancel`, `exitCode` 0). Only a natural end
  without `return` leaves no `exitCode`.
- CANape can run scripts when it starts: `CANape64.exe -b <script file>` runs the listed
  scripts one after another (batch mode), `-bc <script file> <arguments>` passes arguments that
  the script reads with `GetArgCnt` and `GetArg`.

**CS-LANG-01** — declarations and `Write` · compiles

```casl
int i = 3;
double d = 2.5;
string s = "abc";
Write("i=%d d=%g s=%s", i, d, s);
```

**CS-LANG-20** — `return` value becomes `exitCode` · compiles

```casl
Write("done");
return 7;
```

**CS-LANG-21** — `cancel` · compiles

```casl
Write("before");
cancel;
Write("after");
```

## Names and case

- **Keywords and built-in names are case-insensitive** (`if`, `IF`; `Write`, `write`).
- **Variable names are case-sensitive.** `Count` and `count` are different; an undeclared name may
  silently resolve to a signal of that name in a device database.
- An unknown function name does not compile; the diagnostic names it.
- **There are no character literals.** Single quotes delimit signal names that are not plain
  identifiers, such as `MyDevice.'A.B'`; `'A'` does not compile. Write the character code
  instead: `0x41`.

**CS-LANG-02** — keywords and built-in names are case-insensitive · compiles

```casl
VAR x;
x = 1;
IF (x == 1) {
  write("upper ok");
}
```

**CS-LANG-03** — variable names are case-sensitive (negative) · does not compile

```casl
var Count;
count = 1;
```

**CS-LANG-30** — character literal (negative) · does not compile

```casl
char c = 'A';
```

## Types and declarations

| Keyword | Type |
|---|---|
| `var`, `double` | 64-bit floating point — the default choice |
| `float` | 32-bit floating point |
| `char` / `byte` | signed / unsigned 8 bit |
| `short` / `word` | signed / unsigned 16 bit |
| `int` / `unsigned int` | **16 bit** |
| `long` / `dword` | signed / unsigned 32 bit |
| `string` | text, grows as needed |
| `varref` | reference to a variable or signal |

- Use `var` for numbers and `long` for integers that may exceed 32767: `int` wraps silently
  (40000 becomes -25536).
- **Variables are static by default.** A constant initializer is applied once, not each time
  the declaration is reached — inside a function the value survives between calls. For a
  fresh value on every call declare it `local`: `local var n = 0;` sets `n` on every call.
  `static` and `global` are the other storage classes.
- **A computed initializer is evaluated each time the declaration is reached**, also inside a
  function: `var s = p * 2;` gives the current value on every call. Only constant
  initializers run once. Assigning in a separate statement (CS-LANG-24) makes the intent
  obvious.

**CS-LANG-24** — computed value assigned after the declaration · compiles

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

**CS-LANG-23** — computed declaration initializer · compiles

```casl
var a = 2;
var b = a * 3;
Write("b=%g", b);
```

**CS-LANG-25** — `var` and `long` for integers · compiles

```casl
long big;
var v;
big = 100000;
v = 100000;
Write("long=%d var=%g", big, v);
```

**CS-LANG-26** — `int` is 16 bit · compiles

```casl
int small;
small = 40000;
Write("small=%d", small);
```

**CS-LANG-27** — variables are static by default · compiles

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

**CS-LANG-29** — `local` declaration with an initializer · compiles

```casl
function double CountLocalInit()
{
  local var n = 0;
  n = n + 1;
  return n;
}

Write("init=%g", CountLocalInit());
```

## Arrays

- `var a[5];` one dimension, `var m[2][3];` rows and columns, indices from 0.
- Initializer lists `{1, 2, 3}` are allowed (constants only).
- `xsizeof(a)` is the column count, `ysizeof(a)` the row count. `sizeof` on a local array is a
  runtime error.
- `string names[];` declares a dynamic string array for `StringArrayAppend` and friends.

**CS-LANG-04** — one-dimensional arrays · compiles

```casl
var a[5];
var b[3] = {1, 2, 3};
int i;
for (i = 0; i < 5; i++) {
  a[i] = i * i;
}
Write("n=%d last=%g sum=%g", xsizeof(a), a[4], b[0] + b[1] + b[2]);
```

**CS-LANG-05** — two-dimensional arrays · compiles

```casl
var m[2][3];
m[1][2] = 5;
Write("rows=%d cols=%d m12=%g", ysizeof(m), xsizeof(m), m[1][2]);
```

## Strings

- A `string` variable is passed wherever a signature says `BUFFER` (output) or `STRING`.
- **Assign with `StrCpy`.** `string s = "abc";` is allowed in a declaration, a later `s = "abc";`
  does not compile (CS-STR-07).
- Build strings with `StrCat`, `SPrint`, `StrCpy`, `StrReplace`; compare with `StrCmp`, which
  returns 0 for equal, -1 for less and **-2** for greater (1 means error).
- Format strings (`Write`, `Writef`, `SPrint`, `FPrint`, `SetScriptResult`) take `%d %i %u %x %X
  %o %c %f %e %g %s` with flags, width and precision; `%%` is a literal percent.
- **Escapes are only `\n`, `\r`, `\t`, `\"`.** Any other backslash sequence becomes one backslash
  and drops the next character. Write paths with `/` or `\\`.
- A literal holds at most 1024 characters; adjacent literals are joined into one.

**CS-STR-01** — `StrCat`, `StrLen`, `StrFind` · compiles

```casl
string s = "abc";
StrCat(s, "def");
Write("%s len=%d pos=%d miss=%d", s, StrLen(s), StrFind(s, "def"), StrFind(s, "xyz"));
```

**CS-STR-02** — `SPrint` · compiles

```casl
string out;
SPrint(out, "%03d|%.2f|%x", 7, 3.14159, 255);
Write("%s", out);
```

**CS-STR-03** — `StrCmp` return values · compiles

```casl
Write("eq=%d lt=%d gt=%d nocase=%d", StrCmp("a", "a"), StrCmp("a", "b"), StrCmp("b", "a"), StrCmp("ABC", "abc", -1, 0));
```

**CS-STR-07** — assigning a literal to a string variable (negative) · does not compile

```casl
string s;
s = "abc";
```

**CS-STR-08** — `StrFind` with a literal as first argument · compiles · prints `lit=-2 var=3`

```casl
string s = "abcdef";
var lit;
var pos;
lit = StrFind("abcdef", "def");
pos = StrFind(s, "def");
Write("lit=%d var=%d", lit, pos);
```

**CS-LANG-17** — escapes and adjacent literals · compiles

```casl
Write("tab[\t] quote[\"] "
      "joined");
```

**CS-LANG-28** — backslashes in paths · compiles

```casl
Write("%s|%s|%s", "C:/Temp/a.txt", "C:\\Temp\\a.txt", "C:\Data\a.txt");
```

**CS-LANG-32** — width, precision, padding and hex in format strings · compiles · prints
` 3.14|42    |0007|0xff|ok`

```casl
Write("%5.2f|%-6d|%04d|%#x|%s", 3.14159, 42, 7, 255, "ok");
```

## Operators

C precedence, loosest first: assignments `= += -= *= /= %= <<= >>= |= &= ^=`; `?:`; `||`; `&&`;
`|`; `^`; `&`; `== !=`; `> >= < <=`; `<< >>`; `+ -`; `* / %`; unary `! ~ - + ++ --` and casts.
`true` is 1, `false` is 0.

- **The conditional operator needs its condition in parentheses:** `(x > 1) ? a : b`.
- Division by zero ends the script with status `Failure`.

**CS-LANG-12** — conditional operator with a parenthesised condition · compiles

```casl
var x = 2;
var y;
y = (x > 1) ? 10 : 20;
Write("y=%g", y);
```

**CS-LANG-13** — conditional operator with a bare condition (negative) · does not compile

```casl
var x = 2;
var y;
y = x > 1 ? 10 : 20;
```

**CS-LANG-22** — division by zero · compiles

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

**CS-LANG-06** — control flow · compiles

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

**CS-LANG-07** — `for` with a declared loop variable · compiles

```casl
var sum = 0;
for (int k = 0; k < 3; k++) {
  sum += k;
}
Write("sum=%d", sum);
```

**CS-LANG-08** — `for` declaration without initializer (negative) · does not compile

```casl
var sum = 0;
for (int k; k < 3; k++) {
  sum += k;
}
```

**CS-LANG-11** — `goto` (negative) · does not compile

```casl
var x = 0;
goto done;
```

## Functions

- `function <datatype> <Name>(<params>) { … }`; the data type is optional. Parameters may only be
  `var`, `double`, `varref` or `string` (or untyped), or a structure; arrays as `name[]`.
- `typeof<…>` takes the data type from a structure of a device or measurement file:
  `typeof<MyDevice::MyStructure> p` as a parameter. `typedef typeof<MyDevice::MyStructure> MyType;`
  gives it a name. The bare path without `typeof<…>` is not a data type.
- A **project function** called from a script is not static: its variables start fresh on
  every call. A function defined in the script keeps them (CS-LANG-27), so the same code
  behaves differently depending on where it is defined.
- Math is part of the language, not a built-in: `sin cos tan asin acos atan sinh cosh tanh exp
  ln log sqrt sqr abs sgn ceil floor fmod pow isnan rnd`. `log` is base 10, `ln`
  natural, `rnd()` takes no argument.
- `min` and `max` take any number of arguments: `min(3, 1, 2)` is 1.

**CS-LANG-09** — script-local function · compiles

```casl
function double Square(var x)
{
  return x * x;
}

Write("sq=%g", Square(3));
```

**CS-LANG-10** — function parameter of type `int` (negative) · does not compile

```casl
function double Twice(int a)
{
  return 2 * a;
}
```

**CS-LANG-16** — math keywords · compiles

```casl
Write("%g %g %g %g %g %g %g", sqrt(16), pow(2, 10), log(1000), ln(10), abs(-3), floor(2.7), fmod(7, 3));
```

**CS-LANG-33** — `min` and `max` · compiles · prints `min=1 max=3`

```casl
Write("min=%g max=%g", min(3, 1, 2), max(3, 1, 2));
```

## Preprocessor and structures

`#define`, `#undef`, `#if`/`#ifdef`/`#ifndef`/`#else`/`#endif`, `#include "file"`,
`#include_once "file"` and `#include_again "file"` are available. `struct Name { members };`
declares a structure type.

- `#if` takes a constant expression such as `MODE == 2`.
- `#include_once` includes a file only the first time; `#include_again` includes it again even
  after `#include_once`. Use `#include_once` for shared helper files.
- A relative include path is resolved against the project directory. A missing file does not
  compile.
- `#define` substitutes text. `#define DEVICE MyDevice` at the top of a script, used as
  `DEVICE.IsOnline()`, lets one script serve projects that name the device differently.

**CS-LANG-18** — `#define` · compiles

```casl
#define LIMIT 3
Write("limit=%d", LIMIT);
```

**CS-LANG-31** — `#if` with a constant expression · compiles

```casl
#define MODE 2
#if MODE == 2
Write("mode two");
#else
Write("other mode");
#endif
```

**CS-LANG-19** — `struct` · compiles

```casl
struct Size {
  var width;
  var height;
};
Size s;
s.width = 1;
s.height = 2;
Write("sum=%g", s.width + s.height);
```

## Devices and signals

- `<Device>.<Signal>` reads a signal's current value; `<Device>.<Builtin>(…)` calls a built-in
  marked `<device>.` in `functions.md`.
- `current_device.<Builtin>(…)` uses the device set with `SetCurrentDevice` or with
  `script_set_config {deviceName}`. **Set it first**: if none is set when the call runs, CANape
  asks the user in a dialog, which blocks an MCP-started script.
- The prefix is the device name in the project (the device tools list it), not the driver name.
- An unknown device name is a compile error; a `<device>.` built-in without a prefix too.
- A signal name that contains dots goes in single quotes: `MyDevice.'Group.Signal'`. A CAN
  signal that a DBC lists in several messages is addressed with its message:
  `MyDevice.'$MyMessage$MySignal'`.
- The examples use `MyDevice`, `MySignal` and `MyParameter`. Replace them with a device, a
  measurement signal and a calibration parameter of the open project.

**CS-DEV-03** — direct signal access through the device · compiles if `MyDevice` has `MySignal`

```casl
var v;
v = MyDevice.MySignal;
Write("MySignal=%g", v);
```

**CS-CAL-01** — read a parameter through the current device · compiles

```casl
var v;
SetCurrentDevice("MyDevice");
current_device.GetParameterPhysValue("MyParameter", v);
Write("value=%g", v);
```

**CS-DEV-02** — device-bound call on an unknown device (negative) · does not compile

```casl
Write("online=%d", NoSuchDeviceXyz.IsOnline());
```

## References to variables and maps

- A `varref` variable stands for a signal or parameter chosen at run time. Set it with
  `SetVarref(r, MyDevice.MySignal)`, by name with `MyDevice.GetVariableByName(r, "MySignal")` or by
  index with `MyDevice.GetVariable(r, i)`.
- `r.invalid` is 0 for a valid reference and -5 for one that was never set. Check it before
  reading: access to an unset reference is a runtime error.
- `r.isscalar`, `r.isarray` and `r.isstring` tell what the reference points to. `xdimension(r)` and
  `ydimension(r)` are the dimensions of a curve or map.
- `GetDatabaseVariableLongName` gives the full name, `GetDatabaseVariableShortName` a shortened one.

**CS-DEV-04** — inspect a variable through a `varref` · compiles · prints the name and the
dimensions of `MyParameter`

```casl
varref r;
string name;
var before;
before = r.invalid;
SetVarref(r, MyDevice.MyParameter);
GetDatabaseVariableLongName(name, r);
Write("before=%g after=%g %s array=%g x=%g y=%g", before, r.invalid, name, r.isarray, xdimension(r), ydimension(r));
```

## Measurement file signals

- `FILE1.MySignal` is a signal of the measurement file with the alias `FILE1` in the
  measurement file list; `calculated.<Name>` is a virtual measurement file signal.
- `FILE1.MySignal.mbuffer[i]` reads the value with index `i`; for a measurement file 0 is the
  first value. `sizeof(FILE1.MySignal)` is the number of values,
  `time(FILE1.MySignal.mbuffer[i])` the time stamp in seconds.
- `FILE1.MySignal.cursor` is the value at the global measurement cursor, `.index` its index.
- `.invalid` is the state of a signal: 0 valid, 1 still being calculated (virtual signals),
  negative an error, e.g. -2 for a function that does not compile or is configured
  incompletely. A script that reads a virtual signal waits while `.invalid` is greater than 0,
  or calls `CalculateSignal(calculated.<Name>, true)` first.
- Writing to `mbuffer` changes a loaded measurement file immediately and cannot be undone: ask
  first (see SKILL.md).

**CS-MDF-01** — read a measurement file signal · compiles and runs if `FILE1` is loaded and has
`MySignal`

```casl
long n;
long i;
double sum = 0;
double avg;

n = sizeof(FILE1.MySignal);
for (i = 0; i < n; i++)
{
  sum = sum + FILE1.MySignal.mbuffer[i];
}
if (n > 0)
{
  avg = sum / n;
  Write("n=%d avg=%g last at %g s", n, avg, time(FILE1.MySignal.mbuffer[n - 1]));
}
```

## What CASL does not have

- **No exception handling:** no `try`, `catch`, `throw` or `finally`. A built-in reports a
  failure through its return value and `GetLastError()`; an unchecked call that failed lets the
  script carry on. `cancel;` is the only way to abort.
- **No modules or namespaces.** `#include` inserts text; every included name is simply there.
- **No classes.** `struct` is the only aggregate; `<Device>.<Builtin>(…)` is device scoping, not
  a method of your own.
- **No boolean type:** `true` and `false` are the numbers 1 and 0.
- **No entry point and no arguments vector.** A script gets input from `#define`s, included
  files, the project and `GetArgCnt` / `GetArg`; its results are the Write window, files,
  `return` and `SetScriptResult`.
