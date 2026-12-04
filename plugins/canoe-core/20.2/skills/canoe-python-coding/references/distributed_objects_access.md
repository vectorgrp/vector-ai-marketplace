
# Accessing Distributed Objects (DOs)

Access distributed objects through the generated `application_layer` API. Distributed objects are defined in vCDL files which are referenced at `Simulation/CommunicationSetup/DataSources` in the configuration tree. The canonical member path (`Ns1::Ns2::doName.member[i].subMember`) and its metadata come from the data model (encodings decide between direct access and `impl_value`/`phys_value`/`raw_value`/`symb_value`); never invent a symbol path.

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
| Bytes | `bytearray` | |
| Enum | Derivatives of `IntEnum` | Enum types are represented by Python classes derived from `IntEnum`. |
| Array, List | List-like generated classes | Behave like native Python lists and additionally validate minimum/maximum size. Native Python lists may also be passed when setting values. |
| Struct | Generated class per struct | Structs are represented by classes with one property per struct member. Optional members can be set to `None`. |
| Union | Generated class per union | Union classes provide one property per union member. At any time, only one member has a valid value. Setting one member automatically changes the active member. Use `discriminator` to query the currently valid member. |


### Conversions

If a value has a conversion defined you cannot assign or read it directly, but you need to assign or read one of the following properties:

- `impl_value`: The value in the type specified in the vCDL.
- `raw_value`: The value as it is on the bus / in transmission (the encoded representation before conversion).
- `phys_value`: The physical value after the conversion, as a float.
- `symb_value`: The symbolic value; for enums the enum literal as a Python `IntEnum` member

This also applies to members inside generated structs. If a struct member has a conversion, the member itself is not read or written as a plain Python primitive. Instead, access the converted representation explicitly through one of these properties.

Example:

```python
state = ClimateSimulation.State()
state.temperatureDifference.phys_value = 1.5
```

If an argument for a method has a conversion defined and is not a struct, then the impl value (the type specified in the vCDL) is used when calling and when handling that method.

### Naming

The Python type names for Enum, Array, List, Struct, and Union correspond to the definitions in CANoe.

All names are taken straight from their definition in CANoe. If names are incompatible with Python, they are automatically customized:

- Python keywords receive a `compatibility_suffix`. For Example: an object `del` is exposed as `del_compatibility_suffix`.
- Names starting with a double underscore receive a `compatibility_prefix`. For Example: an object named `__myObject` is exposed as `compatibility_prefix___myObject`.


## Data

Events, data members and fields are properties that can be read and written in Python.
Without conversions:
- read values via `.copy()`.
- assign a value with the `=` operator. When passing a distributed object as an argument to another function, use `do_member.set_value(new_value)` to assign it.
If a datatype has conversions defined, you cannot read or assign them directly. Always read or write the value through the `impl_value`, `phys_value`, `raw_value`, or `symb_value` properties.

```python
from application_layer import myNamespace
myNamespace.myDo.data.copy()  # read
myNamespace.myDo.data = newValue  # write
myNamespace.myDo.dataWithConversion.raw_value # read raw value (without copy, int)
myNamespace.myDo.dataWithConversion.phys_value = 42.42 # write physical value (float)
myNamespace.myDo.dataStruct.field = 42 # write field of a struct
myNamespace.myDo.dataStruct.fieldWithConversion.raw_value # read field of a struct (without copy, int)
```

Handlers can be registered directly at the member using `register_on_change_handler(function)` or `register_on_update_handler(function)` or via the corresponding decorators `@vector.canoe.on_change` or `@vector.canoe.on_update`

## Methods

Methods are callable members on the distributed object. Unlike data members, methods always use the impl_value (the type specified in the vCDL) for their arguments and for their return values, except for complex data types like structs. They are provided if another entity can call them, consumed if the method calls this method on another entity, or internal if the entity calls the method on itself.

Call consumed methods with `call_async(...)` to make an asynchronous call.
- `call_async(...)` expects all `In` and `InOut` parameters.
- The last argument must be a callback that is invoked when the response is received.
- If the method has a return value, the callback receives it as the first argument, followed by all `Out` and `InOut` parameters.

Call internal methods using `call(...)` to make a synchronous call. `call(...)` expects all `In`, `InOut`, and `Out` parameters and returns the return value of the method.

Implement provided and internal methods by using `set_call_handler(...)` to register a callback or with the `@vector.canoe.on_call(method_object)` decorator.
- Primitive data types are simply passed as their type (even if they have conversions defined, the impl value is used).
- `Out` and `InOut` parameters are passed as instances of a generic wrapper type.  This wrapper allows reading and updating the parameter through its `value` property, whose type is the original parameter type.
- Return the result by returning the primitive return value or by returning the class for complex return types.

```python
from application_layer import myNamespace
my_struct = myNamespace.StructType()
my_struct.field_with_conversion.phys_value = 3.14
myNamespace.myDo.method.call_async(1, my_struct, 2, callback=lambda result, inout_param, out_param: print(result, inout_param.value, out_param.value))

# For an arg with a conversion, just the impl value is passed
def handler(arg_with_conversion: int, struct_arg, inout_param, out_param):
    inout_param.value += 1
    print(struct_arg.field_with_conversion.phys_value)  # access struct field with conversion
    out_param.value = arg_with_conversion + 25
    return True  # return value for a method (bool type)
myNamespace.providerDo.method.set_call_handler(handler)
```

You can also register a `@vector.canoe.on_calling` handler, which receives a CallContext object as its only argument. You access arguments through a property with the name of the argument. You can store the CallContext object and reuse it later to return the call, by calling `defer_answer()` on the CallContext object in the handler. Call `return_call()` on the stored CallContext object later. Never reuse a CallContext object after `return_call()`.
