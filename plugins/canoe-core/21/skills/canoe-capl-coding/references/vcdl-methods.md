# vCDL Methods

Calling vCDL methods from CAPL, and handling method lifecycle events on the provider and consumer sides. For declarations and member access, see `vcdl-declarations.md`. For value-change listeners, see `vcdl-listeners.md`.

## Decision: which call, where do I read the result?

| I want to... | Use | Result read from |
|---|---|---|
| Call + block until the answer, then use the return | `Call` (sync) | the return value of `Call` itself |
| Call without blocking, handle the answer in a sim event | `CallAsync` (async) | `this.Result` in `on fct_returned`, or `cco.Result` once returned |
| Call without blocking, handle the answer inline | `CallAsync(..., delegate(...))` | `cco.Result` inside the callback |
| Send physical (phys-encoded) arguments | `Call_Phys` / `CallAsync_Phys` | same as the impl variant above |
| Set the return value as the provider | `on fct_called`, set `this.Result` | n/a (you produce it) |

You can only call methods you **consume**. Source: `distObjMethodRef::Call` / `CallAsync`.

Return type decides what you can read back:

| Method return type | `Call` (sync) gives you | `Result` selector |
|---|---|---|
| non-`void` | the return value (assign it directly) | valid -- holds the same value |
| `void` | nothing (do not assign the call) | does not exist (the return type is `void`) |

`out`/`inout` parameters still pass values back regardless of the return type: read them through the call context (`this.<param>` in a handler, or `cco.<param>`), not through the return value. Source: `callContext` selector `Result` ("if the function return type is not void").

```vcdl
namespace MyNamespace
{
    [Binding="Abstract"]
    interface MyInterface
    {
        provided method double processData(int value, double values);
        consumed method void processResult(double result);
    }
    MyInterface myObject;
    reverse<MyInterface> myReverseObject;
}
```

The `reverse<>` keyword inverts `provided` and `consumed`, so `myReverseObject` consumes `processData` and provides `processResult`.

## Method calls: consumer side

`Call` (sync) returns the method's return value **directly** -- it is NOT a `callContext`. `CallAsync` (form 1) returns a `callContext` whose `Result` is valid only after the answer comes back. Both take in/inout/out args as lvalues; arguments use `impl` encoding.

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
void callSync()
{
    double input;
    double result;

    // CORRECT -- sync Call returns the value directly; assign it to the return type
    result = MyNamespace::myReverseObject.processData.Call(0, input);
    write("result = %g", result);

    // WRONG -- Call does NOT return a callContext; cco.Result is not how you read a sync return
    // callContext MyNamespace::myReverseObject.processData cco;
    // cco = MyNamespace::myReverseObject.processData.Call(0, input);
}

void callAsyncForm1()
{
    int     input1;
    double  input2;
    callContext MyNamespace::myReverseObject.processData cco;

    // CORRECT -- form 1 returns a callContext; do NOT read cco.Result yet (call not yet returned)
    cco = MyNamespace::myReverseObject.processData.CallAsync(input1, input2);
    // WRONG -- cco.Result here is invalid; the answer has not returned (State is still eCALLSTATE_INITIAL)
    // result = cco.Result;
}
```

Read the async result either in `on fct_returned` (sim programs), via `TestWaitForAnswer` (test procedures), or in a callback (`CallAsync` form 2):

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
void callAsyncForm2()
{
    // CORRECT -- form 2 takes a delegate run when the return arrives; cco.Result IS valid inside it
    MyNamespace::myReverseObject.processData.CallAsync(1, 2.0,
        delegate(callContext MyNamespace::myReverseObject.processData cco)
        {
            write("result = %g", cco.Result);
        });
}
```

## Method lifecycle events: provider and consumer

```vcdl
version 2.0;

namespace MyNamespace
{
  [Binding="Abstract"]
  interface MyInterface
  {
    provided method int myFunction(int inputValue);
  }

  MyInterface providerObject;
  reverse<MyInterface> consumerObject;
}
```

