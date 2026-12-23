# Application Models

Application Models simulate behavior in CANoe. Python scripts can be used to program application models in CANoe. Specify a Python script in the communication setup as a new application model.

## Via CANoe MCP

Query application models at `Simulation/CommunicationSetup/ApplicationModels` using `Configuration_GetMetadata` or `Configuration_GetDetails`. To add a new application model, use the `Add(name, filePath)` function at the same path.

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

Pass a non-zero `period` to make the timer **cyclic** (fires first after the delay, then every period until `cancel()`) — use this for fixed cycles. With `period=0` (default) it's single-shot. Delay and period are fixed at construction; for a **varying** cycle create and start a new timer with the next delay inside the callback.

Create the timer in `initialize`, start it in `start` (or later), and `cancel()` it in `stop`. A timer started in `initialize` raises no error but **never fires**. Restarting a single-shot timer with `start()` inside its own callback also works.

```python
@vector.canoe.measurement_script
class Model:
    def initialize(self):
        self.timer = vector.canoe.MsTimer(time_in_ms=50, callback=self.on_timer, period_in_ms=100)

    def start(self):
        self.timer.start()

    def stop(self):
        self.timer.cancel()

    def on_timer(self):
        ...
```