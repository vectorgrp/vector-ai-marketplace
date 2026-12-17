# CASL examples for vMeasure

Every CASL snippet the `casl-vmeasure` skill shows, with what `script_check` answers and what a
run writes. `SKILL.md` and `language.md` quote snippets from here verbatim and by id. Every
built-in used here is listed in `functions.md`.

## How to run an example

- **Where**: open or create a scratch project in a temporary folder and write every `.cns` file
  next to it. Do not run examples in a customer project.
- **Compile**: `script_check {"code": <snippet>}` and compare `compiled` with the expected value.
  A project must be open ("No project is open." otherwise). Diagnostics are also written to the
  Write window as errors.
- **Run** (examples marked *run: yes*): write the snippet to a `.cns` file next to the project,
  `script_create {filePath}`, mark the log with `writewindow_read {sinceNumber: 0, maxCount: 1}`
  and note `lastNumber` (0 if the log is empty), `script_start {scriptName}`, poll `script_state`
  until `isRunning` is false, read `writewindow_read {sinceNumber: <lastNumber>}` (newest first),
  then `script_delete` and remove the file. The script name is the file name with its extension.
  No measurement may be running unless the example says so.
- **Compile only**: never start these. They open a dialog, close the application, write to disk
  or leave configuration behind.
- **Device examples** (VM-DEV-01, VM-DEV-03, VM-DEV-04) use the placeholders `MyDevice` and
  `MySignal`. Replace them with a device and a signal of the open project (the `device_*` tools
  list them). With a name the project does not have, the snippet answers `compiled=false`.
- **Runtime-error lines** may be missing from the Write window in vMeasure (see `errors.md`).
  Judge each call by its return value and `GetLastError()`.

Expected Write-window text is matched per line with *contains*: every entry carries a
`[n=…, t=…]` prefix from `writewindow_read`. `<TAB>` stands for a tab character.

## Summary

| id | topic | `compiled` | run |
|---|---|---|---|
| VM-LANG-01 | declarations and `Write` | true | yes |
| VM-LANG-02 | keywords and built-in names are case-insensitive | true | yes |
| VM-LANG-03 | variable names are case-sensitive | **false** | no |
| VM-LANG-04 | one-dimensional arrays, initializer, `xsizeof` | true | yes |
| VM-LANG-05 | two-dimensional arrays | true | yes |
| VM-LANG-06 | `if` / `while` / `do` / `switch` / `continue` / `break` | true | yes |
| VM-LANG-07 | `for` with a declared loop variable | true | yes |
| VM-LANG-08 | `for` declaration without initializer | **false** | no |
| VM-LANG-09 | script-local function | true | yes |
| VM-LANG-10 | function parameter of type `int` | **false** | no |
| VM-LANG-11 | `goto` | **false** | no |
| VM-LANG-12 | conditional operator, parenthesised condition | true | yes |
| VM-LANG-13 | conditional operator, bare condition | **false** | no |
| VM-LANG-14 | syntax error | **false** | no |
| VM-LANG-16 | math keywords | true | yes |
| VM-LANG-17 | escapes and adjacent literals | true | yes |
| VM-LANG-18 | `#define` | true | yes |
| VM-LANG-19 | `struct` | true | yes |
| VM-LANG-20 | `return` value becomes `exitCode` | true | yes |
| VM-LANG-21 | `cancel` | true | yes |
| VM-LANG-22 | division by zero | true | yes |
| VM-LANG-23 | non-constant declaration initializer | true, with a diagnostic | no |
| VM-LANG-24 | computed value assigned after the declaration | true | yes |
| VM-LANG-25 | `var` and `long` for integers | true | yes |
| VM-LANG-26 | `int` is 16 bit | true | yes |
| VM-LANG-27 | locals are static by default | true | yes |
| VM-LANG-28 | backslashes in paths | true | yes |
| VM-LANG-29 | `local` declaration with an initializer | true | no |
| VM-OUT-01 | `Writef` buffers until a line break | true | yes |
| VM-OUT-02 | `Print` | true | compile only |
| VM-STR-01 | `StrCat`, `StrLen`, `StrFind` | true | yes |
| VM-STR-02 | `SPrint` | true | yes |
| VM-STR-03 | `StrCmp` return values | true | yes |
| VM-STR-04 | `StrTokenize` loop | true | yes |
| VM-STR-05 | `StrCpy`, `StrReplace` | true | yes |
| VM-STR-06 | dynamic string array | true | yes |
| VM-SCR-01 | `SetScriptResult` | true | yes |
| VM-SCR-02 | `Sleep` | true | yes |
| VM-SCR-03 | `GetArgCnt` / `GetArg` | true | compile only |
| VM-SYS-01 | `SystemTime`, `GetSystemDate` | true | yes |
| VM-FIL-01 | `FileExists` return value | true | yes |
| VM-FIL-02 | write a text file | true | compile only |
| VM-INI-01 | in-memory INI handle | true | yes |
| VM-CTRL-01 | runtime gate outside a measurement, `GetLastError` | true | yes |
| VM-APP-01 | `Exit` | true | compile only |
| VM-DEV-01 | device-bound call | true (device present) | compile only |
| VM-DEV-02 | device-bound call on an unknown device | **false** | no |
| VM-DEV-03 | direct signal access | true (device present) | compile only |
| VM-DEV-04 | call through `current_device` | true | compile only |

