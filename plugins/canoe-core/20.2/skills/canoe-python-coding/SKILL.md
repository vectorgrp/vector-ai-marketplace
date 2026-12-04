---
name: canoe-python-coding
description: Skill describing the CANoe Python API for interacting with CANoe through Python scripts, including simulating behaviour through application models and writing test cases.
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Python API

The CANoe Python API allows Python scripts to interact with CANoe. Python code for this API is executed inside CANoe, not as a standalone script. CANoe provides the `vector.canoe` package automatically at runtime, and it also generates the `application_layer` package with code specific to the CANoe configuration. Never use internal APIs inside the generated packages, always use the public API as documented in this skill and the help.

There are two ways to use Python in CANoe:
- Application Model: Python scripts can simulate behavior in CANoe
- Test Cases: Python scripts can be used to define test cases

For both use cases, the API gives Python functionality to access Distributed Objects, System Variables, Signals and Defines. It also allows reacting to events in CANoe (e.g. signal changes, key presses) and to run asynchronous code without blocking the measurement.

## Routing Table

Use the reference files from this skill to look up how to use the API for different use cases:

| FILE | DESCRIPTION |
|---|---|
| [signal_access.md](references/signal_access.md) | Signal based communication |
| [distributed_objects_access.md](references/distributed_objects_access.md) | Distributed Object based communication |
| [sysvar_access.md](references/sysvar_access.md) | System variable access |
| [define_access.md](references/define_access.md) | Access to global defines |
| [simulation.md](references/simulation.md) | How to program application models for simulating behaviour |
| [testunits.md](references/testunits.md) | How to write test units in Python |

Examples:

| Use case | Reference file |
|---|---|
| Simulating behavior of distributed objects | Application Module: [application_module_do.py](examples/application_module_do.py) Communication Description: [example.vcdl](examples/example.vcdl) |
| Simulating signal based communication | Application Module: [application_module_signals.py](examples/application_module_signals.py) Communication Description: [example.dbc](examples/example.dbc) |
| Writing test units for a CANoe configuration | Test Unit: [test_unit.py](examples/test_unit_signals.py) (tests the node simulated by application_module_signals.py) |
| Writing test units for Distributed Objects | Test Unit: [test_unit.py](examples/test_unit_do.py) (tests the node simulated by application_module_do.py) |


## General Information

Python scripts are executed inside CANoe, so to run them you need to start a CANoe measurement first. Application Models are then started with the measurements, while test units are started seperately while the measurement is running. For logging, use `vector.canoe.write(msg: str)` to write messages to the CANoe log. Pythons built-in `print()` function also works. You can read the messages through the CANoe MCP Server with the `WriteWindow_GetMessages` function. You can also see unhandled exceptions and other errors through the Write Window after starting the measurement.

CAPL cannot call Python functions directly. To interoperate with CAPL or other languages, implement methods on distributed objects in Python and call them from the other language, or exchange data through system variables.

## Threading

It is very important to keep track how the python code is executed. The Python scripts with the CANoe events, the lifecycle hooks and the test cases run in the same process as the CANoe measurement. This means that a long running or blocking operation in the Python code can block the entire CANoe measurement. Blocking calls (sleep, join, etc.) must therefore be avoided.

### Asyncio

Never call `asyncio.run()` directly, as this will block the measurement. Instead, use `vector.canoe.asio.run` to run asyncio coroutines, which is a non blocking call. The asio function works like `asyncio.run()`, but runs the code in a background thread. All access to CANoe objects (signals, system variables, distributed objects) must be done through `await vector.canoe.asio.defer(function, **kwargs)` to ensure the function is run in CANoe's measurement thread, with the result from the function returned. If you do not need the result, `vector.canoe.asio.defer_no_wait(function, **kwargs)` triggers a function without waiting for the result.

```python
import vector.canoe.asio
import asyncio

async def async_task():
    await asyncio.sleep(1)
    # do work
@vector.canoe.measurement_script
class MyModel:
    @vector.canoe.on_key("a")
    def on_key_a(self, key):
        vector.canoe.asio.run(async_task())  # Non-blocking
        vector.canoe.write("on key a") # executes immediately
```

Use `vector.canoe.asio.defer()` to access CANoe objects from async code:

```python
async def async_func():
    await vector.canoe.asio.defer(set_distributed_object_value, value=42)
```

The `asio.run(...)` function returns an asyncio.AbstractEventLoop object, which can be used to call `call_soon_threadsafe` or `run_coroutine_threadsafe` for thread safe calls to the main thread from the async code:

```python
loop = vector.canoe.asio.run(async_task())
loop.call_soon_threadsafe(some_function)
asyncio.run_coroutine_threadsafe(some_coroutine(), loop)
```

### Wait for events with UserEvent

The `vector.canoe.threading.UserEvent` class is used for blocking waits in Python code without stopping the CANoe measurement.

> **Test-unit scope:** `UserEvent` and all wait functions from `vector.canoe.threading` are backed by Test Feature Set wait functions, which are only available in test modules/test units. In an application model they do not wait — they return `WaitingErrorCode.GENERAL_ERROR` immediately and CANoe logs "only available in test modules/test units" in the Write Window. In application models, use `vector.canoe.asio` or a `vector.canoe.Timer`/`MsTimer` instead.

It has a constructor without arguments and two methods:
- `set()`: trigger the event and unblock any waiting code
- `wait(time_out_ms: int) -> WaitingErrorCode`: block this Python execution flow until the event is triggered or the timeout occurs. While this Python method is waiting, the CANoe measurement and simulation continue running.

WaitingErrorCode is an IntEnum:
- CONSTRAINT_VIOLATION = -2
- EVENT_OCCURRED = 1
- GENERAL_ERROR = -1
- JOIN_ERROR = -3
- TIMEOUT = 0

**`wait_for_timeout`** is the non-blocking equivalent of `time.sleep()` — use it whenever you need to pause in test code without freezing the measurement (test modules/test units only, see above):
```python
from vector.canoe.threading import wait_for_timeout
wait_for_timeout(500)  # wait 500 ms
```

The `vector.canoe.threading` module also provides standalone wait functions for common patterns like waiting for a value to change or reach a specific value or range. See [testunits.md](references/testunits.md) for details.
