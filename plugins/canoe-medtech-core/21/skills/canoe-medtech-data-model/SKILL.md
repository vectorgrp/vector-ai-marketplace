---
name: canoe-medtech-data-model
description: Describe data model elements with the Simulation/DataModel functions ResolveSymbol, FindDataModelNodes and GetDataModelNode - interfaces, data types (structs, arrays, enums), encodings and units, named constants, virtual networks, distributed objects (DOs), DO references and containers, and system variables. Use this skill whenever a task needs the data type, direction (provided or consumed), writability, reverse state, encoding, unit, enum literals, struct layout, container size or declaring vCDL file of a FunctionBus element - for example before code writes a DO member, when a CAPL access needs a representation specifier, or when the user asks which objects implement an interface. Use it after canoe-medtech-symbol-lookup hands a FunctionBus symbol off, and directly for interfaces, data types and encodings. Not for network signals or diagnostics.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Data Model

This skill gives the **metadata** of an element: direction, member type, data type, encoding and container size. The symbol name comes from `canoe-medtech-symbol-lookup`. This skill never builds it.

## What the functions do not tell you

- `ResolveSymbol` does not check `tail`. An unknown member and an index out of range both resolve without an error. Check each `member` against the interface or struct type. Check each index against the container size.
- `FindDataModelNodes` matches the element's own name, not its namespace path. A member name that several interfaces declare gives one match per interface. Resolve each and choose by namespace.
- Kind `topLevelNamespace` reports each match with `kind: "namespace"`.
- Ignore paths in a `_Generated` namespace. You cannot address them in code.
- A path in an `IF/` or `DT/` node is a **type path**, for example `Veh::Body::IDevice.level`. Do not use it in code. Use the `symbolName` of the search row.

## Sizing a container

`ResolveSymbol` returns the container, never one element. The index stays in `tail`.

| Container | Resolves to | Size |
|---|---|---|
| DO array or list | `DIC/` or `DRC/` | `containerType.size` (array), or `minSize` and `maxSize` (list) |
| Array or list sysvar | `SV/` | `DT/` node in `semanticDataType.dataType`: `minLength` and `maxLength`, or `length` for kind `system variable legacy array` |
| Array or list member of a DO or struct | the enclosing `DO/` or `SV/` | Find the member in the interface or struct type. Read its `DT/` node as above. |

## Writability of DO members

Read any member. Write only a member that is effectively `provided`. A `reverse<>` object (`isReversed: true`) swaps `provided` and `consumed` for every member. Check `memberDirection` and `isReversed` before you write.

## Output for code

Return the `symbolName` of the search row, with your index, together with:

- `memberType` and `memberDirection` of the member, and `isReversed` of the object.
- `semanticDataType` of the accessed leaf: encodings, `rawType` and `unit`. A linear encoding needs a representation form. A textual encoding gives an enum.
- The size of each container on the path.
- Which indices address a DO container (`DIC/`, `DRC/`) and which address an array member. The coding skills render them differently.

| Language | Rendering rules |
|---|---|
| CAPL | `canoe-medtech-capl-coding`: `references/vcdl-declarations.md`, `references/vcdl-object-access.md`, `references/system-variables.md` |
| CAPL2 | `canoe-medtech-capl2-coding`: `references/vcdl-declarations.md`, `references/vcdl-object-access.md`, `references/system-variables.md` |
| C# | `canoe-medtech-csharp-coding`: `references/distributed-objects.md`, `references/value-representations.md`, `references/system-variables.md` |
| Python | `canoe-medtech-python-coding`: `references/distributed_objects_access.md`, `references/sysvar_access.md` |

## Where an element is declared

The source file is on the **top-level namespace**, not on the element.

- A top-level namespace (`parentNamespace: null`) has `source[]` with one entry per file. `file` is relative to the configuration folder. A `.vsysvar` entry has `file` only.

Follow `parentNamespace` up to the top-level namespace. With several `source[]` entries, search the files for the element name. A file in an `import` chain also counts. 
The loaded files are in `Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/*")`.
