# Interfaces and Distributed Objects

An `interface` defines the *structure* of a distributed object (DO); a DO is an *instance* of an interface. Interfaces are like classes that get instantiated. This file covers authoring interfaces, their members, and how DOs are instantiated inside a namespace. Reading or writing DO members, listening for value changes, and calling methods are consumer-side concerns handled by the `canoe-medtech-se-capl-coding` and `canoe-medtech-se-csharp-coding` skills, not here.

## Interface definitions

An `interface` is a *type* (like a class), not a live object. It declares the members — optionally with **initial (start) values** baked into the declaration — but the actual runtime values live in the **DO instances**: each instance gets its own copy of the members, starting from the interface's declared initial values, and a per-instance `refine` can override them (see *Initial values on DO members* and *Refinements* below). Interfaces, like every artifact, must live inside a namespace.

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface IConfiguration
    {
        provided data uint32 deviceId;
        consumed event string statusMessage;
    }

    // A single DO instance of IConfiguration:
    IConfiguration configuration;
}
```

## Interface inheritance

An interface can inherit from a base interface with `: BaseInterface`. The derived interface inherits the base's members and the base's interface-level attributes. See `attributes-and-bindings.md` for how attribute inheritance and member-level overrides work.

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface IBaseDevice
    {
        provided data string vendorName;
    }

    // IDevice inherits vendorName plus any interface-level attributes from IBaseDevice
    interface IDevice : IBaseDevice
    {
        provided data uint32 deviceId;
    }
}
```

An interface may inherit from **multiple** base interfaces by listing them comma-separated, and an interface that only aggregates others can have **no body** (terminated with `;`). Reversed interfaces (`reverse<>`, below) can appear in the list:

```vcdl
interface ICombined : IBaseDevice, reverse<IRemote>, IDiagnostics;
```

A DO instantiated from `ICombined` then offers the members of all listed interfaces.

## Abstract interfaces: the `abstract` keyword vs. the `Abstract` binding

These are **two different things**; do not conflate them.

- **The `abstract` keyword** marks an interface as **non-instantiable**. It is a modifier written before `interface`. Instantiating it is an error; it exists to be inherited from (and it may still be the *target* of a DO reference).

  ```vcdl
  namespace DeviceSimulation
  {
      abstract interface IBaseDevice
      {
          provided data string vendorName;
      }

      // IBaseDevice baseDevice;   // ERROR: cannot instantiate an abstract interface
  }
  ```

- **`[Binding="Abstract"]`** selects the **abstract binding** — pure, network-independent simulation. It does **not** make the interface non-instantiable: an interface with `[Binding="Abstract"]` *can* be instantiated. Using the Abstract binding normally requires `import module "Abstract";`, and its binding-specific attributes live in the `AbstractBinding::` namespace.

  ```vcdl
  version 2.0;

  import module "Abstract";

  namespace DeviceSimulation
  {
      [Binding="Abstract"]
      interface IDevice
      {
          provided data string vendorName;
      }

      IDevice device;   // OK: an Abstract-binding interface IS instantiable
  }
  ```

The two are orthogonal and can combine (an `abstract` base interface that also sets a binding for its derived interfaces). For `Binding` and other binding attributes, see `attributes-and-bindings.md`.

## Member directions

Every interface member carries exactly one direction. Direction is mandatory.

| Direction | Meaning |
|-----------|---------|
| `provided` | Data is provided — output from CANoe's perspective. |
| `consumed` | Data is consumed — input from CANoe's perspective. |
| `internal` | Local only; not exposed across the bus. |

The vCDL author declares both the provider and the consumer view. Which CANoe node fills which role is decided later (and `reverse<>` can invert `provided`/`consumed` on the consumer side — see *Interface reversal* below).

## Member types

Every member also has one of four member types. Combine a direction with a member type.

