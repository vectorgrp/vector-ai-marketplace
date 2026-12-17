# CASL examples for CANape

Every CASL snippet this skill shows, with what the compiler and a run are expected to say.
`SKILL.md` and `language.md` quote snippets from here by id.

## How to try an example

- **Where.** Use a project in a scratch folder such as `C:/Temp/casl-examples/`, and write
  every `.cns` file next to it. Do not try examples in a production project.
- **Compile.** `script_check {"code": <snippet>}` and compare `compiled` with the expected
  value. A project must be open.
- **Run** (only examples marked *run*). Write the snippet to a `.cns` file, `script_create
  {filePath}`, mark the log with `writewindow_read {sinceNumber: 0, maxCount: 1}` and note
  `lastNumber`, `script_start {scriptName}`, poll `script_state` until `isRunning` is false,
  read `writewindow_read {sinceNumber: <lastNumber>}` (newest first), then `script_delete` and
  delete the file. The script name is the file name with its extension. No measurement runs
  unless the example says so.
- **Compile only.** Never start these: they open a dialog, close CANape, write to disk or
  leave settings behind.
- **Device examples** use `MyDevice` with the measurement signal `MySignal` and the calibration
  parameter `MyParameter`. Replace them with names from the open project; without such a
  device they do not compile.
- **Runtime-error lines** appear only if the project shows CASL runtime errors (see
  `errors.md`).

Expected Write-window text is matched per line with *contains*: every entry carries a
`[n=…, t=…]` prefix from `writewindow_read`, and runtime errors carry a link prefix.
`<TAB>` stands for a tab character.

## Summary

| id | topic | `compiled` | mode |
|---|---|---|---|
| CS-LANG-01 | declarations and `Write` | true | run |
| CS-LANG-02 | keywords and built-in names are case-insensitive | true | run |
| CS-LANG-03 | variable names are case-sensitive | **false** | — |
| CS-LANG-04 | one-dimensional arrays, initializer, `xsizeof` | true | run |
| CS-LANG-05 | two-dimensional arrays | true | run |
| CS-LANG-06 | `if` / `while` / `do` / `switch` / `continue` / `break` | true | run |
| CS-LANG-07 | `for` with a declared loop variable | true | run |
| CS-LANG-08 | `for` declaration without initializer | **false** | — |
| CS-LANG-09 | script-local function | true | run |
| CS-LANG-10 | function parameter of type `int` | **false** | — |
| CS-LANG-11 | `goto` | **false** | — |
| CS-LANG-12 | conditional operator, parenthesised condition | true | run |
| CS-LANG-13 | conditional operator, bare condition | **false** | — |
| CS-LANG-14 | syntax error | **false** | — |
| CS-LANG-16 | math keywords | true | run |
| CS-LANG-17 | escapes and adjacent literals | true | run |
| CS-LANG-18 | `#define` | true | run |
| CS-LANG-19 | `struct` | true | run |
| CS-LANG-20 | `return` value becomes `exitCode` | true | run |
| CS-LANG-21 | `cancel` | true | run |
| CS-LANG-22 | division by zero | true | run |
| CS-LANG-23 | computed declaration initializer | true | run |
| CS-LANG-24 | computed value assigned after the declaration | true | run |
| CS-LANG-25 | `var` and `long` for integers | true | run |
| CS-LANG-26 | `int` is 16 bit | true | run |
| CS-LANG-27 | variables are static by default | true | run |
| CS-LANG-28 | backslashes in paths | true | run |
| CS-LANG-29 | `local` declaration with an initializer | true | run |
| CS-LANG-30 | character literal | **false** | — |
| CS-LANG-31 | `#if` with a constant expression | true | run |
| CS-LANG-32 | width, precision, padding and hex in format strings | true | run |
| CS-LANG-33 | `min` and `max` | true | run |
| CS-OUT-01 | `Writef` buffers until a line break | true | run |
| CS-OUT-02 | `Print` | true | compile only |
| CS-STR-01 | `StrCat`, `StrLen`, `StrFind` | true | run |
| CS-STR-02 | `SPrint` | true | run |
| CS-STR-03 | `StrCmp` return values | true | run |
| CS-STR-04 | `StrTokenize` loop | true | run |
| CS-STR-05 | `StrCpy`, `StrReplace` | true | run |
| CS-STR-06 | dynamic string array | true | run |
| CS-STR-07 | assigning a literal to a string variable | **false** | — |
| CS-STR-08 | `StrFind` with a literal as first argument | true | run |
| CS-SCR-01 | `SetScriptResult` | true | run |
| CS-SCR-02 | `Sleep` | true | run |
| CS-SCR-03 | `GetArgCnt` / `GetArg` | true | compile only |
| CS-SYS-01 | `SystemTime`, `GetSystemDate` | true | run |
| CS-SYS-02 | `CreateUUID`, `UUIDtoString` with arrays | true | run |
| CS-SYS-03 | `GetCanapeProperty` | true | run |
| CS-FIL-01 | `FileExists` return value | true | run |
| CS-FIL-02 | write a text file | true | compile only |
| CS-INI-01 | in-memory INI handle | true | run |
| CS-CTRL-01 | built-in refused outside a measurement, `GetLastError` | true | run |
| CS-APP-01 | `Exit` | true | compile only |
| CS-DEV-01 | device-bound call | true with `MyDevice` | run |
| CS-DEV-02 | device-bound call on an unknown device | **false** | — |
| CS-DEV-03 | direct signal access | true with `MyDevice` | run |
| CS-DEV-04 | inspect a variable through a `varref` | true with `MyDevice` | run |
| CS-CAL-01 | read a parameter through `current_device` | true | run with `MyDevice` |
| CS-MDF-01 | read a measurement file signal | true with `FILE1` | run with `FILE1.MySignal` |
| CS-MDF-02 | read a signal with an iterator and close it | true with `FILE1` | run with `FILE1.MySignal` |
| CS-PF-01 | project function: rising-edge event, `[CalibrationParameter]` | true | project function |
| CS-PF-02 | project function: trapezoidal integral, `[PortUnit]` | true | project function |
| CS-PF-03 | project function: `prefunction` / `postfunction` | true | project function |
| CS-PF-04 | project function: `validate`, `//!` parameters, untyped function | true as project function | project function |
| CS-PF-05 | project function: file opened in `prefunction`, closed in `postfunction` | true | project function |
| CS-PF-06 | Data Mining script after the analysis: list all hits | true | run after a Data Mining analysis |