| Event | Side | When |
|---|---|---|
| `on fct_called <ns>::<providerObject>.<m>` | Provider | Provider handles the call; this is where you compute `this.Result` |
| `on fct_calling <ns>::<providerObject>.<m>` | Provider | Just before provider runs |
| `on fct_returning <ns>::<providerObject>.<m>` | Provider | Just before the return is sent back |
| `on fct_returned <ns>::<consumerObject>.<m>` | Consumer | Consumer receives the result |
| `on any_fct_called <ns>::<interface>.<m>` | Provider | Any provided/internal instance |
| `on any_fct_calling <ns>::<interface>.<m>` | Provider | Any provided/internal instance |
| `on any_fct_returning <ns>::<interface>.<m>` | Provider | Any provided/internal instance |
| `on any_fct_returned <ns>::<interface>.<m>` | Consumer | Any consumed/internal instance |

The two families have **different targets and a different selector model**:

| | Target | Read params / result | Which object fired |
|---|---|---|---|
| `on fct_*` (object-specific) | an object endpoint (`<ns>::<obj>.<m>`) | `this.<param>` / `this.Result` directly | the named object |
| `on any_fct_*` (any instance) | an interface method (`<ns>::<interface>.<m>`) | `this.context.<param>` / `this.context.Result` | `this.object` (a `distObjRef<T>`) |

`this.Result` belongs to the object-specific `on fct_*` form only; in `on any_fct_*` the call context is reached through `this.context`. Source: `on any_fct_called` / `on any_fct_returned` (selectors `object` + `context`).

Object-specific (provider sets the return, consumer reads it):

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
on fct_called MyNamespace::providerObject.myFunction
{
    this.Result = 2 * this.inputValue;
}

on fct_returned MyNamespace::consumerObject.myFunction
{
    write("got result: %d", this.Result);
}
```

Any-instance (one handler for every object derived from the interface):

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
on any_fct_called MyNamespace::MyInterface.myFunction
{
    // CORRECT -- params via this.context, calling object via this.object
    write("myFunction called on %s with %d", this.object.Path, this.context.inputValue);
}

on any_fct_returned MyNamespace::MyInterface.myFunction
{
    write("returned on %s: %d", this.object.Path, this.context.Result);
}
```

For `on fct_*` use `this.<parameterName>` to read input arguments and `this.Result` to set the return value (provider side only).

## The callContext object

A `callContext` holds the data of one method call (parameters, return value, state). Declare it typed to a method: `callContext <ns>::<obj>.<method> cco;`. Source: `callContext` object.

| Selector | Type | Read/Write |
|---|---|---|
| `Result` | return type | provider sets it; consumer reads it after return |
| `<paramName>` | param type | in-params: not writable once returned; out-params: not readable until returned |
| `State` | enum | read only -- `eCALLSTATE_INITIAL` / `_CALLED` / `_RETURNED` / `_DISCARDED` |
| `Side` | enum | read only -- `eCOSIDE_CONSUMER` / `eCOSIDE_PROVIDER` |
| `ReqID` | int64 | read only -- matches a reply to its call when several are outstanding |
| `Consumer` / `Provider` | char[] | read only -- names of the endpoints |
| `CallTime` / `ReturnTime` | int64 | read only -- simulation time in ns |

Provider vs consumer access differs by side and `State`: the provider produces `this.Result` in `on fct_called`; the consumer reads `this.Result` in `on fct_returned` (see the lifecycle example above). The target must match the event's required side -- `fct_called` / `fct_calling` / `fct_returning` take a **provider-side** endpoint combination, `fct_returned` takes a **consumer-side** one (Source: `on fct_called` / `on fct_returned` `<function>` parameter). A wrong-side target is invalid (non-matching), not a tolerated handler:

```capl
// WRONG -- fct_called requires a provider-side endpoint; the consumer object never serves the call
// on fct_called MyNamespace::consumerObject.myFunction { ... }
// WRONG -- setting this.Result on the consumer side; only the provider produces it
```