| Type | Syntax | Description |
|------|--------|-------------|
| `data` | `provided data float value;` | A data member. |
| `event` | `consumed event string msg;` | An event. |
| `field` | `provided field list<int32, 5> values { get; set; notify; };` | A field with any combination of `get` / `set` / `notify` accessors. |
| `method` | `provided method void doSomething();` | A method signature (no implementation body; may carry default values / reference a prototype). |

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface IDevice
    {
        provided data int32 temperature;
        consumed event string statusMessage;
        provided field list<int32, 5> samples { get; set; }
        internal data uint8 retryCount;
    }
}
```

The `field` accessor block declares which accessors the field exposes. There are **three** accessors — `get`, `set`, and `notify` (a change-notification event) — and any combination is allowed:

```vcdl
internal field int32 a = 4;              // bare field = { get; set; notify; }
provided field int32 b { get; } = 3;     // read-only
consumed field int32 c { set; notify; }  // settable + notifying, no getter
```

A field written with no accessor block (just `field T name;`) is equivalent to `{ get; set; notify; }`. The element type uses the same primitives and containers as everywhere else; see `data-types.md`.

> `data` is the member-type keyword (`provided data int32 x;`). The vCDL compiler currently accepts it as a parameter name, but using it as an identifier is confusing — prefer a descriptive name like `recordData`. See `data-types.md`.

## Methods declare a signature, not an implementation

vCDL is declarative: a `method` member declares a *signature* with no implementation body — the implementation lives in an application model. A method either declares its signature **inline** or **references a named function prototype** (a `typedef` of a function signature). Each parameter has an optional direction keyword `in` / `out` / `inout` (default `in`), then a type, then a name.

Methods can carry **default values**, but with different terminology and stricter rules than the initial values on `data`/`field`/`event` members. Apply these rules when writing one — validation rejects violations:

- **Default return value** — `= value` after the signature. Allowed **only** on `internal` or `provided` methods with a **non-void** return type. It is the value the provided/simulated side returns **by default** (assigned at start of measurement) until the application-model implementation produces another; it is returned regardless of the arguments. A `consumed` method cannot have one (CANoe is the caller, not the provider).
- **Default out value** — `= value` on a *parameter*. Allowed **only** on `out` / `inout` parameters, **never** on an `in` parameter. It is the value the provider (call-answering machine) returns for that out/inout parameter to the caller — *not* an input default the caller may omit.
- With an **explicit (named) function prototype**, only the default return value may sit inline after the method; parameter default out values must instead be set via **`refine`** (see *Refinements* below), because the defaults bind to the method, not to the shared prototype.

```vcdl
version 2.0;

namespace DeviceSimulation
{
    // Named function prototype (declared with `typedef`, at namespace level):
    typedef Compute = float(in int16 mode, inout float gain, out bool ok);

    interface IController
    {
        provided method void reset();                          // void return: no default return value
        consumed method void writeRecord(uint16 recordId, list<uint8> recordData);

        // Inline signature: `= 5.6` is the default RETURN value (provided + non-void).
        // Parameter defaults are "default out values" — only on out/inout, never on `in`:
        provided method float compute(
            in    int16 mode,             // `in` parameter: NO default allowed
            inout float gain = -5.9,      // default out value
            out   bool  ok   = true) = 5.6;

        // Using the explicit prototype: `= 4.5` is the default return value;
        // any parameter default out values would be set via `refine`, not here.
        provided method Compute computeWith = 4.5;
    }
}
```

### Named function prototypes (`typedef` signatures)

Function prototypes are named method signatures declared with `typedef` at namespace level:

```vcdl
typedef GetTrackInfo = uint16(in int16 disk, out array<TrackInfo, 50> trackInfo);
```

Prototype parameters support optional direction keywords (`in` / `out` / `inout`, default `in`).

These named signatures are used by DO methods, and since vCDL 2.0 also by field getters/setters.

## Embedded DOs (interface-typed members) and the `embedded` keyword

An interface member can itself be of another interface type. This embeds one DO inside another (a composition), building a DO hierarchy. Embedded members use the **`embedded`** keyword — it is **mandatory when inlining** a DO interface and **optional when referring to an existing** one. Embedded members take no `provided`/`consumed`/`internal` direction and no `data`/`event`/`field`/`method` keyword (the interface type is the member's type), but they may carry attributes (e.g. a binding's slot index).

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface ISubmoduleData
    {
        provided data array<uint8, 64> cyclicData;
    }

    interface IModuleData
    {
        // referring an existing interface — `embedded` is optional but recommended:
        [PnDeviceEvalBinding::Slot=1]
        embedded ISubmoduleData submodule;

        // inlining a new interface — `embedded` is MANDATORY:
        embedded status
        {
            provided data uint8 health;
        }
    }
}
```