---

## Language

### CS-LANG-01 — declarations and `Write`

- `compiled`: true · run
- Output: `i=3 d=2.5 s=abc` · status `FinishedReturn`, no `exitCode`

```casl
int i = 3;
double d = 2.5;
string s = "abc";
Write("i=%d d=%g s=%s", i, d, s);
```

### CS-LANG-02 — keywords and built-in names are case-insensitive

- `compiled`: true · run
- Output: `upper ok`

```casl
VAR x;
x = 1;
IF (x == 1) {
  write("upper ok");
}
```

### CS-LANG-03 — variable names are case-sensitive (negative)

- `compiled`: **false** — `count` is not the declared `Count`. If a device database of the
  project has a signal named `count`, the name resolves to that signal instead.

```casl
var Count;
count = 1;
```

### CS-LANG-04 — one-dimensional arrays

- `compiled`: true · run
- Output: `n=5 last=16 sum=6`

```casl
var a[5];
var b[3] = {1, 2, 3};
int i;
for (i = 0; i < 5; i++) {
  a[i] = i * i;
}
Write("n=%d last=%g sum=%g", xsizeof(a), a[4], b[0] + b[1] + b[2]);
```

### CS-LANG-05 — two-dimensional arrays

- `compiled`: true · run
- Output: `rows=2 cols=3 m12=5` — `ysizeof` is the row count, `xsizeof` the column count

```casl
var m[2][3];
m[1][2] = 5;
Write("rows=%d cols=%d m12=%g", ysizeof(m), xsizeof(m), m[1][2]);
```

### CS-LANG-06 — control flow

- `compiled`: true · run
- Output, two lines: `three`, then `evens=30 n=3`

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

### CS-LANG-07 — `for` with a declared loop variable

