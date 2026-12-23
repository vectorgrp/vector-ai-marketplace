# Events and Timers

CAPL 2 is an event-driven language: you do not write a `main()`. You declare handlers with `on <event> [<filter>] { }` and CANoe calls them. This file OWNS the event catalogue, `this`, `async` handlers, timers and measurement control. Value *access* inside a handler (system variables, signals, DO members, frames) lives in `simulation-values.md`; `await` semantics live in `async-and-waiting.md`.

> **Handlers may be declared in modules, but normally belong in a program file.** Keep the handlers in the program file (no `module` line) and let them call into the module. CANoe reports an error when a file declared as a module is configured as an application model's or simulation node's main file. See `program-structure-and-modules.md`.

## Handler syntax and `this`

```capl2
on start {
  // runs when the measurement starts
}

on can::frame ExampleNode::ExampleFrame {
  Write("Frame at {this.Time.As<Milliseconds>()} with ID {this.ID}");
}
```

- The keyword after `on` is the event; some events take a **filter argument** (a timer, a system variable, a DO member, a frame, a key).
- Inside the handler, `this` is the object that triggered the event. Its type is determined by the event (see the catalogue below).
- Several handlers may exist for the **same** event in the same program. The **order in which they are called is not guaranteed** — never rely on it.
- Events are qualified by their module namespace (`can::frame`, `system::start`). Auto-imported modules make the short form available, so `on start` and `on system::start` are the same handler.

### `async` handlers

A handler that must `await` has to be marked `async`. The mark costs a thread switch, so only add it where waiting actually happens.

```capl2
async on key 'n' {
  var result = await Timeout() for 100ms;
}
```

`await` is otherwise available only inside test cases (which are implicitly `async`). Details: `async-and-waiting.md`.

## Event catalogue

| Event | `this` type | Filter | Module |
|---|---|---|---|
| `on pre_start` | — | none | `system` (auto) |
| `on start` | — | none | `system` (auto) |
| `on pre_stop` | — | none | `system` (auto) |
| `on stop` | — | none | `system` (auto) |
| `on key '<c>'` | `char` | key literal | `system` (auto) |
| `on timer <t>` | `timer::Timer` | a `Timer` variable | `timer` (auto) |
| `on cyclic_timer <period>` | `timer::Timer` | a time quantity, e.g. `1s` | `timer` (auto) |
| `on sysvar_update <sv>` | `sysvar::Sysvar` | system variable | `sysvar` (auto) |
| `on sysvar_change <sv>` | `sysvar::Sysvar` | system variable | `sysvar` (auto) |
| `on sysvar <sv>` | `sysvar::Sysvar` | system variable | synonym for `sysvar_change` |
| `on signal_update <sig>` | `signal::Signal` | signal | `signal` |
| `on signal_change <sig>` | `signal::Signal` | signal | `signal` |
| `on signal <sig>` | `signal::Signal` | signal | alias for `signal_change` |
| `on value_update <member>` | `distobj::ValueHandle` | DO member | `distobj` (auto) |
| `on value_change <member>` | `distobj::ValueHandle` | DO member | `distobj` (auto) |
| `on fct_calling <method>` | `InitialCallContext` | provided/internal DO method | `distobj` (auto) |
| `on fct_called <method>` | `CalledCallContext` | provided/internal DO method | `distobj` (auto) |
| `on fct_returning <method>` | `CalledCallContext` | provided/internal DO method | `distobj` (auto) |
| `on fct_returned <method>` | `ReturnedCallContext` | consumed DO method | `distobj` (auto) |
| `on can::frame <filter>` | `can::Frame` | database frame, ID (`0x350`) or inclusive ID range (`0x350 ... 0x550`) | `can` |
| `on can::every_frame` | `can::Frame` | none — every CAN frame | `can` |
| `on test_unit_start` | — | none | `testing::concurrent` |
| `on test_unit_pre_stop` | — | none | `testing::concurrent` |

`update` vs `change` is the same distinction everywhere: **update** fires on every reception/write, even when the value is identical; **change** fires only when the value actually differs from the previous one.

## Measurement lifecycle

Order: `pre_start` → `start` → (running) → `pre_stop` → `stop`.

`on pre_start` is the place to initialize globals that could not take a constant initializer (see `variables-and-types.md`).

```capl2
Engine? gEngine;

on pre_start {
  gEngine = Engine();             // non-constant global initialized here
}

on start {
  Write("Measurement started");
}

on stop {
  Write("Measurement stopped");
}
```

The `system` module (auto-imported) also provides measurement control:

| Function | Meaning |
|---|---|
| `void Stop()` | Stops the measurement. |
| `void DeferStop(Time maxDeferTime)` | Defers the measurement stop for at most `maxDeferTime`. |
| `void CompleteStop()` | Signals that the pre-stop activities are finished after `DeferStop`. |

```capl2
on pre_stop {
  DeferStop(500ms);               // buy time for a shutdown handshake
  // ... send the shutdown frame, wait for the answer ...
  CompleteStop();
}
```

## Keys

```capl2
on key 'm' { Write("m pressed"); }
on key ' ' { Write("space pressed"); }
```

