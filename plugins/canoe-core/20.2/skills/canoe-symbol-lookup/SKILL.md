---
name: canoe-symbol-lookup
description: Use this skill to search and look up FunctionBus data-model symbols in CANoe — namespaces, interfaces, distributed objects (DOs), DO members, struct members, data types, encodings, and system variables — via the CANoe MCP server, and to resolve each symbol's member path, i.e., its canonical fully qualified name, plus the metadata (member direction, encodings, data types) needed to use it. Use it BEFORE writing any code that references a distributed object, its members, or a system variable — never invent a symbol path. Not for network signals (DBC/LDF/ARXML/FIBEX) — those are separate CANoe symbol categories outside the FunctionBus data model.
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Symbol Lookup & Member Path Synthesis

Every CANoe programming language addresses FunctionBus symbols by **qualified name**. The canonical notation is:

```
OuterNamespace::InnerNamespace::doName.memberName.subMemberName
```

- `::` separates namespace segments (and the object name from its namespace).
- `.` descends from the object instance into members and struct sub-members.
- All names are **case-sensitive**.

This skill resolves both the canonical **member path** and the **member metadata** (direction, encodings, types) needed to use it. Never guess a path — search the data model first.

**Scope note:** CANoe's broader symbol universe also includes *signals* (from network databases: DBC/LDF/ARXML/FIBEX). Those are not part of the FunctionBus data model, and not discoverable with this skill's lookup functions.

## Symbol search and lookup via the DataModel config-tree functions

> Symbol search/lookup is currently exposed as config-tree functions on the node `Simulation/DataModel`, invoked via the MCP tool `CANoe_Configuration_Execute`.

Discover the functions with `CANoe_Configuration_GetFunctions("Simulation/DataModel")`, then use the two functions below.

**Both functions are rejected while a measurement is running** (`IsAllowedDuringMeasurement: false`) — do all symbol lookups before starting the measurement, or stop it first.

### 1. `FindDataModelNodes(pattern, kind, maxResults)` — search

