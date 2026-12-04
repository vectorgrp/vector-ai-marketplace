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

**Finding the right segment names with the CANoe MCP server:** (signals live in network databases, not in the FunctionBus data model — the `canoe-symbol-lookup` skill's DataModel search does not find them; use the queries below instead)

- **Network name** — call `CANoe_Configuration_GetMetadata` with `dataPath: "Simulation/Networks"` → `items` list (e.g. `"CAN"`, `"Ethernet"`)
- **Node names** — call `CANoe_Configuration_GetMetadata` with `dataPath: "Simulation/Networks/<network>"` → `nodes.items` list
- **Database file path** — call `CANoe_Configuration_GetDetails` with `dataPath: "Simulation/Networks/<network>/dataBases/<dbName>"` → `file` field; open that `.dbc` / `.arxml` file to read message and signal names directly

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

You can also register callbacks at runtime with `register_signal_handler(signal_name: str, callback, on_update: bool)` and remove them with `unregister_signal_handler(signal_name: str, callback)`. If `on_update` is `True`, the handler is triggered on every update, otherwise only when the value changes.

For an example of signal access, see the `examples/application_module_signals.py` example belonging to the `examples/example.dbc` CAN database.
