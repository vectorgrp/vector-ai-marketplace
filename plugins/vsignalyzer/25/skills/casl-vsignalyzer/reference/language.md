# CASL language essentials

What an agent needs to write CASL that compiles and does what it says. Each rule has an example
with its expected compile result (`script_check` field `compiled`). Only built-ins from
[functions.md](functions.md) are used.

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

**VS-LANG-10** · declarations and `Write` · compiles

```casl
int i = 3;
double d = 2.5;
string s = "abc";
Write("i=%d d=%g s=%s", i, d, s);
```

**VS-LANG-11** · `return` value becomes `exitCode` · compiles

```casl
Write("done");
return 7;
```

**VS-LANG-12** · `cancel` ends the script, `after` is not written · compiles

```casl
Write("before");
cancel;
Write("after");
```

## Names and case

- **Keywords and built-in names are case-insensitive** (`if`, `IF`; `Write`, `write`).
- **Variable names are case-sensitive.** `Count` and `count` are different; an undeclared name may
  resolve to a signal of that name.

**VS-LANG-13** · keywords and built-in names are case-insensitive · compiles

```casl
VAR x;
x = 1;
IF (x == 1) {
  write("upper ok");
}
```

**VS-LANG-14** · variable names are case-sensitive · does not compile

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

A string buffer can also be a `char` array, initialized from a literal.

- Use `var` for numbers and `long` for integers that may exceed 32767: `int` wraps silently
  (40000 becomes -25536).
- **A declaration initializer must be a constant.** Assign computed values in a separate
  statement. A non-constant initializer still compiles, with a diagnostic, and the variable
  holds 0 instead of the computed value.
- **Variables are static by default.** The initializer is applied once, not each time the
  declaration is reached; inside a function the value survives between calls. For a fresh value
  on every call declare `local var n;` and **assign** it: `local var n = 0;` compiles but leaves
  `n` uninitialized. `static` and `global` are the other storage classes. A new start of the same
  script begins from the initializers again.

**VS-LANG-15** · computed value assigned after the declaration · compiles

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

**VS-LANG-16** · non-constant declaration initializer · compiles with a diagnostic, `b` is 0

```casl
var a = 2;
var b = a * 3;
Write("b=%g", b);
```

**VS-LANG-17** · `var` and `long` for integers · compiles

```casl
long big;
var v;
big = 100000;
v = 100000;
Write("long=%d var=%g", big, v);
```

**VS-LANG-18** · `int` is 16 bit, 40000 wraps to -25536 · compiles

```casl
int small;
small = 40000;
Write("small=%d", small);
```

**VS-LANG-19** · variables are static by default, `local` plus assignment gives a fresh value · compiles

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

**VS-LANG-20** · `local` declaration with an initializer leaves the value unset (pitfall) · compiles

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
- `string names[];` declares a dynamic string array for `StringArrayAppend` and related built-ins.

**VS-LANG-21** · one-dimensional arrays · compiles

```casl
var a[5];
var b[3] = {1, 2, 3};
int i;
for (i = 0; i < 5; i++) {
  a[i] = i * i;
}
Write("n=%d last=%g sum=%g", xsizeof(a), a[4], b[0] + b[1] + b[2]);
```

**VS-LANG-22** · two-dimensional arrays · compiles

```casl
var m[2][3];
m[1][2] = 5;
Write("rows=%d cols=%d m12=%g", ysizeof(m), xsizeof(m), m[1][2]);
```

## Strings

- A `string` variable or a `char` array is passed wherever a signature says `BUFFER` (output) or
  `STRING`. `BUFFER` and `VALREF` arguments need variables, not literals.
- Build strings with `StrCat`, `SPrint`, `StrCpy`, `StrReplace`; compare with `StrCmp`, which
  returns 0 for equal, -1 for less and **-2** for greater (1 means error).
- Format strings (`Write`, `Writef`, `SPrint`, `FPrint`, `SetScriptResult`) take
  `%d %i %u %x %X %o %c %f %e %g %s` with flags, width and precision; `%%` is a literal percent.
- **Escapes are only `\n`, `\r`, `\t`, `\"`.** Any other backslash sequence becomes one backslash
  and drops the next character. Write paths with `/` or `\\`.
- A literal holds at most 1024 characters; adjacent literals are joined into one.

**VS-LANG-23** · `StrCat`, `StrLen`, `StrFind` · compiles

```casl
string s = "abc";
StrCat(s, "def");
Write("%s len=%d pos=%d miss=%d", s, StrLen(s), StrFind(s, "def"), StrFind(s, "xyz"));
```

**VS-LANG-24** · `SPrint` · compiles

