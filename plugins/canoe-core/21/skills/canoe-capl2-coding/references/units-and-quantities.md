# Units and Quantities

Physical quantities are **types** in CAPL 2, not conventions. `100ms` is a `Milliseconds`, `23.0°C` is a `DegreeCelsius`, `2000rpm` is a `RevolutionsPerMinute`. Mixing them up is a compile error instead of a field bug. This file OWNS unit literals, the quantity/unit type model, conversions and `Time`. Physical vs. raw *values of simulation objects* (`.Phys`, `.Raw`) are covered here for the unit part and in `simulation-values.md` for the access part.

The `units` module is **auto-imported**, so `Time`, `Seconds`, `DegreeCelsius` and friends are available unqualified. The suffix functions live in sub-namespaces:

| Namespace | Contains |
|---|---|
| `units::si` | SI units: `ns`, `us`/`µs`, `ms`, `s`, `min`, `h`, `day`, `m`, `km`, `kg`, `g`, `K`, `°C`/`degC`, `Hz`, `kHz`, `l`, `N`, `rad`, `deg`/`°`, `A`, `V`, `Ω`/`Ohm`, `C`, … |
| `units::imperial` | `in`, `ft`, `yd`, `mi`, `lb`, `oz`, `°F`/`degF`, `mi/h`, `lbf`, … |
| `units::other` | `nmi`, `au`, `kn`, `arcmin`, `arcsec`, `rev`, **`rpm`** |

SI suffixes are usable out of the box; for the others add a `using namespace`:

```capl2
using namespace units::other;      // needed for the rpm suffix

on start {
  var target = 2000rpm;
}
```

## Unit literals

A unit literal is a normal numeric literal with a **unit suffix in place of a type suffix**. The base representation is `float64` for every quantity **except time**, which is `int64` nanoseconds.

```capl2
var u1 = 42s;          // Seconds        (integer literal + time unit)
var u2 = 123_456ns;    // Nanoseconds
var u3 = 3.14kg;       // Kilograms
var u4 = -2.0e-5m;     // Meters
var u5 = 23.0°C;       // DegreeCelsius  (non-ASCII suffixes are legal)
var u6 = 250ms;        // Milliseconds
```

Both ASCII and symbol spellings exist where applicable: `us` / `µs`, `degC` / `°C`, `Ohm` / `Ω`, `deg` / `°`, `m^2` / `m²`.

## Quantities vs. units

Two layers of types:

- A **quantity** stores the value in a fixed base unit: `Time` (nanoseconds), `Length` (meters), `Mass` (kilograms), `Temperature` (kelvins), `Frequency` (hertz), `Area`, `Volume`, `Velocity`, `Acceleration`, `Force`, `Angle`, `Charge`, `Current`, `Potential`, `Resistance`.
- A **quantity with a unit** pairs the quantity with a unit for display and conversion: `Seconds`, `Milliseconds`, `Kilometers`, `DegreeCelsius`, `RevolutionsPerMinute`, … (aliases for `TimeAs<SecondUnit>`, `LengthAs<KilometerUnit>` and so on).

An API parameter typed as the quantity (`Time`, `Length`) accepts any literal of that quantity regardless of unit — `t.Set(100ms)` and `t.Set(2s)` both satisfy `Set(Time)`.

All quantity types implement `IPrintable`, so `"{100ms}"` renders with the unit symbol. They also provide arithmetic operators and, where meaningful, inter-quantity operations (length / time = velocity).

## Converting

`As<Unit>()` converts a quantity to a specific unit:

```capl2
var seconds = Time.Now.As<Seconds>();
var ms      = Time.Now.As<Milliseconds>();
Write("The simulation time is {Time.Now.As<Seconds>()}");   // "... is 3s"
```

`Time` additionally exposes `Underlying`, the raw nanosecond count, and an `init(Time other)` constructor to build a `Time` from another time quantity.

## `Time` and simulation time

`units::Time` is the type of every timing API in CAPL 2 — timer durations, `await ... for <time>`, `DeferStop`, frame timestamps.

```capl2
Timer t = Timer();

on start {
  t.SetCyclic(firstDuration: 100ms, period: 200ms);
}

on can::frame Engine::EngineData {
  Write("received at {this.Time.As<Milliseconds>()}");
}

async on key 'w' {
  var r = await Timeout() for 5s;
}
```

`Time.Now` is the **simulation** time, which starts at 0 with the measurement. When a timer elapses the simulation time is exactly the arming time plus the interval; real time may deviate. Most of the time you want *differences* between two `Time` values, not the absolute value.

## Units on simulation values

System variables and signals that carry a unit or a linear encoding expose their physical value as a **typed quantity**:

```capl2
on sysvar_update Environment::RoomTemperature {
  var limitToStartFan = 23.0°C;
  if (this.Value.Phys > limitToStartFan) {
    FanControl::PrimaryFan.State = 1;
  }
}
```

- `.Phys` — the physical value **with** unit type (`DegreeCelsius`, `RevolutionsPerMinute`, …).
- `.PhysAsDouble` — the physical value **without** unit information.
- `.Raw` — the raw/implementation value, unit-free.

Which of these exist depends on whether the object has an encoding; see `simulation-values.md`.

## Common Mistakes

### Passing a bare number where a quantity is expected

```capl2
// WRONG
t.Set(100);
var r = await Timeout() for 5000;
```

```capl2
// RIGHT
t.Set(100ms);
var r = await Timeout() for 5s;
```

Time parameters have the type `Time`; an unsuffixed integer carries no unit and is rejected — which is the whole point of the unit system.

### Mixing two different quantities

```capl2
// WRONG — a length is not a time
var wrong = 5m + 100ms;
```

```capl2
// RIGHT — operate within one quantity, or use a defined inter-quantity operation
var distance = 5m + 20cm;
var speed = 100m / 10s;      // Velocity
```

Quantities are distinct types; only operations that are physically meaningful are defined between them.

### Comparing `.Phys` against a plain number

```capl2
// WRONG — Phys is a typed quantity, 23.0 is a double
if (this.Value.Phys > 23.0) { }
```

```capl2
// RIGHT — compare against a unit literal, or use PhysAsDouble
if (this.Value.Phys > 23.0°C) { }
if (this.Value.PhysAsDouble > 23.0) { }
```

`.Phys` carries the unit type; either give the literal its unit, or drop to `.PhysAsDouble` when you deliberately want the unitless value.

### Using a non-SI suffix without importing its namespace

```capl2
// WRONG — rpm lives in units::other
var target = 2000rpm;
```

```capl2
// RIGHT
using namespace units::other;
var target = 2000rpm;
```

Only the `units::si` suffixes are available unqualified; `units::imperial` and `units::other` need a `using namespace`.

### Assuming a time quantity is a floating-point value

```capl2
// WRONG — expects fractional nanoseconds to survive
var t = 0.5ns;
```

```capl2
// RIGHT — time has an integer nanosecond representation
var t = 1ns;                      // nanoseconds are the finest resolution
var halfMs = 500us;               // express sub-millisecond values in a smaller unit
```

Unlike every other quantity, `Time` is stored as a signed 64-bit **integer** number of nanoseconds — for performance and for compatibility with the CANoe time base. Nanoseconds are the finest resolution available.
