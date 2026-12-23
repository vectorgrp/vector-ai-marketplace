# Async and Waiting

Waiting is how tests and reactive handlers are written in CAPL 2. This file OWNS `async`, `await`, futures and the `concurrency` module. Reporting a verdict after a wait is in `testing.md`; the classic `WaitFor*` function family is listed there too.

## Where you may wait

| Context | May `await`? |
|---|---|
| `testcase` in a test unit | **yes** — test cases are implicitly `async`, and all wait functions are available |
| `async` function | **yes** |
| `async on <event>` handler | **yes**, with a reduced set of wait functions |
| plain function or handler | **no** — compile error |

Test cases are only usable through **test units in the `.vtestunit.yaml` format**; reference a `.capl` file instead of a `.can` file in the `.vtesttree.yaml`. (vTESTstudio support and a wider set of wait functions in asynchronous handlers are announced for a future version.)

`async` is contagious: an `async` function may only be called from another `async` context. Marking a handler `async` costs a thread switch, so add it only where a wait actually happens.

## `await`

Two things can be awaited:

1. **An event** — named exactly like an event handler filter.
2. **A future** — the return value of a function from the `concurrency` module or of an asynchronous call such as `CallAsync`.

```capl2
await signal_change EngineSpeed;                       // wait for an event, no timeout
var ret = await ValueMatch(EngineSpeed, 2000rpm) for 5s;   // future + timeout
```

### Timeouts turn the result into an optional

`await <x> for <time>` returns an **optional**: the value on success, `null` on timeout. Without `for`, the wait has no timeout and the result is not optional.

```capl2
async void WaitForEngineSpeed(RevolutionsPerMinute targetSpeed) {
  Stimulation = 1;                     // accelerate
  defer { Stimulation = 0; }           // always reset, even on early exit
  RevolutionsPerMinute? ret = await ValueMatch(EngineSpeed, targetSpeed) for 5s;
  if (ret != null) {
    TestStepPass("Engine speed reached: {targetSpeed}");
  } else {
    TestStepFail("Failed to reach target engine speed within timeout.");
  }
}
```

The timeout is expressed in **simulation time**. In animated mode with a factor other than 1, or in "as fast as possible" mode, it does not correspond to wall-clock time.

## The `concurrency` module

`import concurrency;` (or `using import concurrency;`). It returns `Future<T>` values to be awaited.

| Function | Waits until |
|---|---|
| `Timeout()` | never completes — so the `for` timeout always fires. The idiomatic "sleep". |
| `ValueMatch(sysvar\|signal, value)` | the value matches |
| `ValueInsideRange(sysvar\|signal, range)` | the value lies inside the range |
| `ValueOutsideRange(sysvar\|signal, range)` | the value lies outside the range |
| `SysExecAsync(command, params, directory = ".")` | an external command finishes (returns `SysExecAsyncResult` with the exit code) |

Each value function has overloads for system variables and signals, for raw and physical values, and for unit-typed physical values — the compiler picks based on the argument types. Ranges are `list::Range<T>` values.

```capl2
using import concurrency;

async on key 'w' {
  await Timeout() for 50ms;                                  // a plain delay
  var v = await ValueInsideRange(Sys::Level, 10..<20) for 1s;
}
```

`Future<T>` itself lives in the auto-imported `core::future` module, together with `WaitException` for errors during a wait. A future can be stored and awaited later:

```capl2
var future = Methods::Client.Method2.CallAsync("Hello");
// ... do something else ...
var ret2 = await future for 500ms;
if (ret2 is null) Write("Method2 call timed out.");
else Write("result {ret2!.Result}, out parameter {ret2!.arg2}");
```

## A complete stimulation loop

