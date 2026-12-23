# Application Models

Application Models simulate behavior in CANoe. Python scripts can be used to program application models in CANoe. Specify a Python script in the communication setup as a new application model.

## Declaring an application model in SE

A Python application model is an `application-models:` entry in `venvironment.yaml` with a `.py` `file-path` (unlike `simulation-nodes:`, it has no `network-assignments` field):

```yaml
application-models:
  - file-path: my_model.py
```

Pin the Python interpreter globally, not per file (defaults to an automatically selected version >= 3.10.0 when omitted):

```yaml
global-settings:
  python:
    interpreter: "3.10.0"
```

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

`on_key` never fires in SE (headless, no keyboard) — never generate it. Use `on_change`/`on_update` on a system variable or distributed object member as the trigger instead:

```python
import vector.canoe
from application_layer import myNamespace

@vector.canoe.measurement_script
class sample:
    @vector.canoe.on_change(myNamespace.system_variables.Mode)
    def mode_changed(self):
        vector.canoe.write(f"Mode is {myNamespace.system_variables.Mode.copy()}")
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