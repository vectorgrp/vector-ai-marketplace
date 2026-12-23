---
name: canalyzer-symbol-lookup
description: Find the exact name of any symbol in a loaded CANalyzer configuration with Symbols_SearchSymbol - system variables (sysvars), namespaces, signals, frames, nodes, SOME/IP and diagnostic symbols - and read or write symbol values during a running measurement. Use this skill whenever a task needs the exact qualified name of a sysvar or signal (for CAPL, C# or Python code, a panel, a test unit, a trace filter or any other setting), and whenever the user asks what something is called, gives only part of a name, asks what a namespace contains, or wants to read or set a value.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANalyzer Symbol Lookup

Copy the `symbolName` of a search row unchanged into code, settings and tool calls. NEVER invent a symbol name. NEVER write a name from memory.
For the type, min, max and initial values of system variables, continue with canalyzer-data-model. For the properties of a network-database symbol, follow the lookup target of its kind to the Database tools.

## Search

- Search for a short part of the name. The search then finds it in every object and container.
- Data types, encodings and value tables are not symbols.
- Use `canalyzer-data-model` to find information for that in the data model.
- Information to encodings and value tables from databases can currently not be retrieved.

Read [data_model_reference.md](data_model_reference.md) for details of data model symbols.

### Containers

The search reports a container, not each element. The row has the index `[0]` or the bare name.

- `[0]` does not prove that element 0 exists. An empty list also reports `[0]`.
- Write the index `[i]` yourself.
- If unsure whether an index exist, you can deal with it in one of two ways:
  - For data model symbols: Read the container size. See *Sizing a container* in `canalyzer-data-model`.
  - For non-data model symbols: Try using the exact index, for example `DeviceArray[2]`.

## Read and write a value

- Read and write the symbol values directly during measurement with `Symbols_GetSymbolValue` and `Symbols_SetSymbolValue`.
- Before writing any symbol value, verify its writable.