Besides embedded *instances*, an interface can hold an **embedded reference** (a reference to another DO, for aggregation — see References below) and group several embedded instances into an **embedded member container**. Attributes such as `[PnDeviceEvalBinding::Slot=1]` come from a binding; see `attributes-and-bindings.md`.

## DO instantiation

A DO is created by instantiating an interface. Instances may only be declared *inside a namespace* — never at the top level:

```vcdl
// WRONG: instance declared outside a namespace
version 2.0;
IConfiguration configuration;   // top-level instance: rejected

// RIGHT: instance inside a namespace
version 2.0;
namespace DeviceSimulation
{
    IConfiguration configuration;
}
```

### Single instance

When the interface is in the same namespace, use its bare name:

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface IConfiguration
    {
        provided data uint32 deviceId;
    }

    // single DO instance
    IConfiguration configuration;
}
```

When the interface lives in another namespace, qualify it:

```vcdl
version 2.0;

namespace Devices
{
    // IConfiguration is defined in the DeviceSimulation namespace
    DeviceSimulation::IConfiguration configuration;
}
```

### Instance containers (array / list)

DOs can be instantiated in fixed-size arrays or variable-length lists, exactly like any container type (see `data-types.md`):

```vcdl
version 2.0;

namespace DeviceSimulation
{
    interface ISubmoduleData { provided data array<uint8, 64> cyclicData; }
    interface IDeviceData    { provided data string stationName; }

    array<ISubmoduleData, 5> submodules;   // exactly 5 instances
    list<IDeviceData>        devices;       // variable count

    IDeviceData a, b;                       // several instances in one statement
}
```

Unlike a normal `list` (which takes up to two size parameters: min, max), a **DO list container has up to three**: `min`, `max`, and an **initial** size, with `_` as an open placeholder:

```vcdl
list<IDeviceData, 4, 10>     bounded;   // min 4, max 10
list<IDeviceData, 4, 10, 7>  preSized;  // min 4, max 10, 7 instances initially
list<IDeviceData, _, _, 7>   initOnly;  // unbounded, but 7 instances initially
```

## Initial values on DO members

`data`, `field`, and `event` members may be given an initial value. The value must be a **constant expression**. Use the appropriate initializer for the member's type:

- Scalars: `internal data int32 temperature = 25;`
- Strings: `provided event string status = "OK";`
- Lists / arrays: `provided field list<int32, 5> values = {1, 2, 3, 4, 5};`
- Maps: `{1:"one", 2:"two"}`
- Enums: `RED` — an enum literal is written without the enum type name; both the bare form (`RED`) and the dot-qualified form (`Color.RED`) are accepted by the validator.
- Structs and unions: a brace initializer. For unions, the initializer names the active member, and the discriminator is derived from the union's attribute rules.

```vcdl
version 2.0;

namespace DeviceSimulation
{
    enum Color : int8 { RED, GREEN, BLUE }

    struct MyStruct
    {
        int32 field1;
        list<int32, 5> list1;
        map<int32, string> map1;
        Color color;
    }

    interface IExample
    {
        internal data int32 temperature = 25;
        provided event string status = "OK";
        provided field list<int32, 5> values = {1, 2, 3, 4, 5};