- `pattern`: **case-insensitive substring** matched against element names. `"*"` matches all elements of the given kind.
- `kind`: one of `*`, `namespace`, `topLevelNamespace`, `interface`, `dataType`, `distributedObject`, `doReference`, `doInstanceContainer`, `doReferenceContainer`, `systemVariable`, `namedConstant`, `linearEncoding`, `textualEncoding`, `virtualNetwork`, `interfaceMember`, `compositeDataTypeMember`.
- `maxResults`: 1–200.
- Returns matches as `{id, name, kind}`. System-defined namespaces, data types, and encodings are excluded.
- For the member kinds (`interfaceMember`, `compositeDataTypeMember`) the returned `id` is the **enclosing** interface or data type; `name` is the matched member. Resolve the enclosing element with `GetDataModelNode` to get the member's full details.
- `distributedObject` returns only standalone DOs (`DO/…`) — a single instance of an interface. Three related but separate kinds: a DO reference (`DR/…`) points to an existing DO instead of containing one; a DO instance container (`DIC/…`) holds multiple DO instances; a DO reference container (`DRC/…`) holds multiple DO references. (If a kind's structural meaning is still unclear from this note, look it up with the documentation search MCP tool rather than assuming.)

```
CANoe_Configuration_Execute("Simulation/DataModel", "FindDataModelNodes",
                            {"pattern": "battery", "kind": "*", "maxResults": 50})
→ matches: NS/VehicleSystems::Powertrain::Battery,
           IF/VehicleSystems::Powertrain::Battery::IBatteryMonitor,
           DT/VehicleSystems::BatteryStatus,
           DO/VehicleSystems::Powertrain::Battery::batteryMonitorDO, ...
```

An ambiguous member name returns **every** enclosing element — e.g. searching `status` as `interfaceMember` returns both `IF/...::IBatteryMonitor` and `IF/...::IInverterControl` if both declare a `status` member. Disambiguate by resolving the enclosing elements.

### 2. `GetDataModelNode(id)` — lookup

Takes an exact `id`. `id` prefixes: `NS/` namespace, `IF/` interface, `DT/` data type, `DO/` distributed object, `DR/` DO reference, `DIC/` DO instance container, `DRC/` DO reference container, `SV/` system variable, `NC/` named constant, `LE/` linear encoding, `TE/` textual encoding, `VN/` virtual network. The part after the prefix is the `::`-qualified path (e.g. `SV/myNamespace::SysvarDouble`).

What the details give you (per node type):

| Node | Key fields for path synthesis |
|---|---|
| `NS/` | `subNamespaces`, `parentNamespace`, `isSystemDefined`, plus child lists per kind (`interfaces`, `dataTypes`, `distributedObjects`, `systemVariables`, `constants`, …) — all as resolvable ids — and `source[]` (declaration files; see *Where is a symbol declared?* below) |
| `DO/` | `path` (the canonical object path), `parentNamespace`, `implements` (→ `IF/` id), **`isReversed`** (a `reverse<>` instance — flips member writability), `state`, `virtualNetworks` |
| `IF/` | `interfaceMembers[]`: each with `name`, `path` (canonical member path like `…::IBatteryMonitor.status`), `memberType` (`data`/`event`/`field`/`method`, plus `embeddedObject` for embedded DOs — those carry `dataType.implements` → `IF/` id instead of a `semanticDataType`), `memberDirection` (`provided`/`consumed`/`internal`), `semanticDataType` (→ `DT/` id **plus encoding info**: `impl2PhysLinearEncoding`, `raw2PhysLinearEncoding`, `impl2PhysTextualEncoding`, `rawType`, `unit`), field getter/setter prototypes, method `functionPrototype` with parameter directions, `memberInitialValues` |
| `DT/` (struct/union) | `members[]` with `name`, `path`, `semanticDataType` (incl. encodings), union `discriminator` — use this to chain **sub-member** segments |
| `SV/` | `path`, `parentNamespace`, `semanticDataType` (incl. encodings, like interface members), `initialValue`, `isReadOnly` |
| `TE/` | textual-encoding entries plus **`isEnum`** — `true` when the encoding is a vCDL `enum`, i.e. its literals are addressable as `Ns::EnumType::LITERAL` (canonical form; rendering per language skill) |

An unknown or misspelled `id` is a clean error (e.g. `Distributed object not found: DO/...`), not an empty result.

**Watch the two path styles in the output:** interface members use the instance form (`Ns::Iface.member`), while struct **type** members use the type form (`Ns::StructType::member`). For code you always synthesize the **instance** form: `::` up to the object, then `.` for every member/sub-member level.

## Output: the canonical path + metadata

The result of a lookup is the **canonical qualified name** — `::` through the object name, then `.` per member level, `[i]` for container elements:

```
VehicleSystems::Powertrain::Battery::batteryMonitorDO.status.cellArray[2].temperature
```

This exact form is what the DataModel ids use and what CAPL's string APIs (`lookupDistObj`, `resetDistObjValues`) take verbatim. Always report it **together with the metadata gathered during resolution** — `memberType`, `memberDirection` plus the object's `isReversed`, and the `semanticDataType` of every path segment (encodings, `rawType`, unit) — because the language rendering depends on that metadata, not just on the path.

## Hand-off to the language skills

How a canonical path becomes read/write code — separator replacement, value-access prefix/property, representation forms for encoded members, enum literals, sysvar and constant access — is defined in the coding skill of the active language, not here. This routing table is for the **agent writing the code**; a dedicated lookup (sub)agent returns the canonical path + metadata and never opens these skills:

| Language | Rendering rules |
|---|---|
| CAPL | `canoe-capl-coding`: `references/vcdl-declarations.md` (path rendering, operators, permission matrix, encoding specifiers), `references/vcdl-object-access.md` (string APIs), `references/system-variables.md` (sysvars) |
| C# | `canoe-csharp-coding`: `references/distributed-objects.md` (path rendering, `.Value`, enums), `references/value-representations.md` (phys/raw access), `references/system-variables.md` (sysvars) |
| Python | `canoe-python-coding`: `references/distributed_objects_access.md` (path rendering, `copy()`, conversion properties), `references/sysvar_access.md` (sysvars) |

### Writability and `reverse<>` objects

`GetDataModelNode` on a `DO/` returns `isReversed`. A reversed object flips `provided`/`consumed` for every member. The effective rule in all languages: **read anything; write only members that are effectively `provided`** (after applying the flip). Check `memberDirection` on the interface plus `isReversed` on the object before synthesizing a write.

The protection is enforced: writing an effectively-consumed member is a **compile error** in CAPL (`Value '<member>' is read-only`) and C# (`CS0272` — no accessible set accessor), and a **runtime** `AttributeError` (`property '<member>' … has no setter`) in Python.

### Resolution procedure

1. **Search** the name with `FindDataModelNodes` (start with `kind: "*"`; narrow with a specific kind or a longer substring if too many hits).
2. **Disambiguate** — multiple matches or an ambiguous member name: resolve each candidate with `GetDataModelNode` and pick by namespace context; ask the user only if genuinely ambiguous.
3. **Resolve the DO** (`DO/` id): record `path`, `implements`, `isReversed`.
4. **Resolve the interface** (`IF/` id): find the member; record `memberType`, `memberDirection`, and `semanticDataType`. For struct-typed members, resolve the struct (`DT/` id) and repeat for each sub-member level.
5. **Check the encoding of the accessed leaf**: record `impl2PhysLinearEncoding` / `raw2PhysLinearEncoding` / `impl2PhysTextualEncoding` (and `rawType`) from the `semanticDataType` of the segment the access terminates on — the language skills' rendering rules key off this metadata (linear vs. textual/enum vs. unencoded). 
6. **Hand off** — return the canonical path plus the collected metadata. Rendering it into code is the **consumer's** job: the agent that writes the code adapts the path per its own coding skill (see *Hand-off to the language skills*). When symbol lookup runs as a dedicated (sub)agent, do **not** open the coding skills or render anything — return the canonical form and metadata as-is. Validating the resulting code (compile / measurement) is likewise part of the coding workflow, not of this skill.

## System variables

System variables are also `::`-qualified data-model symbols (`SV/Namespace::VarName`) and searchable with `kind: "systemVariable"`. Their canonical name is `Namespace::VarName`; struct/array sysvars chain `.member` / `[i]` segments exactly like DO members.

Sysvars have more varied provenance than DOs: they can be declared directly in vCDL or in a separate `.vsysvar` data source, scoped to the configuration or local to a single test unit, or created dynamically at runtime (e.g. from a running CAPL program) with no declaration file at all — that last case is invisible to `FindDataModelNodes`/`GetDataModelNode` only while the measurement creating it is running, and becomes searchable once that measurement stops.

## Where is a symbol declared? (declaration-source lookup)

The source file of a DO, system variable, or type is recorded on the **top-level namespace**, not on the element itself:

- `GetDataModelNode` on a **top-level** namespace (`parentNamespace: null`) returns `source[]` with one entry **per contributing file** — a vCDL file or a `.vsysvar` data source: `{file, startLine, startColumn, endLine, endColumn}`. `file` is relative to the **configuration directory** — resolve it against the folder of the loaded `.cfg`.
- **Nested** namespaces, `IF/`, and `DT/` nodes return `source[]` with **line spans only, no `file` field** — the spans alone do not identify the file in a multi-file model.
- `DO/`, `SV/`, `DR/`, `DIC/`, `DRC/` nodes carry **no `source` at all**.

Procedure to find where an element is declared:

1. Resolve the element with `GetDataModelNode`; read `parentNamespace`.
2. Walk `parentNamespace` up until `parentNamespace: null` — the top-level namespace.
3. Read its `source[]`. One entry → that `file` (resolved against the config directory) is the declaring file. Several entries → the namespace spans multiple files; identify the exact one by searching the candidate files for the element name (the per-element line spans are not file-attributed, so do not guess from them).
4. Note that `import`-chain files count: the declaring file need not itself be a loaded data source. The loaded root files (absolute paths) come from `CANoe_Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/*")`.

## Common Mistakes

### Inventing a symbol path instead of searching

```
// WRONG — assumed the DO is named BatteryMonitor in namespace Powertrain
$Powertrain::BatteryMonitor.soc = 80;
```

Search first: `FindDataModelNodes("battery", "*", 50)` → the object is actually `VehicleSystems::Powertrain::Battery::batteryMonitorDO`. Unqualified or misspelled paths fail to compile (CAPL/C#) or raise at measurement start (Python) — and string-API lookups (`lookupDistObj`) fail silently with an invalid reference.

### Handing off the path without its metadata

The canonical path alone is not enough to write code. Whether an access needs a representation form (linear encoding), yields a symbolic enum (textual encoding), or may be written at all (`memberDirection` + `isReversed`) comes from the metadata resolved alongside the path — pass it on with the path and let the active language skill's rendering rules consume it. Example: a bare CAPL access to a linearly-encoded member fails to compile ("This value access needs a representation specifier") even though the path itself is correct.

### Treating a DataModel type-member path as an instance path

`GetDataModelNode("DT/VehicleSystems::BatteryStatus")` reports the member `health` as `VehicleSystems::BatteryStatus::health` — that is the **type** path. In code, the instance path goes through the DO: `…::batteryMonitorDO.status.health`.

### Assuming `distributedObject` finds everything object-like

`FindDataModelNodes(kind: "distributedObject")` returns standalone DOs only. DO references, instance containers, and reference containers are the separate kinds `doReference`, `doInstanceContainer`, `doReferenceContainer`. When unsure, search with `kind: "*"`.

### Writing a member that is not effectively provided

A `consumed` member on a normal object — or a `provided` member on a `reverse<>` object (`isReversed: true`) — is not writable from that side. Check direction plus `isReversed` before synthesizing a write; see the permission matrix in `canoe-capl-coding` `references/vcdl-declarations.md` (the rule is language-independent).
