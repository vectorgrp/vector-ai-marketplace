---
name: canoe-medtech-se-python-coding
description: Skill describing the CANoe Python API for interacting with CANoe MedTech Server Edition through Python scripts, including simulating behaviour through application models, writing test units, and access to signals, system variables and distributed objects.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe Python API

The CANoe Python API allows Python scripts to interact with CANoe. Python code for this API is executed inside CANoe, not as a standalone script. CANoe provides the `vector.canoe` package automatically at runtime, and it also generates the `application_layer` package with code specific to the CANoe configuration. Never use internal APIs inside the generated packages, always use the public API as documented in this skill and the help.

There are two ways to use Python in CANoe:
- Application Model: Python scripts can simulate behavior in CANoe
- Test Units: Python scripts can define test cases, either **sequential** (`vector.canoe.tfs`, one case after another) or **concurrent** (`vector.canoe.tfs_concurrent`, event handlers running alongside a stimulation). See [test-units.md](references/test-units.md).

For both use cases, the API gives Python functionality to access Distributed Objects, System Variables, Signals and Defines. It also allows reacting to events in CANoe (e.g. signal changes, key presses) and to run asynchronous code without blocking the measurement.

## Routing Table

Use the reference files from this skill to look up how to use the API for different use cases:

| FILE | DESCRIPTION |
|---|---|
| [signal_access.md](references/signal_access.md) | Signal based communication (by name via `vector.canoe.signals`, or as objects via the generated `signals` package) |
| [distributed_objects_access.md](references/distributed_objects_access.md) | Distributed Object based communication |
| [sysvar_access.md](references/sysvar_access.md) | System variable access |
| [define_access.md](references/define_access.md) | Access to global defines |
| [simulation.md](references/simulation.md) | How to program application models for simulating behaviour |
| [test-units.md](references/test-units.md) | How to write sequential and concurrent test units in Python |

Examples:

| Use case | Reference file |
|---|---|
| Simulating behavior of distributed objects | Application Module: [application_module_do.py](examples/application_module_do.py) Communication Description: [example.vcdl](examples/example.vcdl) |
| Simulating signal based communication | Application Module: [application_module_signals.py](examples/application_module_signals.py) Communication Description: [example.dbc](examples/example.dbc) |
| Writing test units for a CANoe configuration | Test Unit: [test_unit_signals.py](examples/test_unit_signals.py) (tests the node simulated by application_module_signals.py) |
| Writing test units for Distributed Objects | Test Unit: [test_unit_do.py](examples/test_unit_do.py) (tests the node simulated by application_module_do.py) |

For anything not covered here, search the CANoe help through the Vector AI Knowledge Server (`vector-ai-knowledge` MCP server), and look up the exact names of generated symbols (namespaces, DOs, signals, enums, method parameters) in the generated packages in the `_PythonTypeLib_<configuration name>` folder next to the configuration, which CANoe (re)creates at measurement start and which you only read, never edit.


## General Information

Python scripts are executed inside the CANoe SE instance. For a test unit, `Execute_TestRun` builds and runs it in one call; for an application model, build with `Configuration_Build` and launch with `Instance_Launch` (see the `canoe-medtech-se-coding` agent's *Runtime validation* section for both). Either way, first load the `canoe-medtech-se-tests` skill and call `Project_Open({projectDir})` (leave out the optional `workspaceDir`: it defaults to `<projectDir>/.vector/mcp`, and one that is or contains the project folder is rejected), then `Configuration_Create({environment: <env: handle>, testUnits: [<tu: handles>], edition, scenario?})` once (`Build` and `Execute_TestRun` need a configuration; don't re-open the project between edits). Poll `Job_Wait({job, waitSeconds})` until `status` is `Ended`; on `outcome: "BuildFailed"` (in `build` or `testRun`) open each `buildFailures[].stderrFile`, which holds the compiler errors with file and line (`message` is only a one-line summary). For logging, use `vector.canoe.write(msg: str)` to write messages to the CANoe log — Python's built-in `print()` also works. Read them back, along with unhandled exceptions and other errors, from the instance's `writeLog` file once it has ended.

`on_key` never fires in SE (headless, no keyboard) — never generate it; use `on_change`/`on_update` on a system variable or distributed object member as the trigger instead.

CAPL cannot call Python functions directly. To interoperate with CAPL or other languages, implement methods on distributed objects in Python and call them from the other language, or exchange data through system variables. In the other direction, Python can call CAPL:
- **CAPL 2** (application models only): add the `.capl` file as a modeling library of the application model, `export` the function, and call it synchronously as `capl.<module>.<function>(...)` (`import capl`). Only int, float and string parameters/returns are supported, and a model can only call functions from the libraries it references itself.
- **CAPL 1** (test units only): call exported functions through the `capl_exports` package.

Further packages besides those in the routing table: `vector.canoe.measurement` (`get_current_time_in_ns()`, `get_start_time()`, `stop()`), `vector.canoe.attributes` (`get_attribute_value_<type>(entity, "Ns::Attr")` / `set_attribute_value_<type>(...)` for custom vCDL attributes), `vector.canoe.binding` (implement the transmission of DO members with `Binding="Python"`).

## Threading