## Async result timing and deferred answers

A `cco` from `CallAsync` reaches `Result` only once `State == eCALLSTATE_RETURNED`. Reading `cco.Result` right after the call (still `eCALLSTATE_INITIAL`) yields no valid answer. Wait for `on fct_returned`, a `CallAsync` callback, or (in test procedures) `TestWaitForAnswer`.

A provider that cannot answer immediately controls *when* the answer is sent. Source: `callcontext::DeferAnswer` / `ReturnCall` / `SetTimeToAnswer`.

| Method | Effect |
|---|---|
| `this.SetTimeToAnswer(ms)` | return this call automatically after `ms` milliseconds |
| `this.DeferAnswer()` | hold the answer indefinitely until you call `ReturnCall` |
| `cco.ReturnCall()` / `cco.ReturnCall(value)` | send the (deferred) answer now; equivalent to `SetTimeToAnswer(0)`. Even void methods must be answered |
| `cco.SetDefaultAnswer()` | fill `Result` and out-params with defaults |

To answer after the handler ends, stash the call context (a `callContext` variable, or `CreatePermanentHandle` / `FromHandle` / `ReleaseHandle` to survive across many calls):

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
variables
{
    callContext MyNamespace::providerObject.myFunction deferred;
}

on fct_called MyNamespace::providerObject.myFunction
{
    this.Result = 2 * this.inputValue;
    this.DeferAnswer();          // CORRECT -- do not answer yet
    deferred = this;             // keep the call context for later
}

on key 'r'
{
    deferred.ReturnCall();       // CORRECT -- now release the stored answer
}
```

Or answer after a fixed delay, no stashing needed (one provider handler -- do not combine with the deferred form above for the same endpoint):

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
on fct_called MyNamespace::providerObject.myFunction
{
    this.Result = 2 * this.inputValue;
    this.SetTimeToAnswer(10);    // CORRECT -- answer is sent 10 ms later
}
```

## Physical-value calls: Call_Phys / CallAsync_Phys

`Call_Phys` and `CallAsync_Phys` behave exactly like `Call` / `CallAsync` but expect arguments in **phys** encoding instead of `impl`. Same return shapes: `Call_Phys` returns the value directly; `CallAsync_Phys` form 1 returns a `callContext`, form 2 takes a callback. Source: `distObjMethodRef::Call_Phys` / `CallAsync_Phys`.

```capl
// requires: loaded vCDL namespace MyNamespace (Distributed-Object context)
void callPhys()
{
    double result;
    // CORRECT -- phys-encoded arguments; sync variant returns the value directly
    result = MyNamespace::myReverseObject.processData.Call_Phys(1, 2.0);
}
```

## Common Mistakes

### Calling from the wrong side

You can only call methods you **consume**. In the example above, `myObject` provides `processData` — you cannot call it from the providing side. Use the `reverse<>` object to call it.

**WRONG**:
```capl
callContext MyNamespace::myObject.processData cco;
cco = MyNamespace::myObject.processData.Call(1, 2.0);  // myObject provides this — cannot Call
```

**RIGHT**:
```capl
callContext MyNamespace::myReverseObject.processData cco;
cco = MyNamespace::myReverseObject.processData.CallAsync(1, 2.0);  // myReverseObject consumes it
```

### `callContext` type must match the exact method

`callContext` is typed to a specific method by its full qualified path. You cannot reuse the same `callContext` variable for a different method.

### `on fct_called` is the only place to set `this.Result`

This is the provider-side handler where you compute and assign the return value. Setting `this.Result` anywhere else (e.g., `on fct_returning`) has no effect.

```capl
on fct_called MyNamespace::providerObject.myFunction
{
    this.Result = 2 * this.inputValue;  // only valid location for setting Result
}
```

### `any_fct_*` context access

In `any_fct_*` handlers, use `this.object.Path` to identify which instance fired — the same pattern as `any_value_change`. Method parameters remain accessible as `this.<paramName>` and `this.Result`.