- `compiled`: true · run
- Output: `sum=3` — the loop variable is scoped to the loop

```casl
var sum = 0;
for (int k = 0; k < 3; k++) {
  sum += k;
}
Write("sum=%d", sum);
```

### CS-LANG-08 — `for` declaration without initializer (negative)

- `compiled`: **false** — "Explicit initialization is required for variables declared in a for
  loop's initialization clause"

```casl
var sum = 0;
for (int k; k < 3; k++) {
  sum += k;
}
```

### CS-LANG-09 — script-local function

- `compiled`: true · run
- Output: `sq=9`

```casl
function double Square(var x)
{
  return x * x;
}

Write("sq=%g", Square(3));
```

### CS-LANG-10 — function parameter of type `int` (negative)

- `compiled`: **false** — "Unsupported Data-type for Function header argument. Use 'var',
  'double', 'varref' or 'string'"

```casl
function double Twice(int a)
{
  return 2 * a;
}
```

### CS-LANG-11 — `goto` (negative)

- `compiled`: **false** — `goto` and labels are not supported

```casl
var x = 0;
goto done;
```

### CS-LANG-12 — conditional operator with a parenthesised condition

- `compiled`: true · run
- Output: `y=10`

```casl
var x = 2;
var y;
y = (x > 1) ? 10 : 20;
Write("y=%g", y);
```

### CS-LANG-13 — conditional operator with a bare condition (negative)

- `compiled`: **false** — the condition of `?:` must be in parentheses

```casl
var x = 2;
var y;
y = x > 1 ? 10 : 20;
```

### CS-LANG-14 — syntax error (negative)

- `compiled`: **false**, with at least two diagnostics (location and reason)

```casl
int broken = ;
```

### CS-LANG-16 — math keywords

- `compiled`: true · run
- Output: `4 1024 3 2.30259 3 2 1` — `log` is base 10, `ln` natural

```casl
Write("%g %g %g %g %g %g %g", sqrt(16), pow(2, 10), log(1000), ln(10), abs(-3), floor(2.7), fmod(7, 3));
```

### CS-LANG-17 — escapes and adjacent literals

- `compiled`: true · run
- Output: `tab[<TAB>] quote["] joined`

```casl
Write("tab[\t] quote[\"] "
      "joined");
```

### CS-LANG-18 — `#define`

- `compiled`: true · run
- Output: `limit=3`

```casl
#define LIMIT 3
Write("limit=%d", LIMIT);
```

### CS-LANG-19 — `struct`

- `compiled`: true · run
- Output: `sum=3` — a declared structure is used as a type name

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

### CS-LANG-20 — `return` value becomes `exitCode`

- `compiled`: true · run
- Output: `done` · `script_state`: status `FinishedReturn`, `exitCode` 7

```casl
Write("done");
return 7;
```

### CS-LANG-21 — `cancel`

- `compiled`: true · run
- Output: `before` only · status `FinishedCancel`, `exitCode` 0

```casl
Write("before");
cancel;
Write("after");
```

### CS-LANG-22 — division by zero

- `compiled`: true · run
- Output: `before`, then a division-by-zero error line if the project shows runtime errors ·
  status `Failure`, `exitCode` about 3.4e+38 (the largest float). `after` is not written.

```casl
var z = 0;
var r;
Write("before");
r = 1 / z;
Write("after");
```

### CS-LANG-23 — computed declaration initializer

- `compiled`: true · run
- Output: `b=6` — the initializer is evaluated when the declaration is reached. CS-LANG-24
  shows the same with a separate assignment.

```casl
var a = 2;
var b = a * 3;
Write("b=%g", b);
```

### CS-LANG-24 — computed value assigned after the declaration

- `compiled`: true · run
- Output: `b=6`

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

### CS-LANG-25 — `var` and `long` for integers

- `compiled`: true · run
- Output: `long=100000 var=100000`

```casl
long big;
var v;
big = 100000;
v = 100000;
Write("long=%d var=%g", big, v);
```

### CS-LANG-26 — `int` is 16 bit

- `compiled`: true · run
- Output: `small=-25536` — 40000 wraps in a signed 16-bit `int`

