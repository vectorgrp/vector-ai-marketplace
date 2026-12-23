---
name: canalyzer-data-model
description: Describe system variable data model elements with the Simulation/DataModel functions ResolveSymbol, FindDataModelNodes and GetDataModelNode. Use this skill whenever a task needs the data type, writability, unit, struct layout or container size - for example before code writes a system variable, when a CAPL access needs a representation specifier. Use it after canalyzer-symbol-lookup hands a data model symbol off. Not for network signals or diagnostics.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANalyzer Data Model

This skill gives the **metadata** of a system variable: data type, container size, struct layout. The symbol name comes from `canalyzer-symbol-lookup`. This skill never builds it.

## What the functions do not tell you

- `ResolveSymbol` does not check `tail`. An unknown member and an index out of range both resolve without an error. Check each `member` against the struct type. Check each index against the container size.
- `FindDataModelNodes` matches the element's own name, not its namespace path.
- Kind `topLevelNamespace` reports each match with `kind: "namespace"`.
- Ignore paths in a `_Generated` namespace. You cannot address them in code.
- A path in an `IF/` or `DT/` node is a **type path**, for example `Veh::Body::IDevice.level`. Do not use it in code. Use the `symbolName` of the search row.

## Sizing a container

`ResolveSymbol` returns the container, never one element. The index stays in `tail`.

| Container | Resolves to | Size |
|---|---|---|
| Array or list sysvar | `SV/` | `DT/` node in `semanticDataType.dataType`: `minLength` and `maxLength`, or `length` for kind `system variable legacy array` |
| Array or list member of a struct | the enclosing `SV/` | Find the member in the struct type. Read its `DT/` node as above. |

## Output for code

Return the `symbolName` of the search row, with your index, together with:

- `semanticDataType` of the accessed leaf: encodings, `rawType` and `unit`. A linear encoding needs a representation form. A textual encoding gives an enum.
- The size of each container on the path.
- Which indices address an array member. The coding skills render it differently.

| Language | Rendering rules |
|---|---|
| CAPL | `canalyzer-capl-coding`: `references/system-variables.md` |
| CAPL2 | `canalyzer-capl2-coding`: `references/system-variables.md` |

## Where an element is declared

The source file is on the **top-level namespace**, not on the element.

- A top-level namespace (`parentNamespace: null`) has `source[]` with one entry per file. `file` is relative to the configuration folder. A `.vsysvar` entry has `file` only.

Follow `parentNamespace` up to the top-level namespace. With several `source[]` entries, search the files for the element name. A file in an `import` chain also counts. 