        internal data MyStruct myDO = {
            field1 = 30,
            list1 = {1, 2, 3},
            map1 = {1:"one", 2:"two", 3:"three"},
            color = RED
        };
    }
}
```

Struct, list, map, and enum literals here must all be constant — no expressions that depend on runtime state. For the full set of primitive and container types these values can take, see `data-types.md`; for `enum` declarations and encodings, see `encodings-and-enums.md`. Initial values on `sysvar` declarations are covered in `system-variables.md`.

> A `field` accessor block and an initial value **can** be combined in one declaration — the docs show `provided field int32 b { get; } = 3;`. The accessor block precedes the `=` initializer.

## Refinements (`refine`) — set initial values after declaration

Instead of writing the initial value inline, you can set it later with a `refine` statement: on a **DO interface** it sets the initial value of an inherited member; on a **DO instance** it sets the value of an instanced member. This decouples value configuration from the interface/instance declaration (handy across split files).

```vcdl
namespace DeviceSimulation
{
    interface IDevice { provided data uint32 deviceId; }
    IDevice device;

    refine IDevice.deviceId = 1;   // default for the interface
    refine device.deviceId   = 7;   // override for this instance
}
```

## Interface reversal (`reverse<>`)

Distributed-object communication usually needs **complementary** interfaces: the same members with opposite directions on provider and consumer sides. Rather than declaring both, wrap an interface in `reverse<>`: it yields a copy in which every `provided` becomes `consumed` and vice versa (`internal` members are unchanged). Reversing twice yields the original. `reverse<I>` is usable in inheritance lists, as a data type, in struct members, and in typedefs.

```vcdl
interface ISensor
{
    provided data float temperature;
    consumed data bool  enable;
}

reverse<ISensor> consumerView;   // temperature is now consumed, enable now provided
```

Constraint: an interface must not inherit the same interface both reversed and non-reversed at once.

## Connecting two DOs: provider + reversed consumer + a binding

Putting a `[Binding="..."]` attribute on a single interface does **not**, by itself, create any communication. Hold this model:

- A DO member is a **communication endpoint** with a direction. Data flows from a **`provided`** member on one DO to a **`consumed`** member on **another** DO — a DO never talks to itself.
- The **binding** says *how* a member communicates and is what actually **connects** a provided member to a matching consumed one. **Every `provided`/`consumed` base member must have exactly one binding configured** — set it on the member, on the interface/DO, or on the virtual network.
- So a working point-to-point model needs **two DO instances with complementary directions**. Declare the interface once, then instantiate it **normally for one side** and **`reverse<>` for the other** — `reverse<>` flips `provided`↔`consumed` so the two sides line up (`internal` stays put).

```vcdl
version 2.0;

import module "Abstract";

namespace VentilatorTest
{
    // One interface, written from CANoe's point of view:
    [Binding="Abstract"]
    interface IVentilatorAccess
    {
        consumed method void SetMode(in int32 mode);   // CANoe calls it
        provided data  float Temperature;              // CANoe sends it
        consumed event int32 Speed;                    // CANoe receives it
    }

    // Side 1 — CANoe's tester DO, interface as-is:
    IVentilatorAccess          ventilatorAccess;

