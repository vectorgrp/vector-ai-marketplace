# Error Handling

CAPL 2 distinguishes sharply between things you are expected to handle and things that mean the program is wrong. Pick the right mechanism before writing any error path.

| Kind of "error" | Mechanism | Effect |
|---|---|---|
| Condition outside the programmer's control (file unreadable, network down) | **exception** | catch it, or declare `throws` |
| Programming error (unwrapping an empty optional, bad index, overflow) | **abort** | current handler / test case aborted; test report shows "error in test system"; measurement continues |
| System condition preventing execution (out of memory) | **abort** | as above, **and** the measurement is stopped |
| Erroneous behaviour of the system under test | *not* an error | that is what the test is detecting — report a verdict |
| A lookup that may legitimately find nothing | *not* an error | return an **optional** or an enum value |

The last row matters: do not throw when "not found" is a normal outcome. `Find`, `LookupSignal`, `TimeToElapse` and friends all return optionals for exactly this reason.

## Exceptions

An exception is a type implementing `IException`. Throwing is implemented internally as an early return with a special value, so exceptions are fast and **do not hurt real-time performance**.

```capl2
int32 ReadValueFromFile(String fileName) throws
{
   var f = TextFile(Path(fileName), FileMode.Read, Codepage.UTF8);
   var s = f.ReadLine();
   return int32.Parse(s!);
}

void ReadValues()
{
    try {
        int32 value1 = ReadValueFromFile("file1.txt");
        int32 value2 = ReadValueFromFile("file2.txt");
        Write("The sum is {value1 + value2}.");
    }
    catch (IOException ex1) {
        Write("Could not read a file: {ex1.Message()}");
    }
    catch (ParseException ex2) {
        Write("Invalid value in a file: {ex2.FailedString}");
    }
}
```

`catch` takes a **pattern**, so `catch (_)` is the catch-all and `where` conditions are available (see `optionals-and-pattern-matching.md`).

### Declaring that a function throws

| Form | Meaning |
|---|---|
| `throws` | the function may throw any exception |
| `throws(SomeType)` | the function may throw only `SomeType` |

The compiler **checks** that every possible exception is either caught or declared; otherwise you get a warning. Ways to satisfy it:

- catch the exception locally;
- mark the function/handler/test case `throws`;
- call with `try!` — "I know it can throw, propagate the abort if it does";
- call with `try?` — turn the exception into `null`.

```capl2
void ReadOneValue()
{
    int32? value = try? ReadValueFromFile("file1.txt");   // null if it threw
    if (value != null) Write("The value is {value}");
    else Write("Could not read value from file1.txt");

    int32 value2 = try! ReadValueFromFile("file2.txt");   // suppress the warning
}
```

`try?` changes the expression's type into the corresponding optional. An uncaught exception at runtime aborts the current handler or test case.

## Defining your own exceptions

### Class-based

```capl2
class StimulationStoppedException : IException {
  public String Message() => "Stop Stimulation Loop";
}

throw StimulationStoppedException();
```

### Enum-based (cheapest)

When no extra information travels with the error, extend an enum with `IException`:

```capl2
enum FileValueException {
    IOError,
    MissingValue,
    InvalidValue
}

extend FileValueException : IException {
  public String Message() {
    return switch (this) {
      case IOError      => "Could not read file";
      case MissingValue => "Missing value in file";
      case InvalidValue => "Invalid value in file";
    };
  }
}

String? ReadLineFromFile(String fileName) throws(FileValueException)
{
  try {
    var f = TextFile(Path(fileName), FileMode.Read, Codepage.UTF8);
    return f.ReadLine();
  } catch (IOException) {
    throw FileValueException.IOError;
  }
}

int32 ReadValueFromFile(String fileName) throws(FileValueException)
{
  var s = ReadLineFromFile(fileName);
  if (s == null) throw FileValueException.MissingValue;
  var v = try? int32.Parse(s!);
  if (v == null) throw FileValueException.InvalidValue;
  return v!;
}
```

Note the pattern: catch the low-level exception at the boundary and re-throw your own domain error, so callers see one exception type.

