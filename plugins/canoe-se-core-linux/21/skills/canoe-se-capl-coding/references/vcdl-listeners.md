# vCDL Listeners

Event-driven handlers that fire when vCDL fields change or are written. For declarations and member access, see `vcdl-declarations.md`. For method calls and lifecycle events, see `vcdl-methods.md`.

## Decision table: how to read the value inside a handler

The token differs between a specific (`on value_*`) and an any-instance (`on any_value_*`) handler. Pick the row by handler kind and value shape. Never write bare `this` for the value.

| Handler kind | Value shape | Read the value with | Originating object |
|---|---|---|---|
| `on value_change` / `on value_update` | scalar field | `$this` | (n/a -- target is fixed) |
| `on value_change` / `on value_update` | scalar field, physical | `$this.phys` | (n/a) |
| `on value_change` / `on value_update` | struct member | `$this.<member>` | (n/a) |
| `on value_change` / `on value_update` | struct member, physical | `$this.<member>.phys` | (n/a) |
| `on any_value_change` / `on any_value_update` | interface-level field | `$this.value` | `this.object` (path: `this.object.Path`) |
| `on any_value_change` / `on any_value_update` | struct in interface field | `$this.value.<member>` | `this.object` |

Key: specific handler -> `$this` (no `.value`); any handler -> `$this.value` plus `this.object`. `this.object` is a `distObjRef<T>` (read-only selectors `Path`, `IsValid`). Source: CANoe help "on value_change", "on value_update", "on any_value_change".

## Listening to a specific object

Use `on value_change` (fires when the value actually changes) or `on value_update` (fires on every write). No other variants for a specific object.

```vcdl
version 2.0;

namespace MyNamespace
{
  struct DataStruct
  {
      int memberA;
      int memberB;
  }

  [Binding="Abstract"]
  interface MyInterface
  {
    provided field int myProvidedVariable = 0;
    provided data DataStruct myProvidedStruct;
  }

  MyInterface objectA;
}
```

```capl
// requires: DO-enabled vCDL setup (loaded namespace MyNamespace); does not compile in a contextless CANalyzer profile
on value_change MyNamespace::objectA.myProvidedVariable
{
    write("value: %d", $this);
}

on value_change MyNamespace::objectA.myProvidedStruct.memberA
{
    write("struct memberA: %d", $this);
}

on value_update MyNamespace::objectA.myProvidedStruct
{
    write("struct updated: %d, %d", $this.memberA, $this.memberB);
}
```

### value_change vs value_update

- `on value_change` fires only when the value actually differs from the previous one. `on value_update` fires on **every** write, even if the new value equals the old. Pick `value_update` when you must react to every refresh (e.g. heartbeat/keep-alive writes); pick `value_change` to react only to transitions.
- Struct/array targeting rule: a struct or array value is updated **as a whole**. When any one member changes, the handlers for **all** its members fire. Prefer a single handler on the whole struct over one handler per member. Source: CANoe help "on value_update".

Inside these handlers:
- `$this` is the value of the field targeted by the event.
- If the field is a struct, `$this.<member>` reaches members.
- Physical (scaled) value: append `.phys` -- `$this.phys` for a scalar field, `$this.<member>.phys` for a struct member. Without `.phys` you get the raw value. Source: CANoe help "on value_change" (Example: `$this.x.phys`).
- To read or write a member value **outside** any listener, use the `$`-prefixed path instead: `$<Ns>::<Object>.<Member>` (e.g. `$TrafficNamespace::firstCar.speed = 30;`). Bare `<Ns>::<Object>.<Member>` without `$` is not a value. (Full member-access rules: see `vcdl-declarations.md`.)

```capl
// CORRECT form is the canonical specific handler shown above (scalar value is $this; no .value).

// WRONG -- bare this is the event object, not the value
// on value_change MyNamespace::objectA.myProvidedVariable
// {
//     write("value: %d", this);   // does not yield the value
// }

// WRONG -- $this.value is the any_ form; in a specific handler there is no .value
// on value_change MyNamespace::objectA.myProvidedVariable
// {
//     write("value: %d", $this.value);
// }
```

## Listening to all objects of an interface

For "any instance," prefix with `any_`:

```vcdl
version 2.0;

namespace MyNamespace
{
  struct DataStruct
  {
      int memberA;
      int memberB;
  }

  interface MyInterface
  {
    internal field int myProvidedVariable = 0;
    internal data DataStruct myProvidedStruct;
  }

  MyInterface objectA;
  MyInterface objectB;
}
```

```capl
// requires: DO-enabled vCDL setup (loaded namespace MyNamespace); does not compile in a contextless CANalyzer profile
on any_value_change MyNamespace::MyInterface.myProvidedVariable
{
    write("from %s: %d", this.object.Path, $this.value);
}

on any_value_update MyNamespace::MyInterface.myProvidedStruct
{
    write("from %s: %d, %d", this.object.Path, $this.value.memberA, $this.value.memberB);
}
```

Inside `any_` handlers:
- `$this.value` holds the new value (note the `.value`; it differs from the specific form).
- `this.object` is the originating instance; `this.object.Path` gives a usable identifier.
- An `any_` signature targets interface-level members/value sets, not arbitrary struct submembers. Defined sub-selectors (e.g. `MyInterface.myData.SubscriptionState`) ARE addressable; an arbitrary struct submember like `.myProvidedStruct.memberA` is not. To inspect a struct, take the field and drill in via `$this.value.<member>`. Source: CANoe help "on any_value_change"/"on any_value_update" ("sets are defined by the DO interface members, e.g. `SomeInterface.SomeData`, `SomeInterface.SomeData.SubscriptionState`").

```capl
// CORRECT form is the canonical any_ handler shown above (new value is $this.value, source is this.object.Path).

// WRONG -- arbitrary struct submember cannot be targeted in an any_ signature (use a defined member/value set)
// on any_value_change MyNamespace::MyInterface.myProvidedStruct.memberA
// {
//     write("%d", $this.value);   // signature rejected -- drill in with $this.value.memberA on the field instead
// }

// WRONG -- bare $this (no .value) in an any_ handler is not the value
// on any_value_change MyNamespace::MyInterface.myProvidedVariable
// {
//     write("%d", $this);
// }
```

## Monitoring objects (brief)

A `[Monitoring]` object passively observes traffic. Use `on any_monitored_value_change` / `on any_monitored_value_update` to react at the monitoring object; same body shape as the plain `any_` handlers (`$this.value`, `this.object.Path`), except `this.object` is a `monitoringDistObjRef<T>`. Signature example: `on any_monitored_value_change MyNamespace::MyInterface.myMember`. Source: CANoe help "on any_monitored_value_change" / "on any_monitored_value_update" (Distributed Objects). For monitoring-object declarations and lookup (`lookupMonitoringDistObj`), see `vcdl-declarations.md`.


## Common Mistakes

### `$this` vs `$this.value` in `any_` handlers

The most common error when switching from specific-object handlers to `any_` handlers is using bare `$this` instead of `$this.value`.

**WRONG** (bare `$this` in an `any_` handler):
```capl
on any_value_change MyNamespace::MyInterface.myProvidedVariable
{
    write("value: %d", $this);  // compile error or silent wrong value
}
```

**RIGHT**:
```capl
on any_value_change MyNamespace::MyInterface.myProvidedVariable
{
    write("value: %d", $this.value);
}
```

The asymmetry exists because `any_` handlers carry extra context: `$this` becomes a context object (`.value` for the value, `.object.Path` for the originating instance). In specific-object handlers `$this` IS the value directly. The rule is: if you see `any_` in the handler name, always write `$this.value`.
