# timers.md

Before writing any timer code, call the documentation search MCP tool to verify the exact API. This file tells you what to search for, what version traps exist, and what the docs will not tell you.

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Cyclic attribute-based timer | `"OnTimer attribute"` |
| Controllable timer object | `"Timer class CANoe"` |
| Timer start stop | `"Timer Start Stop"` |
| Timer elapsed event | `"ElapsedEventArgs timer"` |

---

## Two Timer Patterns

### Pattern 1: `[OnTimer]` attribute - cyclic, always active
Active for the lifetime of measurement (simulation nodes / application models) or while the test is active (test modules). Cannot be started or stopped programmatically.

```csharp
[OnTimer(500)]
public void TimerElapsed()
{
    msg.Send();
}
```

### Pattern 2: `Timer` object - start/stop controlled
Use when the timer must be started or stopped in response to a condition.

**Namespace:** `Vector.Tools` - both `Timer` and `ElapsedEventArgs` live here. Do **not** use `System.Timers.ElapsedEventArgs`; the constructor expects `System.EventHandler<Vector.Tools.ElapsedEventArgs>`.

```csharp
// using Vector.Tools;  — required for Timer and ElapsedEventArgs
// using System;        — required for TimeSpan
Timer t = new Timer(TimeSpan.FromMilliseconds(250), TimerHandler);
t.Start();
// ... later:
t.Stop();
t.Dispose();

private void TimerHandler(object sender, ElapsedEventArgs e)
{
    // handler body
}
```

---

## Cross-Cutting Rules

### Choose the right pattern
- Fixed cyclic behavior for the whole measurement → `[OnTimer]`
- Timer that starts/stops based on logic → `Timer` object
- Using a `Timer` object for something that never stops is unnecessarily complex. Use `[OnTimer]`.

### `[OnTimer]` period is in milliseconds
The constructor argument is always milliseconds. There is no overload for seconds or other units.

---

## Version Traps

### `[OnTimer]` `bool` return is .NET 8+ only
- **Framework 4.x:** method must return `void`. A `bool` return type is a compile error.
- **.NET 8+:** method may return `bool`. Return `false` to stop the timer. Return `true` to keep it running.

```csharp
// .NET 8+ only — requires using System; for TimeSpan
[OnTimer(1000)]
public bool CalledEverySecondForTenSeconds()
{
    Output.WriteLine("Time is now " + Measurement.CurrentTime);
    return Measurement.CurrentTime < TimeSpan.FromSeconds(10);
}
```

---

## Common Mistakes

**1. Returning `bool` from `[OnTimer]` on Framework 4.x**
Compile error on Framework 4.x.

**2. Using `Timer` object when `[OnTimer]` is sufficient**
Adds unnecessary complexity. Use `[OnTimer]` for simple cyclic callbacks.

**3. Passing seconds instead of milliseconds**
`[OnTimer(1)]` fires every 1 millisecond, not every 1 second. Use `[OnTimer(1000)]` for 1 second.

**4. Using `System.Timers.ElapsedEventArgs` instead of `Vector.Tools.ElapsedEventArgs`**
The `Timer` class is in `Vector.Tools` and its callback delegate is `System.EventHandler<Vector.Tools.ElapsedEventArgs>`. Using `System.Timers.ElapsedEventArgs` causes `CS1503: cannot convert from 'method group' to 'EventHandler<Vector.Tools.ElapsedEventArgs>'`. Always declare the handler as `private void Handler(object sender, ElapsedEventArgs e)` with `using Vector.Tools;` in scope.