---

## Language

### VM-LANG-01 — declarations and `Write`

- `compiled`: true · run: yes
- Expected output: `i=3 d=2.5 s=abc` · status `FinishedReturn`, no `exitCode` (the script
  returns nothing)

```casl
int i = 3;
double d = 2.5;
string s = "abc";
Write("i=%d d=%g s=%s", i, d, s);
```

### VM-LANG-02 — keywords and built-in names are case-insensitive

- `compiled`: true · run: yes
- Expected output: `upper ok`

```casl
VAR x;
x = 1;
IF (x == 1) {
  write("upper ok");
}
```

### VM-LANG-03 — variable names are case-sensitive (negative)

- `compiled`: **false**: `count` is not the declared `Count`
- Precondition: no device database in the open project has a signal named `count`; otherwise
  the name resolves to that signal.

```casl
var Count;
count = 1;
```

### VM-LANG-04 — one-dimensional arrays

- `compiled`: true · run: yes
- Expected output: `n=5 last=16 sum=6`
- `xsizeof` is the column count.

```casl
var a[5];
var b[3] = {1, 2, 3};
int i;
for (i = 0; i < 5; i++) {
  a[i] = i * i;
}
Write("n=%d last=%g sum=%g", xsizeof(a), a[4], b[0] + b[1] + b[2]);
```

### VM-LANG-05 — two-dimensional arrays

- `compiled`: true · run: yes
- Expected output: `rows=2 cols=3 m12=5`
- `name[rows][columns]`; `ysizeof` is the row count, `xsizeof` the column count.

```casl
var m[2][3];
m[1][2] = 5;
Write("rows=%d cols=%d m12=%g", ysizeof(m), xsizeof(m), m[1][2]);
```

### VM-LANG-06 — control flow

- `compiled`: true · run: yes
- Expected output, two lines: `three`, then `evens=30 n=3`
- `case` labels are constant expressions.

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

### VM-LANG-07 — `for` with a declared loop variable

- `compiled`: true · run: yes
- Expected output: `sum=3`
- The loop variable is scoped to the loop.

```casl
var sum = 0;
for (int k = 0; k < 3; k++) {
  sum += k;
}
Write("sum=%d", sum);
```

### VM-LANG-08 — `for` declaration without initializer (negative)

- `compiled`: **false**: "Explicit initialization is required for variables declared in a for
  loop's initialization clause"

```casl
var sum = 0;
for (int k; k < 3; k++) {
  sum += k;
}
```

### VM-LANG-09 — script-local function

- `compiled`: true · run: yes
- Expected output: `sq=9`

```casl
function double Square(var x)
{
  return x * x;
}

Write("sq=%g", Square(3));
```

### VM-LANG-10 — function parameter of type `int` (negative)

- `compiled`: **false**: "Unsupported Data-type for Function header argument. Use 'var',
  'double', 'varref' or 'string'"

```casl
function double Twice(int a)
{
  return 2 * a;
}
```

### VM-LANG-11 — `goto` (negative)

- `compiled`: **false**: `goto` and labels are not supported