```casl
int small;
small = 40000;
Write("small=%d", small);
```

### CS-LANG-27 — variables are static by default

- `compiled`: true · run
- Output: `static=2 local=1` — without a storage class the initializer is applied once; a
  `local` variable is fresh on every call (CS-LANG-29)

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

### CS-LANG-28 — backslashes in paths

- `compiled`: true · run
- Output: `C:/Temp/a.txt|C:\Temp\a.txt|C:\ata\.txt` — `"C:\Data\a.txt"` loses `D` and `a`

```casl
Write("%s|%s|%s", "C:/Temp/a.txt", "C:\\Temp\\a.txt", "C:\Data\a.txt");
```

### CS-LANG-29 — `local` declaration with an initializer

- `compiled`: true · run
- Output: `init=1` on every call — `local var n = 0;` sets `n` each time the function runs.

```casl
function double CountLocalInit()
{
  local var n = 0;
  n = n + 1;
  return n;
}

Write("init=%g", CountLocalInit());
```

### CS-LANG-30 — character literal (negative)

- `compiled`: **false** — "Unknown symbol"; single quotes delimit signal names. Use `0x41`.

```casl
char c = 'A';
```

### CS-LANG-31 — `#if` with a constant expression

- `compiled`: true · run
- Output: `mode two`

```casl
#define MODE 2
#if MODE == 2
Write("mode two");
#else
Write("other mode");
#endif
```

---

## Built-ins

### CS-LANG-32 — width, precision, padding and hex in format strings

- `compiled`: true · run
- Output: ` 3.14|42    |0007|0xff|ok`

```casl
Write("%5.2f|%-6d|%04d|%#x|%s", 3.14159, 42, 7, 255, "ok");
```

### CS-LANG-33 — `min` and `max`

- `compiled`: true · run
- Output: `min=1 max=3` — any number of arguments

```casl
Write("min=%g max=%g", min(3, 1, 2), max(3, 1, 2));
```

### CS-OUT-01 — `Writef` buffers until a line break

- `compiled`: true · run
- Output, two lines: `ab`, then `cd` — `Write` flushes the `Writef` buffer first

```casl
Writef("a");
Writef("b\n");
Writef("c");
Write("d");
```

### CS-OUT-02 — `Print`

- `compiled`: true · **compile only** — outside a measurement `Print` opens a modal dialog,
  which blocks every later MCP call

```casl
Print("this opens a dialog outside a measurement");
```

### CS-STR-01 — `StrCat`, `StrLen`, `StrFind`

- `compiled`: true · run
- Output: `abcdef len=6 pos=3 miss=-1` — `StrFind` is zero-based, -1 when absent

```casl
string s = "abc";
StrCat(s, "def");
Write("%s len=%d pos=%d miss=%d", s, StrLen(s), StrFind(s, "def"), StrFind(s, "xyz"));
```

### CS-STR-02 — `SPrint`

- `compiled`: true · run
- Output: `007|3.14|ff`

```casl
string out;
SPrint(out, "%03d|%.2f|%x", 7, 3.14159, 255);
Write("%s", out);
```

### CS-STR-03 — `StrCmp` return values

- `compiled`: true · run
- Output: `eq=0 lt=-1 gt=-2 nocase=0` — greater is **-2**; 1 means error. The fourth argument
  is `caseSensitive`.

```casl
Write("eq=%d lt=%d gt=%d nocase=%d", StrCmp("a", "a"), StrCmp("a", "b"), StrCmp("b", "a"), StrCmp("ABC", "abc", -1, 0));
```

### CS-STR-04 — `StrTokenize` loop

- `compiled`: true · run
- Output, three lines: `a`, `b`, `c` — the position becomes -1 after the last token

```casl
string tok;
var pos = 0;
StrTokenize(tok, "a,b,c", ",", pos);
while (pos >= 0) {
  Write("%s", tok);
  StrTokenize(tok, "a,b,c", ",", pos);
}
```

### CS-STR-05 — `StrCpy`, `StrReplace`

- `compiled`: true · run
- Output: `part=CAN full=CANape 25`