    // Side 2 — the simulated SUT, REVERSED so its directions complement side 1
    // (it provides SetMode, consumes Temperature, provides Speed):
    reverse<IVentilatorAccess> simulatedVentilator;
}
```

Both DOs carry the same binding (inherited here from the interface's `[Binding="Abstract"]`) and, by default, the same (default) virtual network — so CANoe connects the complementary members at measurement start.

### How the Abstract binding decides what connects to what

With the Abstract binding, a `provided` member is matched to a `consumed` member only when **all** of these hold:

1. Same **communication pattern**.
2. Same **virtual network** (members with no user-defined VN share the *default* network — see *Virtual networks* below).
3. Either both members carry the **same `[AbstractBinding::ID="..."]`**, **or** (when no ID is set) they have the **same member name** and a **structurally identical type / method signature / event type**.

So `reverse<>` lines the directions up, and the binding + VN + (ID or name/type) is what wires provider→consumer. Use `[AbstractBinding::ID="..."]` to connect members whose **names differ** (or to disambiguate); otherwise matching is by name + type. Unmatched or ambiguous matches raise a validation warning/error.

> **Common mistake (the one to avoid):** adding `[Binding="Abstract"]` to a single interface and instantiating it once, then expecting communication. Nothing connects, because there is no complementary (`consumed`↔`provided`) counterpart. **Fix:** instantiate a second DO as `reverse<>` of the same interface, bound the same way and on the same virtual network.

## DO references (`reference<>`) and reference containers

A `reference<Interface>` member points to a distributed object instead of containing one (aggregation, as opposed to the `embedded` composition above). A reference may target an `abstract` interface, may be given an initial target, and references can be put in containers of any dimension.

```vcdl
namespace DeviceSimulation
{
    interface IDevice { provided data uint32 deviceId; }
    IDevice realDevice;

    reference<IDevice> activeDevice = realDevice;          // optional initial target
    list<array<reference<IDevice>, 10>> deviceMatrix;      // container of references
}
```

## Inlined DO interface (`object`) — discouraged

A DO can declare its interface inline with `object` instead of referring to a named interface. The interface then gets a *generated* name that is awkward to use from application models, so Vector (and this skill) recommends declaring interfaces separately. Since vCDL 2.0 the `object` syntax cannot be combined with an existing interface.

```vcdl
object DO
{
    provided event int32 Event = 7;
    embedded EmbeddedDO { consumed field float Field = 4.5; }
}
```

## DO interfaces used as data types

A DO interface can be used wherever a normal data type is allowed — as a struct member or a function-prototype parameter. Wrap it in `nullable<>` to allow a `null` initial value, and use a `[DataType] typedef` to give the generated CANoe data type a stable name:

```vcdl
nullable<reverse<IDevice>> link;
[DataType] typedef DeviceView = reverse<IDevice>;
```

## Virtual networks

A **virtual network** (VN) groups distributed objects and supplies **default attribute values** to everything attached to it. Declare one with `virtualnetwork Name;` (namespace level only); any attribute valid on a DO/interface/member may sit on the VN as the group default. Two distinct attributes attach things to VNs — note the singular/plural and the brace syntax:

- **`VirtualNetworks = {VN1, VN2, …}`** (plural, braced **list**) — on an interface / instance / reference / container. The entity is **attached to the first VN in the list only**; the remaining VNs *just contribute their attribute defaults*. So `{VN1, VN2}` means "attached to VN1, but also take attribute defaults from VN2".
- **`VirtualNetwork = VN`** (singular, no braces) — on a **member**. A member belongs to **exactly one** VN. If omitted, it inherits the **first** VN of its parent interface/DO (and if nothing up the hierarchy sets one, the predefined default network). A member-level `VirtualNetwork` **overrides** that inherited VN.

```vcdl
virtualnetwork VN1;

[CommunicationPattern=PublishSubscribe]
virtualnetwork VN2;

[AutoAnnounce]
virtualnetwork VN3;

[VirtualNetworks={VN1, VN2}]   // attached to VN1; VN2 only supplies defaults (e.g. its CommunicationPattern)
interface DOInterface
{
    [VirtualNetwork=VN3]
    provided data int32 memberA;   // override: on VN3 instead of the interface's VN1
    provided data int32 memberB;   // no VN attribute -> inherits the interface's first VN (VN1)
}

