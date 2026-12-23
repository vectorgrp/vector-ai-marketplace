
# Accessing Distributed Objects (DOs)

Access distributed objects through the generated `application_layer` API. Distributed objects are defined in vCDL files which are referenced at `Simulation/CommunicationSetup/DataSources` in the CANoe configuration tree. You need the canonical member path (`Ns1::Ns2::doName.member[i].subMember`) and its metadata (encodings decide between direct access and `impl_value`/`phys_value`/`raw_value`/`symb_value`). If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it. Otherwise read the project's own vCDL files. If you cannot find a symbol, ask the user. Never invent a symbol path.

**From the canonical path to Python:** replace every `::` with `.`, prefix `application_layer.` (or import the top-level namespace: `from application_layer import Ns1`), and keep the member dots and `[i]` indexes: `VehicleSystems::Powertrain::Battery::batteryMonitorDO.status.health` → `application_layer.VehicleSystems.Powertrain.Battery.batteryMonitorDO.status.health`. For a **system variable**, additionally insert `system_variables.` before the variable name (`Ns::myVar` → `application_layer.Ns.system_variables.myVar` — see `sysvar_access.md`). Enum literals join with `.` and are `IntEnum` members (`Ns.EnumType.LITERAL`).

Distributed objects defined before measurement start are available as Python objects with the same names in the generated `application_layer` package matching their namespace. The creation of dynamic distributed objects is currently not supported.

For data members, events, fields, and methods, properties with the same names are generated on the Python object. For an example, see the `examples/application_module_do.py` example with the accompanying `examples/example.vcdl` database.

## Data Type Mapping

The following table describes how CANoe data types from distributed objects are mapped to Python data types.

| CANoe data type | Python mapping | Notes |
| --- | --- | --- |
| Integer data types | `int` | |
| Float, Double | `float` | |
| String | `str` | |
| Bool | `bool` | |
| Bytes | `bytearray` | Opaque blob, no single-byte access on the member itself. |
| Enum | Derivatives of `IntEnum` | Enum types are represented by Python classes derived from `IntEnum`. |
| Array, List | `UserList` derivatives | Validate fixed size (array) / min-max size (list). Native Python lists may also be passed when setting values. |
| Map | `UserDict` derivative | DOs only, not system variables. Keys: int or string. Insertion order is not preserved (`popitem()` raises). |
| Struct | Generated class per struct | Structs are represented by classes with one property per struct member. Optional members can be `None` (initialized as `None` only with `InitializeOptionalsAsNone == false`). |
| Union | Generated class per union | One property per member; only one is valid, setting a member switches it. `discriminator` is a `<Union>_Discriminator_Enum` (1-based, in `<Ns>.<Union>_module`); compare against that enum, not raw ints. **Read only the member named by `discriminator`**: reading another one raises `TypeError` ("Read access of not currently selected union member") on a copy or local union, and returns a proxy object instead of a value on the bound member. The `DiscriminatorValue` attribute is not supported. |

**Containers and bytes:** assign whole values or single in-bounds elements directly (`do.myList = [1, 2, 3]`, `do.myList[0] = 5`, `do.myMap["k"] = 2`). The member itself has no `append`/`pop`, and bytes members reject item assignment — take a local `.copy()`, modify it, and assign it back. A struct or union type can be constructed locally with its default constructor (`Ns.MyStruct()`).

### Conversions

Members with an encoding or an enum type have these properties, readable and writable directly (no `.copy()` needed):

- `impl_value`: The value in the type specified in the vCDL.
- `raw_value`: The value as it is on the bus / in transmission (only if the member has a `RawType`).
- `phys_value`: The physical value after the linear conversion, as a float (equal to `impl_value` without linear encoding).
- `symb_value`: The symbolic value; for enums and textual encodings the `IntEnum` member (`None` if the impl value has no text).

Plain `.copy()` / `=` also work on such members and use a default representation: `phys_value` if a linear encoding exists, else `symb_value` if a textual encoding/enum exists, else `impl_value`. Use the explicit property whenever you mean a specific domain — it makes the code unambiguous.

**Exception — unbound structs/unions** (created locally, e.g. `Ns.MyStruct()`) do not support the convenience getter/setter; there, a member with a conversion must be accessed through an explicit property. A plain `state.temperatureDifference = 1.5` raises nothing but silently replaces the field by a plain `float`:

```python
state = ClimateSimulation.State()
state.temperatureDifference.phys_value = 1.5
```