`this` is the pressed key as a `char`.

## Timers

`Timer` is a class from the auto-imported `timer` module. Declare a global `Timer` variable, arm it in code, and handle it with `on timer <name>`. Durations are **time quantities**, not bare numbers (`100ms`, `2s`, `500us`) — see `units-and-quantities.md`.

```capl2
Timer t = Timer();

on start {
  t.Set(100ms);                                   // one-shot
}

on timer t {
  Write("elapsed at {Time.Now.As<Milliseconds>()}");
  t.Set(100ms);                                   // manual re-arm for a periodic tick
}
```

### Timer API

| Method | Meaning |
|---|---|
| `mutating void Set(Time duration)` | Arms a one-shot timer for `duration`. |
| `mutating void SetCyclic(Time period)` | Arms a repeating timer; first elapse after `period`. |
| `mutating void SetCyclic(Time firstDuration, Time period)` | First elapse after `firstDuration`, then every `period`. |
| `bool IsActive()` | Whether the timer is currently armed. |
| `mutating void Cancel()` | Stops an active timer. |
| `Time? TimeToElapse()` | Remaining time, `null` if the timer is not active. |
| `String GetName()` | Name of a global timer. |

`SetCyclic` takes two `Time` parameters in the two-argument form — **use named parameters** so the call reads unambiguously:

```capl2
t.SetCyclic(firstDuration: 100ms, period: 200ms);   // clear
// t.SetCyclic(100ms, 200ms);                        // which is which?
```

The `times` module adds timer accuracy monitoring: `SetAccuracyMonitoringActive(bool)` and `GetLastAccuracy()` (both `throws(TimerMonitoringException)`).

### `on cyclic_timer`

`on cyclic_timer <period>` creates and arms the timer implicitly — there is no `Timer` variable to declare and no re-arming to do. `this` is the internally created `Timer`.

```capl2
on cyclic_timer 1s {
  Write("The simulation time is {Time.Now.As<Seconds>()}");
}
```

Use `on cyclic_timer` for a plain periodic tick; use an explicit `Timer` when you need to start, cancel, re-arm or query the timer at runtime.

## Simulation time

`Time.Now` returns the current simulation time as a `units::Time` quantity (int64 nanoseconds). Convert with `As<Unit>()`.

```capl2
var seconds = Time.Now.As<Seconds>();
var ms      = Time.Now.As<Milliseconds>();
```

When a timer elapses, the **simulation** time is exactly the start time plus the interval. Real ("wall clock") time may differ because of jitter and delays. When comparing timings, be explicit about which of the two you mean.

## Common Mistakes

### Passing a bare number as a timer duration

```capl2
// WRONG — 100 is not a Time
on start { t.Set(100); }
```

```capl2
// RIGHT
on start { t.Set(100ms); }
```

Time intervals are typed quantities in CAPL 2. A bare integer has no unit, so the compiler rejects it — which is exactly the point: it prevents the classic "milliseconds vs. microseconds" bug.

### Using CAPL 1 timer syntax

```capl2
// WRONG — msTimer and setTimer() do not exist in CAPL 2
msTimer tick;
on start { setTimer(tick, 200); }
```

```capl2
// RIGHT
Timer tick = Timer();
on start { tick.Set(200ms); }
```

CAPL 2 has a single `Timer` class with methods; the unit lives in the argument, not in the type name.

### Expecting `on cyclic_timer` to need re-arming

```capl2
// WRONG — the implicit timer already repeats
on cyclic_timer 1s {
  DoWork();
  this.SetCyclic(1s);      // double-arming
}
```

```capl2
// RIGHT
on cyclic_timer 1s {
  DoWork();
}
```

`on cyclic_timer` arms and re-arms its timer automatically; touching it in the handler only creates a second schedule.

### `await` in a handler that is not `async`

```capl2
// WRONG — await requires an async context
on key 'n' {
  var r = await Timeout() for 100ms;
}
```

```capl2
// RIGHT
async on key 'n' {
  var r = await Timeout() for 100ms;
}
```

Only `async` handlers, `async` functions and test cases may wait; the compiler rejects `await` anywhere else.

### Registering handlers dynamically

```capl2
// WRONG — not available in the current version
on key '1' {
  on can::frame ExampleNode::ExampleFrame += MyFrameHandler;
}
```

```capl2
// RIGHT — declare the handler statically and gate it with a flag
bool gEnabled = false;

on key '1' { gEnabled = true; }

on can::frame ExampleNode::ExampleFrame {
  if (!gEnabled) { return; }
  // ...
}
```

Dynamic `+=` / `-=` handler registration is documented but **not yet implemented**; static handlers are the only working form.

### Relying on the order of two handlers for the same event

```capl2
// WRONG — assumes the first handler runs before the second
int64 gState = 0;
on start { gState = 1; }
on start { Write("state is {gState}"); }   // may print 0
```

```capl2
// RIGHT — put ordered work into one handler
on start {
  gState = 1;
  Write("state is {gState}");
}
```

Multiple handlers for one event are allowed, but their relative order is explicitly unspecified.
