# Accessing Signals


Use the static `vector.canoe.signals` API via `import vector.canoe.signals` to read and write signals, react to value changes, and query signal metadata such as description text. Signals are defined in databases within `Simulation/Networks/<NetworkName>/databases` in the configuration tree, for example as `.dbc` files for CAN networks.

For signal access, use a qualified name built from segments separated by `::`.
Use as many segments as needed to make the name unique — fewer is fine if there is no ambiguity:

| Form | Example |
|---|---|
| signal only | `AC_EnableRequest` |
| message :: signal | `AC_Command::AC_EnableRequest` |
| node :: message :: signal | `FrontZonalController::AC_Command::AC_EnableRequest` |
| network :: node :: message :: signal | `CAN::FrontZonalController::AC_Command::AC_EnableRequest` |

PDU-based networks follow the same pattern with a PDU name in place of the message name.

**Finding the right segment names with the CANoe MCP server:** (find a signal with the `canoe-medtech-symbol-lookup` skill; use the queries below to read its segments)

- **Network name** — call `Configuration_GetMetadata` with `dataPath: "Simulation/Networks"` → `items` list (e.g. `"CAN"`, `"Ethernet"`)
- **Node names** — call `Configuration_GetMetadata` with `dataPath: "Simulation/Networks/<network>"` → `nodes.items` list
- **Database file path** — call `Configuration_GetDetails` with `dataPath: "Simulation/Networks/<network>/dataBases/<dbName>"` → `file` field; open that `.dbc` / `.arxml` file to read message and signal names directly

Physical values (scaled engineering values, float-based API):

- `get_signal_value(signal_name: str) -> float | None`
- `set_signal_value(signal_name: str, value: float) -> bool`

Raw values (unscaled, type-specific API):

- `get_signal_raw_value_[type](signal_name: str) -> [type] | None`
- `set_signal_raw_value_[type](signal_name: str, value: [type]) -> bool`

Use matching raw getter/setter functions for the concrete signal type. These are available:
- `bool`
- `int`
- `uint`
- `double`
- `string`
- `bytearray`

If the raw function does not match the signal type, read/write fails (return `None` for read and `False` for write).

Signal metadata helpers:

- `get_general_signal_type(signal_name: str) -> SignalType` where the result is `Invalid`, `DatabaseSignal`, or `ServiceSignal`.
- `get_signal_description_for_value(signal_name: str, value: int) -> str`
- `get_signal_value_for_description(signal_name: str, description: str) -> int | None`

Signal events with decorators:

- `on_signal_change(signal_name: str)`: triggered when the value changes.
- `on_signal_update(signal_name: str)`: triggered on every update, even when the value is unchanged.

```python
@vector.canoe.measurement_script
class MyModel:
    @vector.canoe.signals.on_signal_change("Bus::...::Name")
    def on_signal_change(self, value: float):
        vector.canoe.write(f"Signal changed: {value}")
```

You can also register callbacks at runtime with `register_signal_handler(signal_name: str, callback, on_update: bool)` and remove them with `unregister_signal_handler(signal_name: str, callback, on_update=None)` (`None` removes both registrations, `True`/`False` only the update/change one). If `on_update` is `True`, the handler is triggered on every update, otherwise only when the value changes.

**Pass a function, not a bound method:** inside a class register `type(self).my_handler`, never `self.my_handler`. A bound method is accepted without error but is **never invoked**.

From a background thread, write with `set_signal_value_async(...)` / `set_signal_raw_value_<type>_async(...)` (they return `None`, errors are not reported) — never read (see *Background threads* in SKILL.md).

For an example of signal access, see the `examples/application_module_signals.py` example belonging to the `examples/example.dbc` CAN database.

## Symbolic signals (`import signals`)

CANoe also generates the package `signals`, which exposes every database signal as a Python object. Prefer it for type safety, and whenever you need waits or the generic event handlers:

```text
signals.[(network | channel).][database.][node.][message.]signal
```

Each shortened path exists only if it is unique (the full path always exists); e.g. `signals.CAN1.CANBasic.Engine.EngineState.EngineSpeed`, `signals.EngineState.EngineSpeed`, `signals.EngineSpeed`. A signal that does not exist has no object, so a wrong path fails at attribute access instead of returning `None`.

| Property | Type | Meaning |
|---|---|---|
| `phys_value` | `float` | physical value (factor/offset applied) |
| `raw_value` | `bool`, `int`, `float`, `str` or `bytearray` | raw value; the type follows the signal's raw type — no type-specific function needed. A 1-bit signal is `bool`: assign `True`/`False`, an int raises `TypeError`. |
| `symb_value` | generated enum | value-table entry; only for signals with a value table |

```python
import vector.canoe
import signals

signals.EngineSpeed.phys_value = 2500.0
raw = signals.CAN1.EngineState.EngineSpeed.raw_value
# value-table enums are generated under signals, named after the value table
signals.EngineState.EngineRunning.symb_value = signals.VtSig_EngineRunning.Running

@vector.canoe.measurement_script
class MyModel:
    @vector.canoe.on_change(signals.EngineState.EngineRunning)
    def on_running_change(self, value: float):  # physical value
        vector.canoe.write(f"EngineRunning: {value}")
```

Signal objects use the same handlers as DO members and system variables: `@vector.canoe.on_change(signals.X)` / `@vector.canoe.on_update(signals.X)` (in `measurement_script` and `test_script` classes) or `register_on_change_handler` / `register_on_update_handler` on the object. The handlers receive the **physical value** as parameter. The `vector.canoe.threading` wait functions accept signal objects too (see test-units.md). From a background thread use `set_async_phys()` / `set_async_raw()`.
