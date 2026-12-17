# CASL project functions

A project function is CASL that CANape calls **once per sample**: as a virtual measurement file
signal, as a measurement function or as a Data Mining method. CANape supplies the loop over the
samples; the function sees one sample at a time. Read this before writing such a function.

Project functions are written in the Function Editor of CANape (stored in the configuration),
not in a `.cns` file. The MCP server cannot create them or instantiate them as a virtual signal
or measurement function. It can compile them: `script_check {code}` accepts a function definition
with its blocks and annotations. Give the user the finished code to paste into the Function
Editor.

## Execution model

- **One call per sample** of the first input signal. `return x;` emits a sample with the value
  `x`. `return;` or `cancel;` emits **no sample**: this is how a function reduces data or
  reports events; a Data Mining method creates hits only for the samples it returns.
- **Local variables are static.** A constant initializer (`double sum = 0;`) runs once, at the
  first call; afterwards the variable keeps its value from sample to sample. Counters,
  integrators and state machines rely on this. A computed initializer is evaluated at every
  call. Assign per-sample values in the body, not only in the declaration.
- A project function **called from a script** is not static: its variables start fresh on every
  call (see `language.md`, Functions).
- The return type is optional: `function Name(var sig)` and `function double Name(var sig)`
  both compile.

### Storage classes inside a function

| Declaration | 1st / 2nd call | Meaning |
|---|---|---|
| `var n = 0; n++;` | 1 / 2 | static, constant initializer runs once |
| `var m; m++;` | 1 / 2 | static, starts at 0 |
| `var s = p * 2;` | 2 / 10 for p = 1 / 5 | computed initializer, evaluated at every call |
| `local var n = 5; n++;` | 6 / 6 | fresh value per call |
| `local var u;` read before assignment | 0 / 0 | an uninitialized `local` reads 0 |

## Accessing the input signals

A parameter such as `sig` stands for the input signal at the current sample:

| Expression | Value |
|---|---|
| `sig`, `sig[0]` | current value |
| `sig[-1]` | previous value; does not exist at the first sample |
| `sig[1]` | next value; only for virtual measurement file signals (offline) |
| `sig.mbuffer[n]` | value at offset `n` from the current sample (virtual measurement file signals); in a measurement function 0 is the last measured value and negative offsets point back |
| `sig.index` | position of the current sample in the signal's buffer, zero-based |
| `sizeof(sig)` | number of samples |
| `time(sig)`, `time(sig[-1])` | time stamp in seconds |
| `diffTime(sig)` | time difference to the previous sample in seconds |
| `diffPhy(sig)` | value difference to the previous sample |

`time()` without an argument returns the time stamp of the current call.

## Blocks around the function

A project function may contain, besides `function`, these unnamed blocks:

- `prefunction { … }` runs once before the calculation, e.g. to reset globals or open a file.
- `postfunction { … }` runs once after the calculation, e.g. to write a result or close a file.
- `validate { … }` checks the configuration of each instance and returns `true` or `false`.
  CANape calls it after the configuration dialog, when loading the project, before a
  measurement starts and before a virtual signal is calculated, possibly several times. On
  `false` call `SetValidateResult("…", …)` first: the text becomes the tooltip of the invalid
  instance. Changes to variables inside `validate` are discarded; adjust values in
  `prefunction` instead.

None of these blocks may carry a name.

## Configuration parameters and annotations

- **`//!` comment before a variable** turns it into a configuration parameter: its initial value
  can be changed per instance in the configuration dialog, and the comment text is shown as help.
- **Annotations** stand in square brackets directly before `function` and describe the instance:

| Annotation | Purpose |
|---|---|
| `[CalibrationParameter(x)]` | `x` appears as a calibration object and can be changed during a running measurement |
| `[PortUnit(out, "m/s")]` | unit of output parameter `out` (a string, a local variable or an input parameter whose unit is taken over) |
| `[PortComment(out, "…")]` | comment of an output parameter |
| `[PortDimensionX(out, n)]`, `[PortDimensionY(out, n)]` | dimensions of an array output |
| `[AxisNameX(…)]`, `[AxisUnitX(…)]`, `[AxisValuesX(…)]` (and `…Y`) | axis description of an array output |
| `[TimeWarpMode(1)]` | the function may set its time stamp back (`time = …`); the calculation is then repeated with the changed time stamp. Default 0 |
| `[DefaultTimeSeriesSaveMode(…)]` | default save mode of the resulting time series |

- **Output parameters**: a parameter that the function assigns is an output. One scalar result
  goes out through `return`, several results through output parameters.

**CS-PF-01** — rising-edge event with a calibratable threshold · compiles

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

**CS-PF-02** — trapezoidal integral with an output unit · compiles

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

**CS-PF-03** — `prefunction` resets, `postfunction` reports · compiles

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

**CS-PF-04** — `validate` with configuration parameters, untyped function · compiles as a
project function; `script_check` refuses `SetValidateResult` in a script context ("cannot be
executed in this context")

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

**CS-PF-05** — file opened in `prefunction`, closed in `postfunction` · compiles. Writing every
sample slows the calculation down; use it for offline signals or reduced data, not for fast
measurement functions.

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

## Patterns

| Purpose | Pattern |
|---|---|
| rising / falling edge | `b == 1 && b[-1] == 0` / `b == 0 && b[-1] == 1` |
| integral (trapezoid) | static `integ`, `integ = integ + (sig + sig[-1]) / 2 * diffTime(sig);` |
| derivative | `diffPhy(sig) / diffTime(sig)`, after checking `diffTime(sig) > 0` |
| time in a band | `if (lo <= sig && sig < hi) t = t + diffTime(sig);` |
| counter | static `long counter = 0;`, `counter++` on an edge |
| value at the end of a cycle | `if (cycle == 0 && cycle[-1] == 1) return sig; return;` |
| one-time initialization | static `long first = 1;` and `if (first) { first = 0; … }`, or `prefunction` |
| low-pass, 1st order | `alpha = dt / (dt + 1 / (2 * 3.14159265 * fc)); y = alpha * sig + (1 - alpha) * y;` with static `y` |
| Data Mining hit | condition met: `return time(sig);`, otherwise `return;` |
| fallback signal | `if (sizeof(sig1) == 0) return sig2; return sig1;` |

## Good practice

1. **Keep the per-sample path lean.** No `Write`, file access or `CallScript` there; output once in
   `postfunction`, or only temporarily for debugging.
2. **Guard the edges.** The first sample has no `sig[-1]`; `diffTime(sig)` can be 0 for duplicate
   time stamps; check `sig.index` against `sizeof(sig)` before reading ahead.
3. **Bound every search loop** with `sizeof(sig)` or `sig.index`, never with a magic limit.
4. **Use static state on purpose.** Initialize state in the declaration; reset state per run in
   `prefunction`; assign per-sample values in the body.
5. **Make limits configurable** with `//!`, and add `[CalibrationParameter(x)]` when they must be
   changed during a measurement. Inputs come in as parameters, not as hard-coded signal names.
6. **Types:** `long` for counters and indices (`int` is 16 bit), `double` for values, `var` for
   parameters.
7. **Describe the output** with `[PortUnit]` and a header comment `// Function: <Name>` that says
   what is calculated and in which unit.
8. **Globals are shared** by all instances and keep their value between measurements: reset them
   in `prefunction`.

## Scripts around Data Mining

A Data Mining analysis calls scripts at three points: before the analysis (open the output,
initialize globals), after each measurement file (evaluate the hits), after the analysis (close
the output). The methods themselves are project functions; a hit fires on the rising edge of the
hit condition. In the script after each file, `DataMiningGetHitCount(hits, -1, 1)` counts only
the hits of the file just analyzed.

**CS-PF-06** — script after the analysis: list all hits · compiles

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