```casl
var x = 0;
goto done;
```

### VM-LANG-12 — conditional operator with a parenthesised condition

- `compiled`: true · run: yes
- Expected output: `y=10`

```casl
var x = 2;
var y;
y = (x > 1) ? 10 : 20;
Write("y=%g", y);
```

### VM-LANG-13 — conditional operator with a bare condition (negative)

- `compiled`: **false**: the conditional operator needs its condition in parentheses

```casl
var x = 2;
var y;
y = x > 1 ? 10 : 20;
```

### VM-LANG-14 — syntax error (negative)

- `compiled`: **false**, with at least two diagnostics (location and reason)

```casl
int broken = ;
```

### VM-LANG-16 — math keywords

- `compiled`: true · run: yes
- Expected output: `4 1024 3 2.30259 3 2 1`
- `log` is base 10, `ln` natural; `pow`, not `powf`.

```casl
Write("%g %g %g %g %g %g %g", sqrt(16), pow(2, 10), log(1000), ln(10), abs(-3), floor(2.7), fmod(7, 3));
```

### VM-LANG-17 — escapes and adjacent literals

- `compiled`: true · run: yes
- Expected output: `tab[<TAB>] quote["] joined`

```casl
Write("tab[\t] quote[\"] "
      "joined");
```

### VM-LANG-18 — `#define`

- `compiled`: true · run: yes
- Expected output: `limit=3`

```casl
#define LIMIT 3
Write("limit=%d", LIMIT);
```

### VM-LANG-19 — `struct`

- `compiled`: true · run: yes
- Expected output: `sum=3`
- A declared structure name is used as a type name.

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

### VM-LANG-20 — `return` value becomes `exitCode`

- `compiled`: true · run: yes
- Expected output: `done` · `script_state`: status `FinishedReturn`, `exitCode` 7

```casl
Write("done");
return 7;
```

### VM-LANG-21 — `cancel`

- `compiled`: true · run: yes
- Expected output: `before` only · status `FinishedCancel`, `exitCode` 0 (only a natural end
  without `return` leaves no `exitCode`)

```casl
Write("before");
cancel;
Write("after");
```

### VM-LANG-22 — division by zero

- `compiled`: true · run: yes
- Expected output: `before`, then possibly a division-by-zero error line (see `errors.md`), no
  `after` · status `Failure` with a very large `exitCode` (about 3.4e+38)

```casl
var z = 0;
var r;
Write("before");
r = 1 / z;
Write("after");
```

### VM-LANG-23 — non-constant declaration initializer (diagnostic)

- `compiled`: true, with a diagnostic that the expression is not constant · run: no
- When run, it writes `b=0`: the variable holds 0, not the computed value.
- Rule: a declaration initializer must be a constant; assign computed values in a separate
  statement (VM-LANG-24).

```casl
var a = 2;
var b = a * 3;
Write("b=%g", b);
```

### VM-LANG-24 — computed value assigned after the declaration

- `compiled`: true · run: yes
- Expected output: `b=6`

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

### VM-LANG-25 — `var` and `long` for integers

- `compiled`: true · run: yes
- Expected output: `long=100000 var=100000`

```casl
long big;
var v;
big = 100000;
v = 100000;
Write("long=%d var=%g", big, v);
```

### VM-LANG-26 — `int` is 16 bit

- `compiled`: true · run: yes
- Expected output: `small=-25536`: 40000 wraps in a signed 16-bit `int`.

```casl
int small;
small = 40000;
Write("small=%d", small);
```

### VM-LANG-27 — locals are static by default

- `compiled`: true · run: yes
- Expected output: `static=2 local=1`
- Without a storage class a variable is static: its initializer is applied once. A `local`
  variable is fresh on every call, but its initializer is not stored, so declare it, then
  assign (VM-LANG-29).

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

### VM-LANG-28 — backslashes in paths

- `compiled`: true · run: yes
- Expected output: `C:/Temp/a.txt|C:\Temp\a.txt|C:\ata\.txt`
- An unknown escape yields one backslash and drops the next character, so `"C:\Data\a.txt"`
  loses `D` and `a`.

```casl
Write("%s|%s|%s", "C:/Temp/a.txt", "C:\\Temp\\a.txt", "C:\Data\a.txt");
```

