# Accessing System Variables

Access system variables at runtime through the `application_layer` API. They may be defined inline in the configuration, in referenced `.vsysvar` files, or in `.vcdl` databases. System variables are used for global state shared across scripts or set directly in CANoe, and for controlling and receiving the state of panels, where they can have a two-way binding to UI elements. Read them via `.copy()` and write them by assigning them.

A system variable's canonical name is `Namespace::VarName`, regardless of source. Render it for Python by replacing `::` with `.`, prefixing `application_layer.`, and inserting `system_variables.` before the variable name: `Ns::myVar` → `application_layer.Ns.system_variables.myVar`. Never invent the namespace path. If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it to find the path and type. Otherwise read the project's own vCDL and `.vsysvar` files. If you cannot find the variable, ask the user.

```python
from application_layer import myNamespace

# Read
value = myNamespace.system_variables.SysvarDouble.copy()

# Write
myNamespace.system_variables.SysvarDouble = 1.2

# Register handler (in measurement class)
@vector.canoe.on_change(myNamespace.system_variables.SysvarString)
def on_sysvar_change(self):
    value = myNamespace.system_variables.SysvarString.copy()
```

When a system variable is passed to a function as a parameter, assign with `sysvar.set_value(new_value)` — `=` would only rebind the local name. Data types `bool` and `map` are supported for distributed objects only, not for system variables. From a background thread, write only with `set_async()`.

Struct sysvars chain their members (`ns.system_variables.MyStruct.member`), array/list sysvars index (`ns.system_variables.MyArray[0]`, nested: `[1][2]`), and the same conversion rules as for distributed-object members apply: a sysvar whose type carries a linear encoding reads/writes the **physical** value on direct access (`.copy()` / `=`, a `float`), with `impl_value` / `phys_value` / `raw_value` / `symb_value` available for explicit value domains. Enum-typed sysvars accept `symb_value = <IntEnum literal>`.