```casl
string part;
string full = "CANape 24";
StrCpy(part, full, 3);
StrReplace(full, "24", "25");
Write("part=%s full=%s", part, full);
```

### CS-STR-06 — dynamic string array

- `compiled`: true · run
- Output: `x, y` — `StringArrayAppend` needs a dynamic local string array (`string name[];`)

```casl
string names[];
string joined;
StringArrayAppend(names, "x");
StringArrayAppend(names, "y");
StringArrayToString(joined, names, ", ");
Write("%s", joined);
```

### CS-STR-07 — assigning a literal to a string variable (negative)

- `compiled`: **false** — "Cannot convert 'Constant String' to required type 'Value'". Use
  `StrCpy(s, "abc");`

```casl
string s;
s = "abc";
```

### CS-STR-08 — `StrFind` with a literal as first argument

- `compiled`: true · run
- Output: `lit=-2 var=3` — the string to search must be a variable; the refusal happens at run time

```casl
string s = "abcdef";
var lit;
var pos;
lit = StrFind("abcdef", "def");
pos = StrFind(s, "def");
Write("lit=%d var=%d", lit, pos);
```

### CS-SCR-01 — `SetScriptResult`

- `compiled`: true · run
- Output: none · `script_state`: `result` = `ok 3`

```casl
SetScriptResult("ok %d", 3);
```

### CS-SCR-02 — `Sleep`

- `compiled`: true · run
- Output, two lines: `a`, `b` · status may read `Sleeping` while polling, ends
  `FinishedReturn`. `Sleep` yields, so the main thread stays free.

```casl
Write("a");
Sleep(200);
Write("b");
```

### CS-SCR-03 — `GetArgCnt` / `GetArg`

- `compiled`: true · **compile only** — the `commandLine` given to `script_start` stays set
  on the script and is saved with the project. Run it only when that is intended.
- The computed value is assigned in a statement, not in the declaration (CS-LANG-24).

```casl
string arg;
var n;
n = GetArgCnt();
if (n > 0) {
  GetArg(0, arg);
  Write("first argument: %s", arg);
}
```

### CS-SYS-01 — `SystemTime`, `GetSystemDate`

- `compiled`: true · run
- Output: one line `year=<current year> same=1`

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

### CS-SYS-02 — `CreateUUID`, `UUIDtoString` with arrays

- `compiled`: true · run
- Output: `r1=0 r2=0 len=36` — the UUID needs an array of 16, its text one of at least 36 elements;
  a `string` variable is refused at run time

```casl
byte uuid[16];
char text[40];
var r1;
var r2;
r1 = CreateUUID(uuid);
r2 = UUIDtoString(uuid, text);
Write("r1=%d r2=%d len=%d", r1, r2, StrLen(text));
```

### CS-SYS-03 — `GetCanapeProperty`

- `compiled`: true · run
- Output: `CANape <main version>`, then `bad=-1` — property names are fixed, see `values.md`

```casl
string title;
string dummy;
var mainVersion;
var bad;
GetCanapeProperty(title, "AppTitle");
GetCanapeProperty(mainVersion, "AppMainVersion");
Write("%s %g", title, mainVersion);
bad = GetCanapeProperty(dummy, "NoSuchProperty");
Write("bad=%d", bad);
```

### CS-FIL-01 — `FileExists` return value

- `compiled`: true · run
- Output: `missing=1` — `FileExists` returns **0 when the file exists** and 1 when it does not

```casl
Write("missing=%d", FileExists("C:/casl-examples-no-such-dir/x.txt"));
```

### CS-FIL-02 — write a text file

- `compiled`: true · **compile only** — writes to disk. `OpenFile` takes the mode `r`, `w`
  or `a`; on failure it writes a runtime error and sets the last error.

```casl
var fh;
fh = OpenFile("C:/Temp/casl-example.txt", "w");
if (GetLastError() == 0) {
  FPrint(fh, "value=%d\n", 42);
  CloseFile(fh);
}
```

### CS-INI-01 — in-memory INI handle

- `compiled`: true · run
- Output: `ini=42` — `IniFileCreate` without a file name gives an empty in-memory INI