### VM-LANG-29 — `local` declaration with an initializer (pitfall)

- `compiled`: true · run: no: the result is uninitialized memory, not 1
- `local var n = 0;` does not set `n`.

```casl
function double CountLocalBroken()
{
  local var n = 0;
  n = n + 1;
  return n;
}

Write("broken=%g", CountLocalBroken());
```

---

## Built-ins

### VM-OUT-01 — `Writef` buffers until a line break (Program Functions / Output)

- `compiled`: true · run: yes
- Expected output, two lines: `ab`, then `cd`
- `Writef` keeps text after the last `\n` in a buffer; `Write` flushes that buffer first.

```casl
Writef("a");
Writef("b\n");
Writef("c");
Write("d");
```

### VM-OUT-02 — `Print` (Program Functions / Output)

- `compiled`: true · **compile only**: outside a measurement `Print` opens a modal dialog, which
  blocks every later MCP call.

```casl
Print("this opens a dialog outside a measurement");
```

### VM-STR-01 — `StrCat`, `StrLen`, `StrFind` (String Functions)

- `compiled`: true · run: yes
- Expected output: `abcdef len=6 pos=3 miss=-1`
- `StrFind` is zero-based and returns -1 when the text is absent.

```casl
string s = "abc";
StrCat(s, "def");
Write("%s len=%d pos=%d miss=%d", s, StrLen(s), StrFind(s, "def"), StrFind(s, "xyz"));
```

### VM-STR-02 — `SPrint` (String Functions)

- `compiled`: true · run: yes
- Expected output: `007|3.14|ff`

```casl
string out;
SPrint(out, "%03d|%.2f|%x", 7, 3.14159, 255);
Write("%s", out);
```

### VM-STR-03 — `StrCmp` return values (String Functions)

- `compiled`: true · run: yes
- Expected output: `eq=0 lt=-1 gt=-2 nocase=0`
- 0 equal, -1 less, **-2** greater (1 means error); the 4th argument is `caseSensitive`.

```casl
Write("eq=%d lt=%d gt=%d nocase=%d", StrCmp("a", "a"), StrCmp("a", "b"), StrCmp("b", "a"), StrCmp("ABC", "abc", -1, 0));
```

### VM-STR-04 — `StrTokenize` loop (String Functions)

- `compiled`: true · run: yes
- Expected output, three lines: `a`, `b`, `c`
- The position becomes -1 after the last token.

```casl
string tok;
var pos = 0;
StrTokenize(tok, "a,b,c", ",", pos);
while (pos >= 0) {
  Write("%s", tok);
  StrTokenize(tok, "a,b,c", ",", pos);
}
```

### VM-STR-05 — `StrCpy`, `StrReplace` (String Functions)

- `compiled`: true · run: yes
- Expected output: `part=vMe full=vMeasure 11`

```casl
string part;
string full = "vMeasure 10";
StrCpy(part, full, 3);
StrReplace(full, "10", "11");
Write("part=%s full=%s", part, full);
```

### VM-STR-06 — dynamic string array (String Functions)

- `compiled`: true · run: yes
- Expected output: `x, y`
- `string name[]` declares a dynamic array; `StringArrayAppend` needs a dynamic local string
  array.

```casl
string names[];
string joined;
StringArrayAppend(names, "x");
StringArrayAppend(names, "y");
StringArrayToString(joined, names, ", ");
Write("%s", joined);
```

### VM-SCR-01 — `SetScriptResult` (Script Functions)

- `compiled`: true · run: yes
- Expected output: none · `script_state`: `result` = `ok 3`
- `script_check` compiles snippets as scripts, so script-only built-ins are accepted.

```casl
SetScriptResult("ok %d", 3);
```

### VM-SCR-02 — `Sleep` (Script Functions)

- `compiled`: true · run: yes
- Expected output, two lines: `a`, `b` · status may read `Sleeping` while polling, ends
  `FinishedReturn`
- `Sleep` yields to the scheduler, so the main thread is not blocked.

```casl
Write("a");
Sleep(200);
Write("b");
```

### VM-SCR-03 — `GetArgCnt` / `GetArg` (Script Functions)

- `compiled`: true · **compile only**: the `commandLine` given to `script_start` stays set on
  the script and is saved with the project.