```casl
string out;
SPrint(out, "%03d|%.2f|%x", 7, 3.14159, 255);
Write("%s", out);
```

**VS-LANG-25** · escapes and adjacent literals · compiles

```casl
Write("tab[\t] quote[\"] "
      "joined");
```

**VS-LANG-26** · backslashes in paths: the third path loses characters · compiles

```casl
Write("%s|%s|%s", "C:/Temp/a.txt", "C:\\Temp\\a.txt", "C:\Data\a.txt");
```

More string examples (`StrCmp`, `StrTokenize`, `StrMatch`): [examples.md](examples.md).

## Operators

C precedence, loosest first: assignments `= += -= *= /= %= <<= >>= |= &= ^=`; `?:`; `||`; `&&`;
`|`; `^`; `&`; `== !=`; `> >= < <=`; `<< >>`; `+ -`; `* / %`; unary `! ~ - + ++ --` and casts.
`true` is 1, `false` is 0.

- **The conditional operator needs its condition in parentheses:** `(x > 1) ? a : b`.
- Division by zero ends the script with status `Failure`.

**VS-LANG-27** · conditional operator with a parenthesized condition · compiles

```casl
var x = 2;
var y;
y = (x > 1) ? 10 : 20;
Write("y=%g", y);
```

**VS-LANG-28** · conditional operator with a bare condition · does not compile

```casl
var x = 2;
var y;
y = x > 1 ? 10 : 20;
```

**VS-LANG-29** · division by zero: `before` is written, then the script ends with `Failure` · compiles

```casl
var z = 0;
var r;
Write("before");
r = 1 / z;
Write("after");
```

## Control flow

`if`/`else`, `while`, `do ... while`, `for`, `switch` with constant `case` labels and `default`,
`break`, `continue`, `return`, `cancel`. Cases without `break` fall through. A `for` may declare
its loop variable, which then needs an initializer. **`goto` and labels do not compile.**

**VS-LANG-30** · control flow · compiles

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

**VS-LANG-31** · `for` with a declared loop variable · compiles

```casl
var sum = 0;
for (int k = 0; k < 3; k++) {
  sum += k;
}
Write("sum=%d", sum);
```

**VS-LANG-32** · `for` declaration without initializer · does not compile

```casl
var sum = 0;
for (int k; k < 3; k++) {
  sum += k;
}
```

**VS-LANG-33** · `goto` · does not compile

```casl
var x = 0;
goto done;
```

## Functions

- `function <datatype> <Name>(<params>) { ... }`; the data type is optional. Parameters may only be `var`,
  `double`, `varref` or `string` (or untyped); arrays as `name[]`.
- Built-in math is part of the language:
  `sin cos tan asin acos atan sinh cosh tanh exp ln log sqrt sqr abs sgn ceil floor fmod pow rnd`.
  `log` is base 10, `ln` natural, `pow` (not `powf`),
  `rnd()` takes no argument.

**VS-LANG-34** · script-local function · compiles

```casl
function double Square(var x)
{
  return x * x;
}

Write("sq=%g", Square(3));
```

**VS-LANG-35** · function parameter of type `int` · does not compile

```casl
function double Twice(int a)
{
  return 2 * a;
}
```

**VS-LANG-36** · math keywords · compiles

```casl
Write("%g %g %g %g %g %g %g", sqrt(16), pow(2, 10), log(1000), ln(10), abs(-3), floor(2.7), fmod(7, 3));
```

## Preprocessor and structures

`#define`, `#undef`, `#ifdef`/`#ifndef`/`#else`/`#endif` and `#include "file"` are available.
`struct Name { members };` declares a structure type.

**VS-LANG-37** · `#define` · compiles

```casl
#define LIMIT 3
Write("limit=%d", LIMIT);
```

**VS-LANG-38** · `struct` · compiles

```casl
struct Range {
  var lo;
  var hi;
};
Range r;
r.lo = 1;
r.hi = 2;
Write("sum=%g", r.lo + r.hi);
```

## Prefixed calls

- `<prefix>.<Builtin>(...)` calls a built-in marked `<device>.` in [functions.md](functions.md).
  In vSignalyzer the prefix is typically the name of a loaded measurement file, as given in
  `measurement_file_open` (`measurementFileName`) and listed by `measurement_file_list`.
- The prefix is resolved when the script is compiled. An unknown prefix is a compile error; a
  `<device>.` built-in without a prefix too.

**VS-LANG-39** · prefixed call on a name that is not loaded · does not compile

```casl
var h;
h = SignalValueIteratorOpen(0);
nosuchfile.SignalValueIteratorAddByName(h, "EngineSpeed");
```

With a loaded file the same call compiles: VS-MDF-03 in [examples.md](examples.md).