```casl
var h;
h = IniFileCreate();
IniFileWriteNumericValue(h, "answer", "probe", 42);
Write("ini=%g", IniFileGetNumericValue(h, "answer", "probe", 0));
IniFileClose(h);
```

### CS-CTRL-01 — built-in refused outside a measurement, `GetLastError`

- `compiled`: true · run with no measurement running
- Output: `r=-1 err=-9`, preceded by an error line naming `IsAudioCommentRecording` if the
  project shows runtime errors. The refusal happens at run time, not in `script_check`. The
  last error is cleared before every built-in call, so read it right after the call.

```casl
var r;
var err;
r = IsAudioCommentRecording();
err = GetLastError();
Write("r=%d err=%d", r, err);
```

### CS-APP-01 — `Exit`

- `compiled`: true · **compile only** — `Exit` closes CANape

```casl
Exit(0);
```

### CS-DEV-01 — device-bound call

- `compiled`: true if the project has a device `MyDevice` · run
- Output: `online=` followed by the online status of `MyDevice`

```casl
Write("online=%d", MyDevice.IsOnline());
```

### CS-DEV-02 — device-bound call on an unknown device (negative)

- `compiled`: **false** — "Unknown Module"

```casl
Write("online=%d", NoSuchDeviceXyz.IsOnline());
```

### CS-DEV-03 — direct signal access through the device

- `compiled`: true if `MyDevice` has the signal `MySignal` · run
- Output: `MySignal=` followed by the signal's current value

```casl
var v;
v = MyDevice.MySignal;
Write("MySignal=%g", v);
```

### CS-DEV-04 — inspect a variable through a `varref`

- `compiled`: true if `MyDevice` has the parameter `MyParameter` · run
- Output: `before=-5 after=0 MyParameter`, followed by `array=1` and the dimensions for a curve or
  map, `array=0` for a single value

```casl
varref r;
string name;
var before;
before = r.invalid;
SetVarref(r, MyDevice.MyParameter);
GetDatabaseVariableLongName(name, r);
Write("before=%g after=%g %s array=%g x=%g y=%g", before, r.invalid, name, r.isarray, xdimension(r), ydimension(r));
```

### CS-CAL-01 — read a parameter through the current device

- `compiled`: true in any project — `current_device` is resolved at run time · run only with
  a device `MyDevice` that has the parameter `MyParameter`
- Output: `value=` followed by the parameter's physical value. Without a current device CANape
  would ask the user in a dialog, so the script sets it first. `SetCurrentDevice` returns -1 for
  an unknown device name.
- A `<device>.` built-in without any prefix does not compile ("expects device prefix").

```casl
var v;
SetCurrentDevice("MyDevice");
current_device.GetParameterPhysValue("MyParameter", v);
Write("value=%g", v);
```

### CS-MDF-01 — read a measurement file signal

- `compiled`: true if a measurement file `FILE1` with the signal `MySignal` is loaded · run
- Output: `n=` number of values, `avg=` mean value and the time stamp of the last value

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

### CS-MDF-02 — read a signal with an iterator and close it

- `compiled`: true if a measurement file `FILE1` with the signal `MySignal` is loaded · run
- Output: `n=` number of values, `sum=` their sum, `end=-5` — -5 is the regular end of the signal

```casl
long it;
long r;
long n = 0;
double v;
double sum = 0;

it = SignalValueIteratorOpen(0);
SignalValueIteratorAdd(it, FILE1.MySignal);
r = SignalValueIteratorSeekFirst(it);
while (r == 0)
{
  SignalValueIteratorGetPhysValue(it, FILE1.MySignal, v);
  sum = sum + v;
  n++;
  r = SignalValueIteratorIncrement(it);
}
SignalValueIteratorClose(it);
Write("n=%d sum=%g end=%d", n, sum, r);
```

### CS-PF-01 — project function: rising-edge event, `[CalibrationParameter]`

- `compiled`: true · not run by the script tools: paste it into the Function Editor and use it
  as a virtual signal or measurement function. Emits the time stamp of every rising edge through
  `threshold`, nothing for other samples.