It is very important to keep track how the python code is executed. The Python scripts with the CANoe events, the lifecycle hooks and the test cases run in the same process as the CANoe measurement. This means that a long running or blocking operation in the Python code can block the entire CANoe measurement. Blocking calls (sleep, join, `Queue.get()` without `block=False`, long `ctypes` library calls, etc.) must therefore be avoided. Because of the GIL, threads and asyncio only offload work from the measurement thread; they do not run Python in parallel. `multiprocessing` is not possible.

### Background threads (Python `threading`)

A thread other than the measurement thread must **never read** DO members, system variables or signals, and must not register handlers: any synchronous access raises an exception. It may only **write**, asynchronously, with a short non-deterministic delay:
- DO members / system variables: `member.set_async(value)`; for structs, `member.construct()` returns a default-initialized object to fill and pass to `set_async`.
- Members with an encoding: on system variables `set_async_phys(<phys value>)` / `set_async_impl(<impl value>)` convert as expected. On DO members they do not convert in CANoe 21: every `set_async*` variant (including plain `set_async`, unlike `=`) writes the passed value as the impl value. Compute the impl value yourself and use `set_async(...)` / `set_async_impl(...)`.
- Signals: `vector.canoe.signals.set_signal_value_async(name, value)` / `set_signal_raw_value_<type>_async(...)`, or `set_async_phys()` / `set_async_raw()` on a symbolic signal (1-bit signals need `True`/`False` as raw value). They return `None` and report no errors.

Pass everything the thread needs as arguments when you start it, or hand results back through a `queue.Queue` that a `Timer` callback polls with `get(block=False)` on the measurement thread.

### Asyncio

Never call `asyncio.run()` directly, as this will block the measurement. Instead, use `vector.canoe.asio.run` to run asyncio coroutines, which is a non blocking call. The asio function works like `asyncio.run()`, but runs the code in a background thread. All access to CANoe objects (signals, system variables, distributed objects) must be done through `await vector.canoe.asio.defer(function, **kwargs)` to ensure the function is run in CANoe's measurement thread, with the result from the function returned. If you do not need the result, `vector.canoe.asio.defer_no_wait(function, **kwargs)` triggers a function without waiting for the result.

```python
import vector.canoe.asio
import asyncio
from application_layer import myNamespace

async def async_task():
    await asyncio.sleep(1)
    # do work
@vector.canoe.measurement_script
class MyModel:
    @vector.canoe.on_change(myNamespace.system_variables.Mode)
    def mode_changed(self):
        vector.canoe.asio.run(async_task())  # Non-blocking
        vector.canoe.write("mode changed") # executes immediately
```

Use `vector.canoe.asio.defer(fn, *args, **kwargs)` to access CANoe objects from async code — this includes `vector.canoe.tfs.Report` calls, which raise `RuntimeError: CANoe APIs must be called from CANoe's main thread` when called directly in a coroutine:

```python
async def async_func():
    await vector.canoe.asio.defer(set_distributed_object_value, value=42)
```

To wait inside a coroutine for a value, `await vector.canoe.asio.value_change(member)` / `value_update(member)` return the new value.

The `asio.run(...)` function returns an asyncio.AbstractEventLoop object. Use it from measurement code (e.g. an event handler) to hand work **into** the event loop's background thread with `call_soon_threadsafe` or `run_coroutine_threadsafe`. The opposite direction (async code → measurement thread) is always `defer` / `defer_no_wait`:

```python
loop = vector.canoe.asio.run(async_task())
loop.call_soon_threadsafe(some_function)                  # runs on the event loop thread
future = asyncio.run_coroutine_threadsafe(some_coroutine(), loop)
# future.result() would block the measurement - don't call it on the measurement thread
```

### Wait for events with UserEvent

The `vector.canoe.threading.UserEvent` class is used for blocking waits in Python code without stopping the CANoe measurement.

> **Test-unit scope:** `UserEvent` and all wait functions from `vector.canoe.threading` are backed by Test Feature Set wait functions, which are only available in **sequential** test-unit code. In an application model they do not wait — they return `WaitingErrorCode.GENERAL_ERROR` immediately. In application models, use `vector.canoe.asio` instead, or a `vector.canoe.Timer` / `MsTimer` — both provided by the `vector.canoe` package. In concurrent test logic never block at all — react to events.

It has a constructor without arguments and two methods:
- `set()`: trigger the event and unblock any waiting code
- `wait(time_out_ms: int) -> WaitingErrorCode`: block this Python execution flow until the event is triggered or the timeout occurs. While this Python method is waiting, the CANoe measurement and simulation continue running.

`WaitingErrorCode` is an `IntEnum`: `EVENT_OCCURRED = 1`, `TIMEOUT = 0`, `GENERAL_ERROR = -1`, `CONSTRAINT_VIOLATION = -2`, `JOIN_ERROR = -3`, `INITIAL = -4`.

**`wait_for_timeout`** is the non-blocking equivalent of `time.sleep()` — use it whenever you need to pause in test code without freezing the measurement (test units only, see above):
```python
from vector.canoe.threading import wait_for_timeout
wait_for_timeout(500)  # wait 500 ms
```

The `vector.canoe.threading` module also provides standalone wait functions for common patterns like waiting for a value to change or reach a specific value or range. See [test-units.md](references/test-units.md) for details.
