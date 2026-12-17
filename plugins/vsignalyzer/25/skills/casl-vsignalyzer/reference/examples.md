# Worked examples: CASL in vSignalyzer

Each snippet has an id, what it shows, the expected compile result (`compiled` from
`script_check`) and, where it is meant to run, the expected `exitCode` and Write-window output.
Language rules with smaller examples: [language.md](language.md). Workflow and pitfalls:
[../SKILL.md](../SKILL.md).

## How to run a snippet

1. `script_check {"code": <snippet>}`; compare `compiled`.
2. Write the snippet to a `.cns` file next to the project, e.g. `vs_ex_<id>.cns`.
3. `script_create {"filePath": <that path>}`; the start event defaults to `OnDemand`.
4. `writewindow_read {"sinceNumber": 0, "maxCount": 1}` and keep `lastNumber=` (0 if the window
   is empty).
5. `script_start {"scriptName": "vs_ex_<id>.cns"}`, with the `commandLine` the snippet names.
6. Poll `script_state` until `status` is a finished state; expect `FinishedReturn`.
7. `writewindow_read {"sinceNumber": <lastNumber>}`; the expected lines are contained in the new
   entries (newest first; an entry can carry a prefix). Compare `exitCode` and, where given,
   `result`.
8. `script_delete`, then delete the `.cns` file.

## Overview

| Id | Shows | compiled | Run |
|---|---|---|---|
| VS-LANG-01 | variables, arithmetic, `Write` formats | true | yes |
| VS-LANG-02 | `if`, loops, `switch` with fall-through, `break` / `continue` | true | yes |
| VS-LANG-03 | functions defined inside the script | true | yes |
| VS-LANG-04 | arrays with initializer | true | yes |
| VS-LANG-05 | math keywords | true | yes |
| VS-OUT-01 | `Writef` buffers until a newline, `Write` flushes it | true | yes |
| VS-STR-01 | build a string | true | yes |
| VS-STR-02 | `StrCmp` return codes, `StrReplace` | true | yes |
| VS-STR-03 | `StrTokenize` loop | true | yes |
| VS-STR-05 | `StrMatch` wildcards | true | yes |
| VS-FIL-01 | text file round trip in a directory from the command line | true | yes |
| VS-INI-01 | INI data in memory | true | yes |
| VS-MDF-01 | open a measurement file, read start time, comment fields, events | true | with your file |
| VS-MDF-02 | `OpenMeasurementFile` on a missing file | true | yes |
| VS-MDF-03 | read signal values from a loaded file | true once the file is loaded | with your file |
| VS-CALC-01 | write a calculated signal | true | changes the project |
| VS-SCR-01 | command-line arguments, `SetScriptResult`, exit code | true | yes |
| VS-SCR-02 | `Sleep` inside a script | true | yes |
| VS-NEG-01 | syntax error | **false** | no |
| VS-NEG-02 | `goto` is rejected | **false** | no |
| VS-NEG-04 | `for` declaration without initializer | **false** | no |
| VS-NEG-06 | built-in refused in vSignalyzer at run time | true | yes |
| VS-NEG-07 | `Print`: compiles, never start it | true | **never** |
| VS-NEG-08 | `Exit`: compiles, never start it | true | **never** |
| VS-NEG-09 | prefixed call without such a file or device | **false** | no |

## Language

### VS-LANG-01 · variables, arithmetic, Write formats

compiled: true · exitCode: 0

```casl
var x = 7;
long n = 3;
double r;
r = x / 2;
Write("VS-LANG-01 r=%g n=%d sum=%d", r, n, x + n);
return 0;
```

Expected Write window: `VS-LANG-01 r=3.5 n=3 sum=10`

Initializers are constants here on purpose; everything computed is assigned at run time.

### VS-LANG-02 · control flow

compiled: true · exitCode: 5

```casl
long i;
long evens;
long total;
evens = 0;
total = 0;
for (long k = 0; k < 10; k++) {
  if (k % 2 == 1) {
    continue;
  }
  evens = evens + 1;
}
i = 0;
while (1) {
  i++;
  if (i >= 5) {
    break;
  }
}
do {
  total += i;
  i--;
} while (i > 0);
switch (evens) {
  case 4:
  case 5:
    Write("VS-LANG-02 evens=%d i=%d total=%d case=4or5", evens, i, total);
    break;
  default:
    Write("VS-LANG-02 unexpected evens=%d", evens);
}
return evens;
```

