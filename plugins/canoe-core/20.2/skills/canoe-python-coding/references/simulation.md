# Application Models

Application Models simulate behavior in CANoe. Python scripts can be used to program application models in CANoe. Specify a Python script in the communication setup as a new application model.

## Via CANoe MCP

Query application models at `Simulation/CommunicationSetup/ApplicationModels` using `CANoe_Configuration_GetMetadata` or `CANoe_Configuration_GetDetails`. To add a new application model, use the `Add(name, filePath)` function at the same path.

## Script Structure

The script of an application model must contain exactly one class that has the vector.canoe.measurement_script decorator. The constructor required for the class is created implicitly.

At runtime this class is instantiated by CANoe and its event procedures are registered automatically. It has some lifecycle hooks that you can implement.

```python
import vector.canoe

@vector.canoe.measurement_script
class sample:
    def initialize(self):
        pass

    def start(self):
        pass

    def stop(self):
        pass

    def shutdown(self):
        pass
```

## Event Procedures

React to events using decorators within the measurement script class:

```python
import vector.canoe

@vector.canoe.measurement_script
class sample:
    @vector.canoe.on_key("a")
    def key_a_pressed(self, char: str):
        vector.canoe.write(f"Key {char} pressed")
```

## Timer

To trigger delayed tasks, use `vector.canoe.Timer(time_in_s, callback, period_in_s=0)` or `vector.canoe.MsTimer(time_in_ms, callback, period_in_ms=0)`. Start with `timer.start()`, stop with `timer.cancel()`. The callback runs in CANoe's main measurement thread. Both also accept `args`/`kwargs` for the callback.

Pass a non-zero `period` to make the timer **cyclic** (fires repeatedly until `cancel()`). With `period=0` (default) it's single-shot; to repeat, call `timer.start()` again inside the callback.

The timer cannot be started in the `initialize` method, only in the `start` method or later.