```casl
// Function: RisingEdgeTime
// Returns the time stamp [s] of each rising edge of sig through threshold.
// All other samples return no value.
[CalibrationParameter(threshold)]
function double RisingEdgeTime(var sig)
{
  //! Threshold in the unit of sig
  double threshold = 10;
  long callCount = 0;

  callCount++;
  if (callCount < 2) return;
  if (diffTime(sig) <= 0) return;
  if (sig > threshold && sig[-1] <= threshold)
  {
    return time(sig);
  }
  return;
}
```

### CS-PF-02 — project function: trapezoidal integral, `[PortUnit]`

- `compiled`: true · project function. Emits the running integral; `out` carries the same
  value with the unit `Ws`.

```casl
// Function: Integrate
// Trapezoidal integral of sig over time. out carries the same value with a unit.
[PortUnit(out, "Ws")]
function double Integrate(var sig, var out)
{
  double integ = 0;
  long callCount = 0;
  double dt;

  callCount++;
  if (callCount >= 2)
  {
    dt = diffTime(sig);
    integ = integ + (sig + sig[-1]) / 2 * dt;
  }
  out = integ;
  return integ;
}
```

### CS-PF-03 — project function: `prefunction` / `postfunction`

- `compiled`: true · project function. After the calculation the Write window shows
  `edges=` followed by the number of rising edges.

```casl
double edgeCount = 0;

prefunction
{
  edgeCount = 0;
}

function double CountEdges(var b)
{
  if (b.index > 0)
  {
    if (b == 1 && b[-1] == 0)
    {
      edgeCount++;
    }
  }
  return edgeCount;
}

postfunction
{
  Write("edges=%g", edgeCount);
}
```

### CS-PF-04 — project function: `validate`, `//!` parameters, untyped function

- `compiled`: true as a project function. `script_check` compiles the code as a script and
  then refuses `SetValidateResult` ("Function SetValidateResult() cannot be executed in this
  context"); without that call it compiles. An instance with `hi <= lo` is marked invalid and
  shows the text as its tooltip.

```casl
//! Lower limit of the band [unit of sig]
double lo = 0;
//! Upper limit of the band [unit of sig], must be greater than lo
double hi = 100;

validate
{
  if (hi <= lo)
  {
    SetValidateResult("hi=%g must be greater than lo=%g", hi, lo);
    return false;
  }
  return true;
}

// Function: TimeInBand
// Accumulated time [s] during which sig lies in [lo, hi).
[PortUnit(out, "s")]
function TimeInBand(var sig, var out)
{
  double t = 0;
  double dt;

  if (sig.index > 0)
  {
    dt = diffTime(sig);
    if (lo <= sig && sig < hi)
    {
      t = t + dt;
    }
  }
  out = t;
  return t;
}
```

### CS-PF-05 — project function: file opened in `prefunction`, closed in `postfunction`

- `compiled`: true · project function. Writes `C:/Temp/samples.csv` with one line per
  sample.

```casl
long hFile = 0;

prefunction
{
  hFile = OpenFile("C:/Temp/samples.csv", "w");
  if (hFile > 0)
  {
    FPrint(hFile, "time;value\n");
  }
}

// Function: LogToCsv
// Passes sig through and writes every sample to a CSV file.
function LogToCsv(var sig)
{
  double t;

  if (hFile > 0)
  {
    t = time(sig);
    FPrint(hFile, "%g;%g\n", t, sig);
  }
  return sig;
}

postfunction
{
  if (hFile > 0)
  {
    CloseFile(hFile);
    hFile = 0;
  }
}
```

### CS-PF-06 — Data Mining script after the analysis: list all hits

- `compiled`: true · Data Mining script after the analysis. Prints one line per hit with
  file, index, time and method.

```casl
long hits;
long i;
double t;
char file[260];
char method[260];

DataMiningGetHitCount(hits);
for (i = 0; i < hits; i++)
{
  DataMiningGetHitProperty(t, "TIME", i);
  DataMiningGetHitProperty(file, "FILENAME", i);
  DataMiningGetHitProperty(method, "METHOD", i);
  Write("%s: hit %d at %g s (%s)", file, i, t, method);
}
```