## Exceptions in constructors

A constructor may throw. Properties that were already initialized are destroyed on the way out.

```capl2
class B {
    A a1;
    A a2;
    public init() throws {
        Write("init B");
        a1 = A(1);
        throw AnException();     // a1 is destroyed, a2 was never constructed
    }
}
```

Destructors (`deinit`) may **not** be declared `throws`; an uncaught exception in a destructor aborts the program.

## Exception types in the runtime library

| Type | Module | Thrown by |
|---|---|---|
| `IException` | `core::error` (auto) | interface all exceptions implement |
| `IOException`, `FileException` | `io` | file operations |
| `ParseException` (`FailedString`, `ParseError`) | `core::string` (auto) | `Parse` |
| `InvalidEncodingException` | `core::string` (auto) | `String.Decode` |
| `KeyNotFoundException` | `core::map` (auto) | map lookups |
| `WaitException` | `core::future` (auto) | waiting on a future |
| `TestException` | `testing::waitfunctions` | classic `WaitFor*` functions |
| `SysvarCastError`, `SignalCastError`, `FrameCastError` | `sysvar`, `signal`, `can` | failed downcasts |
| `BusContextException` | `utils` | bus context lookup |
| `TimerMonitoringException` | `times` | timer accuracy monitoring |
| `ChangeInfoDisabled`, `DynamicDOError`, `BlueprintError` | `distobj` (auto) | distributed-object operations |

## Deliberate aborts and assertions

`core::error` is auto-imported and provides:

| Function | Effect |
|---|---|
| `never Abort(String message)` | abort execution with a message |
| `never Todo(String todoMessage = "")` | abort with "not yet implemented" |
| `void Assert(bool condition)` / `Assert(bool condition, String message)` | abort if the condition is false |

Use these for invariants that must hold — not for conditions a caller could reasonably hit.

## Common Mistakes

### Throwing for a normal "not found"

```capl2
// WRONG — absence is an expected outcome
Signal LookupOrThrow(String name) throws {
  var s = LookupSignal(name);
  if (s == null) throw NotFoundException();
  return s!;
}
```

```capl2
// RIGHT — return an optional
Signal? Lookup(String name) => LookupSignal(name);
```

Exceptions are for conditions that prevent the function from doing its job; a lookup that may legitimately find nothing should say so in its return type.

### Ignoring the "may throw" warning instead of handling it

```capl2
// WRONG — silences nothing; the exception still aborts the handler
on key 'r' {
  var v = ReadValueFromFile("file1.txt");
}
```

```capl2
// RIGHT — pick one deliberately
on key 'r' {
  var v = try? ReadValueFromFile("file1.txt");
  if (v == null) { Write("read failed"); return; }
}
```

The compiler warns because the exception is unhandled; `try?`, `try!`, a local `catch` or a `throws` marker each express a different, explicit decision.

### Expecting an abort to be catchable

```capl2
// WRONG — unwrapping an empty optional aborts; it is not an exception
try {
  var v = maybeValue!;
} catch (_) {
  Write("recovered");     // never runs
}
```

```capl2
// RIGHT — test before unwrapping
if (maybeValue is int64 v) { Use(v); }
else { Write("no value"); }
```

Programming errors abort the handler or test case by design; only exceptions travel through `catch`.

### Declaring a destructor `throws`

```capl2
// WRONG
class A { deinit throws { CloseOrThrow(); } }
```

```capl2
// RIGHT
class A { deinit { try? CloseOrThrow(); } }
```

Destructors run during teardown where there is no caller to receive an exception, so `throws` is forbidden and an escaping exception aborts the program.

### Catching a broad type before a specific one

```capl2
// WRONG — the catch-all swallows everything, the specific handler is dead code
try { ReadFile(path); }
catch (_) { Write("failed"); }
catch (IOException e) { Write(e.Message()); }
```

```capl2
// RIGHT — most specific first
try { ReadFile(path); }
catch (IOException e) { Write(e.Message()); }
catch (_) { Write("failed"); }
```

`catch` clauses are patterns tested in order, with the same first-match semantics as `switch`.