```capl2
using import concurrency;
using namespace units::other;      // for the rpm unit

Timer t = Timer();

class StimulationStoppedException : IException {
  public String Message() => "Stop Stimulation Loop";
}

async void StimulationLoop() throws {
  while (true) {
    await Timeout() for 50ms;
    var diff = switch (Stimulation.Value.Raw) {
      case 0  => 0rpm;                                 // do nothing
      case 1  => 100rpm;                               // accelerate
      case 2  => -100rpm;                              // decelerate
      case _  => throw StimulationStoppedException();  // stop the loop
    };
    if (diff != 0rpm) {
      EngineSpeed.Value.Phys = EngineSpeed.Value.Phys + diff;
    }
  }
}

on start { t.Set(10ms); }

async on timer t {
  try { StimulationLoop(); }
  catch (StimulationStoppedException ex) { Write(ex.Message()); }
}
```

## Awaiting DO method calls

Asynchronous DO method calls return a future carrying the call context (result, `out` and `inout` parameters). See `simulation-values.md` for the call mechanics.

```capl2
async on key 'n' {
  var ret = await Methods::Client.Method1.CallAsync("Test");
  Write("Method1 returned {ret.Result}.");
}
```

On the **provider** side, an `async on fct_called` handler can defer the answer, wait, and then return:

```capl2
async on fct_called Methods::Server.Method1 {
  this.DeferAnswer();          // do not answer immediately
  await Timeout() for 100ms;   // in reality: wait for something meaningful
  this.Result = 1;
  this.Return();               // send the answer
}
```

## Common Mistakes

### `await` without `async`

```capl2
// WRONG
on key 'n' { var r = await Timeout() for 100ms; }
void Helper() { await Timeout() for 10ms; }
```

```capl2
// RIGHT
async on key 'n' { var r = await Timeout() for 100ms; }
async void Helper() { await Timeout() for 10ms; }
```

Only `async` contexts and test cases may suspend; the compiler rejects `await` elsewhere.

### Calling an `async` function from a synchronous context

```capl2
// WRONG
on start { WaitForEngineSpeed(2000rpm); }     // WaitForEngineSpeed is async
```

```capl2
// RIGHT
async on start { WaitForEngineSpeed(2000rpm); }
```

`async` propagates up the call chain; every caller of an `async` function must itself be `async`.

### Forgetting that a timeout makes the result optional

```capl2
// WRONG — ret is RevolutionsPerMinute?, not RevolutionsPerMinute
var ret = await ValueMatch(EngineSpeed, target) for 5s;
Write("reached {ret + 100rpm}");
```

```capl2
// RIGHT
var ret = await ValueMatch(EngineSpeed, target) for 5s;
if (ret is RevolutionsPerMinute speed) { Write("reached {speed + 100rpm}"); }
else { TestStepFail("timeout"); }
```

`for <time>` adds a failure mode, and the type system makes you handle it.

### Using a wait as a delay without `Timeout()`

```capl2
// WRONG — there is no Sleep() in CAPL 2
Sleep(50ms);
```

```capl2
// RIGHT
await Timeout() for 50ms;
```

`Timeout()` returns a future that never completes, so the `for` clause is what actually elapses — that is the idiomatic delay.

### Waiting in a test case outside a `.vtestunit.yaml` test unit

```capl2
// WRONG — test cases require a test unit in the .vtestunit.yaml format
[TestCase]
export void Accelerate() { await signal_change EngineSpeed; }
// ... referenced from a classic test module
```

```capl2
// RIGHT — reference the .capl file from the .vtesttree.yaml of a test unit
```

Test cases (and the full set of wait functions) are only available through test units in the `.vtestunit.yaml` format; see `testing.md`.

### Treating the `for` timeout as real time

```capl2
// WRONG — assumes 5 wall-clock seconds in animated / fast mode
var r = await Timeout() for 5s;   // "this takes 5 real seconds"
```

```capl2
// RIGHT — reason in simulation time, and use a steady clock if you need real time
var r = await Timeout() for 5s;   // 5 s of SIMULATION time
```

All `await` timeouts are measured in simulation time; wall-clock duration depends on the measurement mode.