Expected Write window: `VS-LANG-02 evens=5 i=0 total=15 case=4or5`

### VS-LANG-03 · functions defined inside the script

compiled: true · exitCode: 0

```casl
function double Mean(double a, double b)
{
  return (a + b) / 2;
}

function double Clamp(double v, double lo, double hi)
{
  if (v < lo) {
    return lo;
  }
  if (v > hi) {
    return hi;
  }
  return v;
}

Write("VS-LANG-03 mean=%g clamp=%g", Mean(2, 5), Clamp(12, 0, 10));
return 0;
```

Expected Write window: `VS-LANG-03 mean=3.5 clamp=10`

A script may mix function definitions and statements. Define a function before its first use.

### VS-LANG-04 · arrays

compiled: true · exitCode: 0

```casl
var data[5] = {4, 8, 15, 16, 23};
var sum;
var maxv;
long i;
sum = 0;
maxv = data[0];
for (i = 0; i < 5; i++) {
  sum += data[i];
  if (data[i] > maxv) {
    maxv = data[i];
  }
}
Write("VS-LANG-04 sum=%g mean=%g max=%g", sum, sum / 5, maxv);
return 0;
```

Expected Write window: `VS-LANG-04 sum=66 mean=13.2 max=23`

### VS-LANG-05 · math keywords

compiled: true · exitCode: 0

```casl
Write("VS-LANG-05 %g %g %g %g %g", sqrt(16), pow(2, 10), abs(-3), floor(2.7), fmod(7, 3));
return 0;
```

Expected Write window: `VS-LANG-05 4 1024 3 2 1`

Math names are keywords and case-insensitive.

## Output

### VS-OUT-01 · Writef buffers until a newline, Write flushes it

compiled: true · exitCode: 0

```casl
Writef("VS-OUT-01 part1 ");
Writef("part2\n");
Writef("VS-OUT-01 dangling ");
Write("flushed by Write");
return 0;
```

Expected Write window, two entries: `VS-OUT-01 part1 part2` and
`VS-OUT-01 dangling flushed by Write`

`Writef` emits only up to the last newline; `Write` first prepends what `Writef` left. The
trailing newline is stripped.

## Strings

### VS-STR-01 · build a string

compiled: true · exitCode: 0

```casl
char name[64];
char msg[128];
char tail[32];
long pos;
StrCpy(name, "engine");
StrCat(name, "_speed");
SPrint(msg, "%s has %d chars", name, StrLen(name));
pos = StrFind(name, "_");
StrCpy(tail, name, -1, pos + 1);
Write("VS-STR-01 %s; pos=%d; tail=%s", msg, pos, tail);
return 0;
```

Expected Write window: `VS-STR-01 engine_speed has 12 chars; pos=6; tail=speed`

`StrFind` is 0-based and returns -1 when not found; pass a variable as its first argument, not a
literal. `StrCpy` with count -1 copies all, starting at the given index.

### VS-STR-02 · StrCmp return codes, StrReplace

compiled: true · exitCode: 0

```casl
char s[64];
long eq;
long lt;
long gt;
long ci;
StrCpy(s, "a-b-c");
eq = StrCmp("abc", "abc");
lt = StrCmp("abc", "abd");
gt = StrCmp("abd", "abc");
ci = StrCmp("ABC", "abc", -1, 0);
StrReplace(s, "-", "+");
Write("VS-STR-02 eq=%d lt=%d gt=%d ci=%d s=%s", eq, lt, gt, ci, s);
return 0;
```

Expected Write window: `VS-STR-02 eq=0 lt=-1 gt=-2 ci=0 s=a+b+c`

Greater is **-2**, because 1 means an error. Count -1 compares the whole string; argument 4 is
case-sensitivity.

### VS-STR-03 · StrTokenize loop

compiled: true · exitCode: 0