If a primitive method parameter has a conversion: the **caller** passes the **physical** value to `call_async` (passing 25 for `x*0.1` arrives as impl 250), and the **handler** receives the **impl** value.

### Naming

The Python type names for Enum, Array, List, Struct, and Union correspond to the definitions in CANoe.

All names are taken straight from their definition in CANoe. If names are incompatible with Python, they are automatically customized:

- Python keywords and critical built-ins (e.g. `del`, `property`) receive a `_compatibility_suffix`. For Example: an object `del` is exposed as `del_compatibility_suffix`.
- Names starting with a double underscore receive a `compatibility_prefix_`. For Example: an object named `__myObject` is exposed as `compatibility_prefix___myObject`.

Namespaces/types that differ only by case are stored on disk with a hash suffix. Attribute access is unaffected, but dotted imports through the original name can fail — prefer `import application_layer` or `from application_layer import Ns` over `import application_layer.Ns.Sub`.


## Data

Events, data members and fields are properties that can be read and written in Python.
- read values via `.copy()`.
- assign a value with the `=` operator. When passing a distributed object as an argument to another function, use `do_member.set_value(new_value)` to assign it.
- **consumed** data members are read-only (assigning raises `AttributeError: ... has no setter`); only provided and internal members can be set.
- embedded DOs cannot be read as a whole — `.copy()` each member.
For members with conversions, prefer the explicit `impl_value`, `phys_value`, `raw_value`, or `symb_value` properties (see *Conversions*).

```python
from application_layer import myNamespace
myNamespace.myDo.data.copy()  # read
myNamespace.myDo.data = newValue  # write
myNamespace.myDo.dataWithConversion.raw_value # read raw value (without copy, int)
myNamespace.myDo.dataWithConversion.phys_value = 42.42 # write physical value (float)
myNamespace.myDo.dataStruct.field = 42 # write field of a struct
myNamespace.myDo.dataStruct.fieldWithConversion.raw_value # read field of a struct (without copy, int)
```

Handlers can be registered directly at the member using `register_on_change_handler(function)` or `register_on_update_handler(function)` or via the corresponding decorators `@vector.canoe.on_change` or `@vector.canoe.on_update` (decorators only inside a `measurement_script` / `test_script` class; `register_*` anywhere). DO-member and sysvar handlers receive **no value argument** (decorated: `def h(self)`; registered: `def h()`) — read the member with `.copy()` inside.

- **One event per simulation step:** if a member is set several times within one simulation step, the handler runs only once, for the latest value. Do not count handler calls to count writes.
- **Any instance of an interface:** `@vector.canoe.on_any_update(Ns.IMyInterface_objects.member)` / `on_any_change` (or `register_on_any_update_handler`) fire for that member on every DO implementing the interface. The handler receives the **DO instance** as an extra parameter.
- **Status info** on a member (plain `int` properties, not methods): `update_count`, `update_timens` (ns since measurement start) always; `change_count`, `change_timens` exist on every member but are only **reliable** with the vCDL attribute `EnableChangeInfo` or a registered change handler (otherwise changes are undercounted). `reset_value_state()` resets the counters.
- From a background thread, write only with `set_async()` (see *Background threads* in SKILL.md). On a member with an encoding, every `set_async*` variant writes the impl value in CANoe 21 — `set_async_phys()` does not convert.

## Instance containers (arrays/lists of DOs)

DOs declared as `array`/`list` are indexed with `[]`, support `len()` and iteration; every element is a full DO. Out-of-range **and negative** indices raise `IndexError`. Lists resize with `push_back()` / `pop_back()` within their min/max size (always `IndexError` on arrays). Elements declared `null` are `None` — check before accessing members; `create(i)` / `erase(i)` instantiate/destroy the DO at an index without changing the size.

Container elements are DOs of their interface: with abstract binding, an element of the same interface as another provided DO collides with it ("violates exclusive ownership", "Method is already provided by"). Give container DOs their own interface or `[Ownership=Shared]`.

## Methods

Methods are callable members on the distributed object (see *Conversions* for parameters with an encoding). They are provided if another entity can call them, consumed if the method calls this method on another entity, or internal if the entity calls the method on itself.

