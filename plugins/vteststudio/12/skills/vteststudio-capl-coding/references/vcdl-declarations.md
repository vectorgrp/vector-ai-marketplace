# vCDL Declarations and Member Access

vCDL (Vector Communication Definition Language) defines namespaces, interfaces, and object instances. This file covers how to read those definitions and how to reach individual fields, enums, and nested members from CAPL code. For event-driven listeners on vCDL fields, see `vcdl-listeners.md`. For method calls and method lifecycle events, see `vcdl-methods.md`.

## Before you start

Before writing any CAPL that touches vCDL:

- Understand the defined namespaces.
- Identify which interfaces and objects exist in each namespace.
- Identify the variables that belong to the interface/object.
- Identify who is the provider and who is the consumer of each field or method.

To discover these, find the **canonical fully qualified path** (`Ns1::Ns2::doName.member[i].subMember`) and the member metadata (direction, encoding, data type). If the MCP tool `Symbols_SearchSymbol` (CANoe MCP server `vector-canoe`) is available and the loaded CANoe configuration matches the databases of the vTESTstudio project, use it. Otherwise read the project's own vCDL files. If you cannot find a symbol, ask the user. Never invent a namespace, object, or member path.

## From the canonical path to CAPL

CAPL uses the canonical path **verbatim** — `::` through the object name, `.` per member level, `[i]` for elements:

- **Value access:** prefix `$` — `$Ns1::Ns2::doName.member[2].subMember`. Append `.impl`/`.phys`/`.raw` when the segment's type carries a **linear** encoding (see *Members with encodings* below).
- **System variables:** prefix `@` (or `@sysvar::`) instead — see `system-variables.md` (encoded sysvars behave differently from DO members there).
- **String APIs** (`lookupDistObj`, `resetDistObjValues`): pass the canonical path **unchanged** as the string argument — see `vcdl-object-access.md`.
- **Enum literals and named constants** keep `::` all the way: `Ns::EnumType::LITERAL`, `v = Ns::SOME_CONST;`.

## General Rules