```casl
char line[64] = "12.5;7;-3";
char tok[16];
char out[64];
long pos;
long count;
StrCpy(out, "");
pos = 0;
count = 0;
StrTokenize(tok, line, ";", pos);
while (pos >= 0) {
  count++;
  StrCat(out, "[");
  StrCat(out, tok);
  StrCat(out, "]");
  StrTokenize(tok, line, ";", pos);
}
Write("VS-STR-03 count=%d out=%s", count, out);
return 0;
```

Expected Write window: `VS-STR-03 count=3 out=[12.5][7][-3]`

The position argument must be a variable; it becomes -1 once no token is left.

### VS-STR-05 · StrMatch wildcards

compiled: true · exitCode: 0

```casl
long hit;
long miss;
long ci;
hit = StrMatch("engine_speed", "eng*");
miss = StrMatch("x", "eng*");
ci = StrMatch("ENGINE", "eng*", 0);
Write("VS-STR-05 hit=%d miss=%d ci=%d", hit, miss, ci);
return 0;
```

Expected Write window: `VS-STR-05 hit=0 miss=1 ci=0`

Arguments are (string, mask, caseSensitive). **0 = match, 1 = no match.** Wildcards `*` and `?`.

## Files

### VS-FIL-01 · text file round trip

compiled: true · exitCode: 0 · start with `commandLine` = a writable directory ending in `\`,
without spaces (e.g. `C:\Temp\vs_ex\`)

```casl
char dir[260];
char path[300];
char line[128];
var fh;
long rc;
if (GetArgCnt() > 0) {
  GetArg(0, dir);
} else {
  GetCanapeProperty(dir, "WorkingDirectory");
}
SPrint(path, "%svs_ex_fil01.txt", dir);
fh = OpenFile(path, "w");
if (fh <= 1) {
  Write("VS-FIL-01 open for write failed");
  return 1;
}
FPrint(fh, "alpha=%d\n", 42);
CloseFile(fh);
fh = OpenFile(path, "r");
if (fh <= 1) {
  Write("VS-FIL-01 open for read failed");
  return 2;
}
rc = FGets(fh, line, 128, 1);
CloseFile(fh);
Write("VS-FIL-01 rc=%d line=%s exists=%d", rc, line, FileExists(path));
FileRemove(path);
Write("VS-FIL-01 removed exists=%d", FileExists(path));
return 0;
```

Expected Write window, two entries: `VS-FIL-01 rc=1 line=alpha=42 exists=0` and
`VS-FIL-01 removed exists=1`. Afterwards no `vs_ex_fil01.txt` in the target directory.

- Without a command line the script falls back to the application's working directory, which is
  **not** the project folder and ends in `\`; hence `%s` directly followed by the file name.
- A command-line argument keeps every character after a `\` literally and splits on unquoted
  spaces, so pass a directory without spaces.
- `OpenFile` returns **1** on error and a handle >= 2 on success. `FGets` returns 1 for a line
  read, 0 at end of file, -1 on error; argument 4 drops the newline. `FileExists` and
  `FileRemove` return **0** on success.

### VS-INI-01 · INI data in memory

compiled: true · exitCode: 0

```casl
long h;
var gain;
var missing;
char name[64];
h = IniFileCreate();
IniFileWriteNumericValue(h, "Gain", "Setup", 2.5);
IniFileWriteStringValue(h, "Name", "Setup", "probe");
gain = IniFileGetNumericValue(h, "Gain", "Setup", -1);
missing = IniFileGetNumericValue(h, "Nope", "Setup", -1);
IniFileGetStringValue(h, "Name", "Setup", "none", name);
Write("VS-INI-01 gain=%g name=%s missing=%g", gain, name, missing);
IniFileClose(h);
return 0;
```

Expected Write window: `VS-INI-01 gain=2.5 name=probe missing=-1`

`IniFileCreate` without a file name creates an empty document in memory.
`IniFileGetNumericValue` returns the default when the key is missing.

## Measurement files

### VS-MDF-01 · open a file, read start time, comment fields and events

compiled: true · run: needs a real measurement file; replace `<your file>.mf4` with its path
(backslashes doubled, or `/`)

```casl
char id[64];
char field[64];
char value[256];
char evName[64];
char evComment[256];
var scope;
var evType;
var evCause;
var evRange;
var evTime;
long rc;
long i;
long nFields;
long nEvents;
rc = OpenMeasurementFile("C:/Temp/<your file>.mf4", id);
if (rc != 0) {
  Write("VS-MDF-01 rc=%d lastError=%d", rc, GetLastError());
  return rc;
}
Write("VS-MDF-01 %s starts at %.0f (Unix seconds)", id, MeasFileStartTime(id));
nFields = MeasCommentGetFieldCount(id);
for (i = 0; i < nFields; i++) {
  MeasCommentFieldGetInfo(id, i, field);
  MeasCommentFieldGetValue(field, id, value);
  Write("VS-MDF-01 comment %s = %s", field, value);
}
nEvents = MeasEventGetCount(id);
for (i = 0; i < nEvents; i++) {
  MeasEventGetInfo(id, i, evName, scope, evComment, evType, evCause, evRange, evTime);
  Write("VS-MDF-01 event %s at %g: %s", evName, evTime, evComment);
}
CloseMeasurementFile(id);
return 0;
```

Expected Write window: one line with the file id and its start time, one line per comment field,
one line per event. Output depends on your file.

- `OpenMeasurementFile` returns 0 when opened, **2 when the file was already open** (the early
  return on any `rc != 0` avoids closing the user's file), 1 or 3 for an invalid or used
  identifier, -1 on error. On success the script waits until the file's signals are ready.
- `MeasFileStartTime(id)` is the file's start as Unix seconds.
- The optional outputs of `MeasEventGetInfo` are positional: to get the timestamp, pass all of
  them.

### VS-MDF-02 · missing file

compiled: true · exitCode: 0

```casl
char id[64];
long rc;
long err;
rc = OpenMeasurementFile("C:\\vs_ex_no_such_dir\\missing.mf4", id);
err = GetLastError();
Write("VS-MDF-02 rc=%d err=%d", rc, err);
return 0;
```

Expected Write window: `VS-MDF-02 rc=-1 err=-5040`, plus a separate runtime-error entry
containing `missing.mf4` if the project shows CASL runtime errors.

### VS-MDF-03 · read signal values from a loaded file

compiled: true **once the file is loaded**, false before (VS-NEG-09) · exitCode: 0 · run: needs
a real measurement file and the name of a signal in it

Before `script_check` / `script_create`, load the file:
`measurement_file_open {"filePath": "<your file>.mf4", "measurementFileName": "fx"}`, then wait until `measurement_file_list` reports it with
`isLoading=false`. The `fx.` prefix is resolved when the script is compiled, not when it runs.
Replace `channel1` with a signal of your file. Close the file afterwards with
`measurement_file_close {"measurementFileName": "fx"}`.

```casl
var h;
var v;
var sum;
long n;
sum = 0;
n = 0;
h = SignalValueIteratorOpen(0);
fx.SignalValueIteratorAddByName(h, "channel1");
if (SignalValueIteratorSeekFirst(h) == 0) {
  fx.SignalValueIteratorGetPhysValueByName(h, "channel1", v);
  Write("VS-MDF-03 first t=%.6f v=%.4f", SignalValueIteratorGetTime(h), v);
  do {
    fx.SignalValueIteratorGetPhysValueByName(h, "channel1", v);
    sum += v;
    n++;
  } while (SignalValueIteratorIncrement(h) == 0);
}
SignalValueIteratorClose(h);
Write("VS-MDF-03 n=%d mean=%.4f start=%.0f", n, sum / n, MeasFileStartTime("fx"));
return 0;
```

Expected Write window, two entries:

- `VS-MDF-03 first t=<time of the first sample in s> v=<its physical value>`
- `VS-MDF-03 n=<sample count> mean=<mean> start=<file start in Unix seconds>`

- `SignalValueIteratorOpen` mode 0 iterates by index, 1 by time; it returns 0 on error.
- `SignalValueIteratorSeekFirst` and `SignalValueIteratorIncrement` return 0 on success, -5 when
  there is no more data. `SignalValueIteratorGetTime` is in seconds.
- Close every iterator with `SignalValueIteratorClose`, also when the script leaves early: it stays
  open after the script has ended and uses resources. The call returns 0, or -2 for an invalid or
  already closed handle.
- With a signal that has no samples `n` stays 0, and `sum / n` ends the script with `Failure`.

## Calculated signals

### VS-CALC-01 · write a calculated signal

compiled: true · run: creates a signal in the project

```casl
var values[5] = {0, 1, 4, 9, 16};
long cs;
long written;
cs = CalculatedSignalOpen("vs_ex_squares", "double", 0, 0, 100);
if (cs < 0) {
  Write("VS-CALC-01 open failed: %d", cs);
  return 1;
}
written = CalculatedSignalAddSamples(cs, values);
CalculatedSignalClose(cs);
Write("VS-CALC-01 wrote %d samples", written);
return 0;
```

Expected Write window: `VS-CALC-01 wrote <n> samples` with the number of samples written.

`CalculatedSignalOpen` takes name, data type, mode (0 reuse and clear, 1 append, 2 must not
exist), start time in ms and raster in ms; a negative result is an error.
`CalculatedSignalAddSamples` returns the number written, negative on error; optional start index,
count and timestamps in ms.

## Script control

### VS-SCR-01 · arguments, result, exit code

compiled: true · start with `commandLine` = `alpha beta` · exitCode: 3 · result:
`args=2 first=alpha`

```casl
long n;
char arg[128];
n = GetArgCnt();
if (n > 0) {
  GetArg(0, arg);
} else {
  StrCpy(arg, "<none>");
}
SetScriptResult("args=%d first=%s", n, arg);
Write("VS-SCR-01 args=%d first=%s", n, arg);
return 3;
```

Expected Write window: `VS-SCR-01 args=2 first=alpha`

The command line is split into arguments without a program name. `SetScriptResult` sets `result`
in `script_state`; the top-level `return` sets `exitCode`.

### VS-SCR-02 · Sleep

compiled: true · exitCode: 0

```casl
Write("VS-SCR-02 before");
Sleep(200);
Write("VS-SCR-02 after");
return 0;
```

Expected Write window, two entries: `VS-SCR-02 before` and `VS-SCR-02 after`. A poll during the
200 ms may report `status` = `Sleeping`.

## Negative cases

### VS-NEG-01 · syntax error

compiled: **false**; the diagnostic names the line

```casl
int broken = ;
```

### VS-NEG-02 · goto is rejected

compiled: **false**

```casl
long i = 0;
again:
i++;
if (i < 3) goto again;
```

### VS-NEG-04 · for declaration without initializer

compiled: **false**; the diagnostic says that explicit initialization is required for variables
declared in a for loop's initialization clause

```casl
for (long i; i < 3; i++) {
  Write("never");
}
```

### VS-NEG-06 · built-in refused in vSignalyzer at run time

compiled: **true** · exitCode: 0

```casl
long rc;
long err;
rc = MeasCommentFieldWrite("Field", "Recorder", 0, "x");
err = GetLastError();
Write("VS-NEG-06 rc=%d err=%d", rc, err);
return 0;
```

Expected Write window: `VS-NEG-06 rc=-1 err=-3048`, plus a separate runtime-error entry
containing `MeasCommentFieldWrite` if the project shows CASL runtime errors. The script continues
after the failed call. A built-in that vSignalyzer does not offer at all behaves the same way,
with last error -3056.

### VS-NEG-07 · Print compiles, never start it

compiled: true · run: **never**. `Print` and `Printf` open a modal popup in vSignalyzer, which
blocks the main thread and every MCP tool until the user closes it. Use `Write` / `Writef`.

```casl
Print("this opens a popup");
```

### VS-NEG-08 · Exit compiles, never start it

compiled: true · run: **never**, it closes the application.

```casl
Exit(0);
```

### VS-NEG-09 · prefixed call without such a file or device

compiled: **false**

```casl
var h;
h = SignalValueIteratorOpen(0);
nosuchdevice.SignalValueIteratorAddByName(h, "EngineSpeed");
```

The prefix is resolved at compile time; without a loaded file or device of that name the script
does not compile.