[SendReceive]
refine defaultnetwork;             // the predefined default network is configured only via `refine`
```

## Accessing DOs at runtime is out of scope

This skill authors interfaces and DO instances only. Reading or writing DO members, subscribing to value changes, and calling methods happen in an application model — see the `canoe-medtech-se-capl-coding` and `canoe-medtech-se-csharp-coding` skills.

## When a detail is uncertain

If you are unsure about a member-type, accessor, or embedded-DO detail, do not invent syntax. Query the Vector AI Knowledge Server with a natural-language query (e.g. `distributed objects`), then build a minimal example (see `references/data-sources-and-validation.md`) — the build's errors are authoritative.

## Common Mistakes

### Confusing the `abstract` keyword with `[Binding="Abstract"]`

These are different and not interchangeable:

- `abstract interface X { }` — the **`abstract` keyword** makes the interface **non-instantiable** (a base to inherit from).
- `[Binding="Abstract"]` — selects the **abstract binding** (pure simulation). Such an interface **is** still instantiable, and the binding normally needs `import module "Abstract";`.

```vcdl
// WRONG: using the binding attribute to mean "non-instantiable"
[Binding="Abstract"]
interface IBase { provided data int32 x; }
// ... then expecting `IBase b;` to be rejected — it is NOT; Abstract-binding interfaces instantiate fine.

// RIGHT: use the keyword for non-instantiable
abstract interface IBase { provided data int32 x; }
```

See `attributes-and-bindings.md` for the full list of binding attributes.

### Instantiating a DO outside a namespace

DO instances must be declared inside a namespace. Declaring one at file (top) level is rejected.

```vcdl
// WRONG: instance at top level
version 2.0;
IConfiguration configuration;

// RIGHT: instance inside a namespace
version 2.0;
namespace DeviceSimulation
{
    IConfiguration configuration;
}
```

### Omitting `reverse<>` when expecting two-way communication

Adding `[Binding="Abstract"]` to a single interface and instantiating it once creates no communication — there is no complementary counterpart. A `provided` member requires a matching `consumed` member on a second DO.

```vcdl
// WRONG: one DO instance, no complementary side
[Binding="Abstract"]
interface IDevice { provided data float temperature; }
IDevice device;   // nothing to communicate with

// RIGHT: a second DO with reversed directions
[Binding="Abstract"]
interface IDevice { provided data float temperature; }
IDevice          device;
reverse<IDevice> simulatedDevice;   // temperature is now consumed here
```

### Omitting the `embedded` keyword when inlining a DO interface

When declaring an inline DO interface as a member, `embedded` is mandatory. Without it the validator rejects the declaration.

```vcdl
// WRONG: missing `embedded` on an inline interface member
interface IModuleData
{
    status { provided data uint8 health; }
}

// RIGHT: `embedded` is mandatory for an inline interface
interface IModuleData
{
    embedded status { provided data uint8 health; }
}
```

### Adding a direction or member-type keyword to an embedded member

Embedded members take an interface type as their type; they do not use `provided`/`consumed`/`internal` or `data`/`event`/`field`/`method`.

```vcdl
// WRONG: direction keyword on an embedded member
interface IModuleData
{
    provided embedded ISubmoduleData submodule;
}

// RIGHT: no direction keyword
interface IModuleData
{
    embedded ISubmoduleData submodule;
}
```

### Setting a default value on an `in` parameter

Default values on method parameters are only allowed on `out` and `inout` parameters (they are "default out values"). Placing a default on an `in` parameter is rejected.

```vcdl
// WRONG: default value on an `in` parameter
provided method float compute(in int16 mode = 0, out bool ok = true) = 5.6;

// RIGHT: default only on out/inout parameters
provided method float compute(in int16 mode, out bool ok = true) = 5.6;
```

### Attaching `VirtualNetworks` (plural) to a member, or `VirtualNetwork` (singular) to an interface

The two VN attributes have distinct scopes. `VirtualNetworks` (braced list) belongs on an interface/instance/reference; `VirtualNetwork` (single value, no braces) belongs on a member. Swapping them causes a validation error.

```vcdl
// WRONG: plural form on a member, singular form on an interface
[VirtualNetwork=VN1]
interface IDevice { [VirtualNetworks={VN2}] provided data int32 x; }

// RIGHT: plural on the interface, singular on the member
[VirtualNetworks={VN1}]
interface IDevice { [VirtualNetwork=VN2] provided data int32 x; }
```