- Always specify the **full namespace** as defined in the vCDL file.
- Use the `::` operator to access namespace elements in CAPL code.
- Use the `::` operator to access `enum` members.
- Use the `.` operator to access elements of an interface.
- Use the `.` operator to access object and struct members.
- Use the `$` operator to access the values of variables.
- Use the `[]` operator to access values of arrays.
- vCDL files define both **interfaces** and **objects**/**instances** of interfaces.

## Operator decision table

"I want to reach X -> use operator". Operators chain left-to-right: `$` first, then `::` down to the object, then `.` into members, `[]` to index. The `$` sits at the very front of the whole expression, never in the middle.

| I want to reach...                          | Operator | Example                                            |
| ------------------------------------------- | -------- | -------------------------------------------------- |
| A namespace / nested namespace / the object | `::`     | `MyNs::MyNestedNs::myObject`                       |
| An enum value                               | `::`     | `MyNs::MyEnum::Value1`                             |
| A member of an interface/object/struct      | `.`      | `myObject.myMember`                                |
| The **value** of a member (read or write)   | `$`      | `$MyNs::myObject.myMember`                         |
| An array element / container element        | `[]`     | `$MyNs::myObject.myArray[0]`                       |

## Accessing variables and arrays

Given this vCDL:

```vcdl
version 2.0;

namespace MyNamespace
{
    [Binding="Abstract"]
    interface MyInterface
    {
        consumed field int64 myValue;
        provided field array<int64, 5> myArray;
    }
    MyInterface myObject;
}
```

You read/write it like this:

```capl
// requires: the MyNamespace vCDL above loaded in the CANoe configuration
void function()
{
    int value1;

    value1 = $MyNamespace::myObject.myValue;                 // read
    $MyNamespace::myObject.myArray[0] = 123;                 // write array element
}
```

Rules:
- Read object members with `$`, regardless of whether the interface marks them `consumed` or `provided`.
- Write only members that this CAPL component provides. In the common non-`reverse<>` case, those are members marked `provided`; `reverse<>` inverts `provided` and `consumed`.
- Always lead with `$` when you want the value.
- To read or write a distributed-object member value **outside** an `on value_*` handler, the `$` prefix is mandatory: `$<Ns>::<Object>.<Member>` (e.g. `x = $TrafficNamespace::firstCar.speed; $TrafficNamespace::firstCar.speed = 30;`). Bare `<Ns>::<Object>.<Member>` (no `$`) is an event-target/type expression, not a value, and will not compile as a read/write.

## Permission matrix: what can I read vs write

Direction is declared on the member in the vCDL (`provided` / `consumed` / `internal`). `reverse<Interface>` on the object swaps the meaning of `provided` and `consumed` for every member of that object. The effective write permission is what decides whether an assignment is legal.

Read is always allowed with `$`; only the **write** permission flips with `reverse<>`. Pick the column for the object's kind:

| Member direction | Normal object: read | Normal object: write | `reverse<>` object: read | `reverse<>` object: write |
| ---------------- | ------------------- | -------------------- | ------------------------ | ------------------------- |
| `provided`       | yes                 | yes                  | yes                      | no (now consumed)         |
| `consumed`       | yes                 | no                   | yes                      | yes (now provided)        |
| `internal`       | yes                 | yes                  | yes                      | yes (stays internal)      |

Decision rule: **read anything with `$`; write only what is effectively `provided` (after applying `reverse<>`).**

```capl
// requires: loaded vCDL namespace Demo with interface SensorIf { consumed field int64 temperature; provided field int64 setpoint; } SensorIf sensorObj;
void accessRules()
{
  int v;

  // CORRECT -- read any member with $, consumed or provided
  v = $Demo::sensorObj.temperature;

  // CORRECT -- write a provided member; += is a read-modify-write on a writable member
  $Demo::sensorObj.setpoint  = 30;
  $Demo::sensorObj.setpoint += 1;

  // WRONG -- temperature is consumed (received), so it is read-only here
  // $Demo::sensorObj.temperature = 25;   // not writable on this side
}
```

A `reverse<>` object flips this. For `reverse<CtrlIf> reverseObj` where `CtrlIf` has `consumed data int32 cmd`, the `consumed` member becomes writable: `$Demo::reverseObj.cmd = 5;` is then legal (and `$Demo::reverseObj.cmd` still reads).

## Enums

```vcdl
namespace MyNamespace
{
    enum MyEnum : int8 { Value1 = 2, Value2 = 5 }
}
```

```capl
// requires: the MyNamespace vCDL above loaded in the CANoe configuration
void function()
{
    int value;
    value = MyNamespace::MyEnum::Value1;    // :: all the way down to the enum value
}
```

## Member kinds: data / field / event / method

A vCDL interface member is one of four kinds (Vector help: `distObjInterfaceMember`). The kind decides what you may do with it.

| Kind     | What it is                              | Value access (this file)        | Extra capability (sibling file)               |
| -------- | --------------------------------------- | ------------------------------- | --------------------------------------------- |
| `data`   | A plain value                           | read/write with `$`             | notify on change: `vcdl-listeners.md`         |
| `field`  | A value plus embedded `Get()`/`Set()`   | read/write with `$`             | `Get`/`Set` + notify: see sibling files       |
| `event`  | A fire-and-forget notification value    | read latest with `$`            | trigger / subscribe: `vcdl-listeners.md`      |
| `method` | A callable function (in/out params)     | not a value -- do not use `$`   | call it: `vcdl-methods.md`                     |

Decision rule: if you only need the value, treat `data`, `field`, and `event` identically -- reach them with `$<Ns>::<Object>.<Member>`. The field `.Get`/`.Set`, event `.Trigger`, and `method` calls need a handler or `distObjRef` handle (sibling files) and do not resolve on a bare namespace path.

## Members with encodings: representation specifiers on `$` paths

If a member's type carries a **linear encoding** (`Impl2Phys` and/or `Raw2Phys` on the typedef or declaration), a bare `$` access does not compile — the compiler demands a representation specifier:

```capl
// WRONG — compile error: "This value access needs a representation specifier (.impl, .phys or .raw)"
d = $Demo::sensorObj.reading.temperature;

// RIGHT — pick the value domain explicitly (works at any struct nesting depth)
$Demo::sensorObj.reading.temperature.phys = 42.5;   // physical (scaled) value
v = $Demo::sensorObj.reading.temperature.impl;      // implementation value
v = $Demo::sensorObj.reading.temperature.raw;       // raw (on-the-wire) value
```

Members with only a **textual/enum** encoding do NOT require a specifier — read and write them bare and use `::`-qualified enum literals (`$…obj.mode = Ns::Mode::Active;`). A member with no encoding at all also takes no specifier (appending `.phys` to it is an error). Whether a member carries an encoding comes from its `semanticDataType` in the data model — check it before synthesizing the access.

Note this applies to **DO members only**. System variables never take representation specifiers — `@sysvar::Ns::Var.phys` is a parse error even for an encoded sysvar type; see `system-variables.md`.

## Value selectors inside a handler (.phys / .raw / .value)

Inside a value handler, the changed member is reached through a handler-local selector, NOT a `$<Ns>::<Object>.<Member>` path. Which selector is available depends on the handler kind (Vector help: `on value_change`, `on any_value_update`, `distObjInterfaceMember`):

| Selector      | Read in...                                  | Meaning                                                            |
| ------------- | ------------------------------------------- | ------------------------------------------------------------------ |
| `$this`       | `on value_change` / `on value_update`       | The changed member's value (object-specific handler).              |
| `$this.phys`  | `on value_change` / `on value_update`       | Physical (scaled) value, where a raw<->phys mapping exists.        |
| `$this.raw`   | `on value_change` / `on value_update`       | Underlying raw value, where a raw<->phys mapping exists.           |
| `$this.value` | `on any_value_update` (type handler)        | The new value (selector `value`); pair with `this.object` for the object. |

Two handler families, two member-targeting forms:
- **Object-specific** -- `on value_change <Ns>::<Object>.<Member>` fires for ONE named object. `$this` is that object's changed value; add `.phys`/`.raw` for scaled members.
- **Type / value-set** -- `on any_value_update <Ns>::<Interface>.<Member>` fires for EVERY object derived from the interface. Read the new value with `$this.value` and identify which object changed with `this.object` (e.g. `this.object.Path`). `on any_value_*` handlers do NOT expose a `value`-less `$this.phys`/`$this.raw` pair; their value selector is `value`.

```capl
// requires: loaded vCDL namespace Demo with interface SensorIf { consumed field int64 temperature; ... } SensorIf sensorObj;
// CORRECT -- object-specific handler: $this is the changed member's value
on value_change Demo::sensorObj.temperature
{
  int physVal;
  physVal = $this.phys;        // physical (scaled) value
  // physVal = $this.raw;      // raw value -- only where a raw<->phys mapping exists
}
```

```capl
// requires: loaded vCDL namespace Demo with interface SensorIf { consumed field int64 temperature; ... } and objects derived from SensorIf
// CORRECT -- type handler over the whole value set: read $this.value, identify the object via this.object
on any_value_update Demo::SensorIf.temperature
{
  write("temperature at %s updated to %d", this.object.Path, $this.value);
}
```

Rules:
- A plain integer/enum member (no scaling) has no separate raw/phys; read its value directly: `v = $Demo::sensorObj.temperature;` -- do NOT append `.phys`/`.raw` to such a member.
- On a struct-typed value, the selector follows the sub-member: `$this.x.phys` (Vector help: `on value_change`, mirror-position example).
- Use `$this`/`$this.phys`/`$this.raw` only in object-specific `on value_*` handlers; use `$this.value` (plus `this.object`) only in `on any_value_*` type handlers. The selectors are not interchangeable between the two families.

## Arrays and containers of objects

Two distinct cases share the `[]` subscript -- do not confuse them:

| Case                         | What the vCDL declares                       | Element type           | How you reach a value              |
| ---------------------------- | -------------------------------------------- | ---------------------- | ---------------------------------- |
| Array-valued **data member** | `provided data array<Car, 4> cars` on an object | a plain struct/scalar  | `$<Ns>::<Obj>.cars[i].<sub>` (`$` leads) |
| **Distributed-object container** | `typedef T = array<Iface, N>; T ObjArray;`   | a distributed object   | `<Ns>::ObjArray[i]` -> a `distObjRef`, then its selectors / `$obj.member` |

**Array-valued data member** -- the member holds an array of plain values; index it and chain `.` to the sub-member, with `$` leading the whole expression:

```capl
// requires: loaded vCDL namespace Demo with struct Car { int64 speed; } interface BusIf { provided data array<Car, 4> cars; } BusIf busObj;
void arrayMemberAccess()
{
  int v;

  v = $Demo::busObj.cars[0].speed;     // CORRECT -- read element 0, then its sub-member
  $Demo::busObj.cars[1].speed = 80;    // CORRECT -- write element 1's sub-member
}
```

**Distributed-object container** -- a `typedef`'d `array<>`/`list<>` of objects (or `reference<>`s). Subscripting it yields a *distributed-object handle* (`distObjRef`), NOT a value; read the handle's selectors (`Path`, `Name`, `IsValid`) or reach a member through it. Leaf elements iterate with a range-`for` (depth-first; invalid object elements are skipped). Vector help: `distObjContainerRef`.

```capl
// requires: loaded vCDL namespace Demo with: interface BusIf { internal data int32 d; } typedef CarArray = array<BusIf, 2>; CarArray ObjArray;
void containerOfObjects()
{
  distObjRef Demo::BusIf one;

  one = Demo::ObjArray[1];                       // [] yields a distObjRef, not a value
  write("element path: %s", one.Path);           // selector on the handle
  // $one.d = 5;                                  // reach a member through the handle (write only if provided)

  for (distObjRef Demo::BusIf obj : Demo::ObjArray)   // range iteration over the leaf objects
  {
    write("obj: %s", obj.Path);
  }
}
```

For reference containers use `distObjReferenceRef` element handles (`for (distObjReferenceRef Demo::BusIf ref : Demo::RefArray)`); for nested arrays the subscript chains (`Demo::NestedArray[2][3]`).

## Nested namespaces, structs, objects

Chain operators in order:

```vcdl
version 2.0;

namespace MyNamespace
{
    struct StructA       { int myField; }
    struct NestedStruct  { StructA myNestedField; }

    namespace MyNestedNamespace
    {
        [Binding="Abstract"]
        interface MyInterface
        {
            provided data NestedStruct myNestedStruct;
        }
        MyInterface myObject;
    }
}
```

```capl
// requires: the MyNamespace vCDL above loaded in the CANoe configuration
void function()
{
    $MyNamespace::MyNestedNamespace::myObject.myNestedStruct.myNestedField.myField = 1;
}
```

## Anti-patterns

```capl
// requires: the MyNamespace vCDL above loaded in the CANoe configuration
void readValue()
{
    int v;
    // CORRECT -- $ leads the whole expression to get the value
    v = $MyNamespace::myObject.myValue;
    // WRONG -- bare ns::obj.member with no $ is a type/event-target, not a value; it will not read or write
    // v = MyNamespace::myObject.myValue;
    // WRONG -- statements like the above outside any function/handler are misplaced code (parse error)
}
```

- Writing a `consumed` member is illegal (see the permission matrix). Read it with `$`; write it only after `reverse<>` makes it provided.
- Never invent a namespace, object, or member path. Reference only entities that exist in the data model (or in the supplied vCDL sources).
- For dynamic object creation (`distObjInterface::CreateObject`, blueprints, `lookupDistObj`, container resize) see the Vector "Distributed Objects" help. This file covers declared/static objects only.

## Common Mistakes

### Missing `$` when reading a field value

```capl
// WRONG
int v;
v = MyNamespace::myObject.myValue;
```

```capl
// RIGHT
int v;
v = $MyNamespace::myObject.myValue;
```

Without the `$` operator the expression refers to the field descriptor, not its value, and will not compile or will produce unexpected results.

### Using `.` instead of `::` to access an enum member

```capl
// WRONG
value = MyNamespace::MyEnum.Value1;
```

```capl
// RIGHT
value = MyNamespace::MyEnum::Value1;
```

Enum members are part of the namespace hierarchy and must be reached with `::`, not the struct/object member operator `.`.

### Using `::` instead of `.` to access an object member

```capl
// WRONG
v = $MyNamespace::myObject::myValue;
```

```capl
// RIGHT
v = $MyNamespace::myObject.myValue;
```

`::` is for namespace and enum resolution; once you reach an object instance, all subsequent member accesses use `.`.

### Writing to a `consumed` field

```capl
// WRONG — myValue is declared "consumed" in the interface
$MyNamespace::myObject.myValue = 42;
```

```capl
// RIGHT — only write fields your component provides
$MyNamespace::myObject.myArray[0] = 42;   // myArray is declared "provided"
```

A component may only write fields it provides. Writing an effectively-consumed member is a **compile error**.

### Omitting the namespace prefix

```capl
// WRONG
v = $myObject.myValue;
```

```capl
// RIGHT
v = $MyNamespace::myObject.myValue;
```

Object instances live inside their declared namespace; the fully-qualified path starting from the top-level namespace is always required.

### Accessing a nested struct field without chaining all levels

```capl
// WRONG — skips the intermediate StructA member
$MyNamespace::MyNestedNamespace::myObject.myNestedStruct.myField = 1;
```

```capl
// RIGHT — chain every level of nesting
$MyNamespace::MyNestedNamespace::myObject.myNestedStruct.myNestedField.myField = 1;
```

Each struct layer must be named explicitly in the chain; jumping over an intermediate member will fail to compile.