**Consumed (and internal) methods — `call_async(...)`**, non-blocking:
- Pass `In` and `InOut` parameters as **plain values** in declaration order; `Out` parameters are not passed. No wrappers.
- Optionally pass a callback as the last argument (positional or `callback=`). It is called when the answer arrives with the return value first, followed by the plain `InOut` and `Out` values in declaration order.
- Without a callback, `call_async` returns a **Call Context Object (CCO)**; its `Out`/`InOut` members and `result` are filled once the answer arrives (read with `.copy()`). Annotate it as `<Ns>.<Interface>.CallContexts.<method>.Returned` for code completion (`reversed_<Interface>` for a `reverse<...>` DO). Pass it to `wait_for_answer()` in sequential tests.
- If no answer arrives within the method's `MethodCallTimeout` (default 10 s simulation time), the callback is never called and the CCO stays unfilled.

**Internal methods only — `call(...)`**, synchronous, returns the return value. Consumed and provided method members have no `call` attribute at all (`AttributeError`). Pass `In` parameters plain; for **primitive/optional** `InOut`/`Out` parameters you **must** pass wrapper objects (plain ints raise `AttributeError: 'int' object has no attribute 'value'`) and read `.value` afterwards. Complex `InOut`/`Out` parameters (structs, arrays) are passed directly and changed in place.

```python
import vector.canoe
in_out = vector.canoe.InOutParameter[int]()
in_out.value = 10
out = vector.canoe.OutParameter[int]()
result = myNamespace.myInternalDo.myMethod.call(5, in_out, out)   # then in_out.value, out.value
```

**Implement provided and internal methods** with `@vector.canoe.on_call(method_object)` or `method_object.set_call_handler(function)`.
- Primitive data types are simply passed as their type (with a conversion, the handler receives the impl value).
- Primitive/optional `Out` and `InOut` parameters arrive as `vector.canoe.OutParameter` / `vector.canoe.InOutParameter` wrappers — read and set `.value`. Complex ones are passed directly and changed in place.
- Return the result by returning the primitive return value or by returning the class for complex return types.
- A **decorated** `on_call` (or `on_called`) handler may be `async def`: the answer is deferred automatically and the coroutine runs on the asio background thread, so it must access DO members/sysvars/the CCO only through `vector.canoe.asio.defer`. Use it to answer later when the method has an `on_call` handler (see "Answer later" below). Such a method must only be called with `call_async`: a synchronous `call()` raises `RuntimeError: Synchronous calls cannot be deferred!` on the measurement thread and **stops the measurement**. Never give an internal method that is called with `call()` an `async def` handler.

```python
from application_layer import myNamespace

def on_result(result, inout_value, out_value):  # plain values
    print(result, inout_value, out_value)

my_struct = myNamespace.StructType()
my_struct.field_with_conversion.phys_value = 3.14
myNamespace.myDo.method.call_async(1, my_struct, 2, on_result)   # in, in, inout, callback

# For an arg with a conversion, just the impl value is passed
def handler(arg_with_conversion: int, struct_arg, inout_param, out_param):
    inout_param.value += 1
    print(struct_arg.field_with_conversion.phys_value)  # access struct field with conversion
    out_param.value = arg_with_conversion + 25
    return True  # return value for a method (bool type)
myNamespace.providerDo.method.set_call_handler(handler)
```

### Call event handlers and Call Context Objects

Besides `on_call`, these decorators (or `set_<event>_handler()` on the method member) receive a CCO whose members are named after the parameters, plus `result`, `request_id`, `call_time`, `return_time`:

| Handler | Side | Can modify |
|---|---|---|
| `on_calling` | provider, before `on_call` | `In`, `InOut` |
| `on_called` | provider, after `on_call` | `InOut`, `Out`, `result` |
| `on_returning` | provider, before the answer is sent | `InOut`, `Out`, `result` |
| `on_returned` | consumer, after the answer arrived | nothing (read-only) |

`on_any_calling` / `on_any_called` / `on_any_returning` / `on_any_returned` take `Ns.IMyInterface_objects.method` and receive `(do_instance, cco)`.

**Answer later:** in `on_calling` or `on_called`, call `cco.defer_answer()`, keep the CCO, and later call `cco.return_call()` (e.g. from a timer or another handler). A call can be returned only once; accessing the CCO afterwards raises `RuntimeError`. Caution: if an `on_call` handler is registered for the method, it answers the call as soon as it returns and overrides a `defer_answer()` from `on_calling`. `defer_answer()` still returns `True`, and a later `return_call()` returns `False`. Do not combine the two; to answer later, defer in `on_calling`/`on_called` without an `on_call` handler, or use an `async def` `on_call` handler.