- The computed value is assigned in a statement, not in the declaration (VM-LANG-23).

```casl
string arg;
var n;
n = GetArgCnt();
if (n > 0) {
  GetArg(0, arg);
  Write("first argument: %s", arg);
}
```

### VM-SYS-01 — `SystemTime`, `GetSystemDate` (System and Time functions)

- `compiled`: true · run: yes
- Expected output: one line matching `^year=20\d\d same=1$`
- `SystemTime` takes a strftime-style format.

```casl
string stamp;
string yearText;
var day;
var month;
var year;
SystemTime(stamp, "%Y");
GetSystemDate(day, month, year);
SPrint(yearText, "%d", year);
Write("year=%s same=%d", stamp, StrCmp(stamp, yearText) == 0);
```

### VM-FIL-01 — `FileExists` return value (File functions)

- `compiled`: true · run: yes
- Expected output: `missing=1`
- `FileExists` returns **0 when the file exists** and 1 when it does not.

```casl
Write("missing=%d", FileExists("C:/casl-check-no-such-dir/x.txt"));
```

### VM-FIL-02 — write a text file (File functions)

- `compiled`: true · **compile only**: writes to disk
- `OpenFile` modes are `r`, `w`, `a`; on failure it sets the last error, so check
  `GetLastError()` before writing.

```casl
var fh;
fh = OpenFile("C:/Temp/casl-check.txt", "w");
if (GetLastError() == 0) {
  FPrint(fh, "value=%d\n", 42);
  CloseFile(fh);
}
```

### VM-INI-01 — in-memory INI handle (File Functions (INI))

- `compiled`: true · run: yes
- Expected output: `ini=42`
- `IniFileCreate` without a file name creates an empty in-memory INI.

```casl
var h;
h = IniFileCreate();
IniFileWriteNumericValue(h, "answer", "probe", 42);
Write("ini=%g", IniFileGetNumericValue(h, "answer", "probe", 0));
IniFileClose(h);
```

### VM-CTRL-01 — runtime gate outside a measurement, `GetLastError` (Program Functions / Control)

- `compiled`: true · run: yes, with no measurement running
- `IsAudioCommentRecording` is allowed only during a measurement. Outside one it returns its
  error value (-1) and sets the last error to -9; `err` shows -9. A runtime-error line naming the
  built-in may or may not appear (see `errors.md`).
- Runtime gates are checked when the built-in runs, not by `script_check`. The last error is
  cleared before every built-in call, so read it right after the call.

```casl
var r;
var err;
r = IsAudioCommentRecording();
err = GetLastError();
Write("r=%d err=%d", r, err);
```

### VM-APP-01 — `Exit` (Program Functions)

- `compiled`: true · **compile only**: `Exit` closes the application.

```casl
Exit(0);
```

### VM-DEV-01 — device-bound call (Device Functions)

- `compiled`: true when the project has a device `MyDevice` · **compile only**
- `IsOnline` is marked `<device>.` in `functions.md`, so it is called as `MyDevice.IsOnline()`.

```casl
Write("online=%d", MyDevice.IsOnline());
```

### VM-DEV-02 — device-bound call on an unknown device (negative)

- `compiled`: **false**: "Unknown Module"

```casl
Write("online=%d", NoSuchDeviceXyz.IsOnline());
```

### VM-DEV-03 — direct signal access through the device

- `compiled`: true when the project has a device `MyDevice` with a signal `MySignal` ·
  **compile only**
- `<device>.<signal>` reads the signal's current value.

```casl
var v;
v = MyDevice.MySignal;
Write("MySignal=%g", v);
```

### VM-DEV-04 — call through `current_device` (Script Functions, Device Functions)

- `compiled`: true, also without such a device: `current_device` is resolved at run time ·
  **compile only**; at run time it needs the device `MyDevice`
- `SetCurrentDevice` returns -1 for an unknown device. If a script reaches a `current_device.`
  call with no current device set, vMeasure asks the user to pick one in a dialog, so set it
  first.
- A `<device>.` built-in without any prefix does not compile ("expects device prefix").

```casl
SetCurrentDevice("MyDevice");
Write("online=%d", current_device.IsOnline());
```
