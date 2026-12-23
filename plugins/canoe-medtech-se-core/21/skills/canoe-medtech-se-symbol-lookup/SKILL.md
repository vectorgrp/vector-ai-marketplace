---
name: canoe-medtech-se-symbol-lookup
description: Find the exact path and metadata of any symbol in a built CANoe MedTech Server Edition configuration with Symbol_Search and Symbol_Resolve - signals, distributed object (DO) members, system variables (sysvars), nodes, frames and PDUs. Use this skill whenever a task needs the exact path of a symbol for CAPL, C# or Python code, a test unit, or any other setting, and whenever the user asks what something is called, gives only part of a name, or asks what a namespace or node contains. Never invent a symbol path. Needs a build from Configuration_Build; CANoe MedTech Server Edition has no live read or write of a running measurement's values.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Server Edition Symbol Lookup




Copy the `path` of a search line, or the `fullPath` a resolve answers, unchanged into code and settings. Never write a path from memory.

Both tools need a build: call `Configuration_Build` first, or either refuses with `NotBuilt`. They read the **last successful build**, not the files on disk — if a configuration already exists in this session, build it again if needed and reuse it rather than reopening the project or creating a different configuration just to search; either one drops the existing build. After editing a `.vcdl`, database or `.vsysvar` file, build again before looking up what changed — symbols come from the build, not the files.

## Search

`Symbol_Search({"pattern": "...", "restrictToKinds": [...]})` writes every match to a JSON Lines file in the workspace and answers only `{count, file}`. Read the file back; each line holds `path`, `type` (`Branch` when symbols lie below it, `Leaf` otherwise) and `kind` when the line resolves as one — network, database and other container lines have no kind, so never pass them to Resolve.

- `pattern` is a glob: `*` matches within one segment, matched against the whole path (from the first segment) when it contains `::`, otherwise against the name alone. Matching ignores case.
- `restrictToKinds` narrows to any of `signal`, `do`, `sysvar`, `node`, `frame`, `pdu`; omit it to search every kind.
- A name matches with or without its index (`Arr` matches `Arr[0]`); a DO member matches by its own name or by path.
- A network (and each of its databases) has a line of its own with no kind: `CAN1` matches it unless `restrictToKinds` is given, and it cannot be resolved; search `<Network>::*` to list its databases.
- Every call overwrites the file.

## Resolve

`Symbol_Resolve({"path": "...", "kind": "..."})` answers that symbol's metadata directly — there is no separate metadata/data-model lookup step as there is in CANoe DE.

| `kind` | Path shape | Resolves against |
|---|---|---|
| `sysvar` | `Namespace::Variable`, or its bare name, with `.Member` for a member and `[i]` for an element — an array resolves only through an element (`Ns::Arr[0]`) | Any loaded `.vsysvar` |
| `do` | `Namespace::Instance.Member`, with `[i]` for an element; may start at the instance | Any loaded vCDL data source |
| `signal` | `[[Network::[Database::]]Node::]Signal`, or in full `Network::Database::Node::FrameOrPdu::Signal` | A network database |
| `frame` / `pdu` | `[[Network::[Database::]]Node::]Name` — resolves only under the node that transmits it | A network database |
| `node` | `[Network::[Database::]]Node` | A network database |

Names are case-sensitive. A path reachable through several networks or nodes resolves through the first alphabetically (a signal through its transmitter) — `networkName`/`nodeName` on the answer say which one. A path that genuinely names several different symbols is `AmbiguousSymbolPath`, with the candidates in `detail`; narrow it with a network, node or namespace.

### What each kind answers

- `signal` — `fullPath`, `readOnly` (false when `nodeName` transmits it), `comment`, `minValue`, `maxValue`, `unit`, `valueType`, `networkType`, `databaseName`, `networkName`, `nodeName`, `frameOrPduName`, `signalName`.
- `do` — `fullPath`, `readOnly` (true when the member is consumed), `comment`, `minValue`, `maxValue`, `unit`, `valueType`, `direction` (`Provided`/`Consumed`/`Internal`), `memberPath` (the path up to the member, e.g. `Chassis::Brake1.Pads` for `Chassis::Brake1.Pads[0].Wear`), `subMembersPath` (the rest, e.g. `[0].Wear`).
- `sysvar` — `fullPath`, `readOnly`, `comment`, `minValue`, `maxValue`, `unit`, `valueType`, `namespaceNames` (outermost first), `sysVarName`, `memberNames` (the members along the path; a member the type does not declare is refused with `SubMemberOrDataTypeNotFound`), `initialValue` (the declared initial value as text, absent when none is declared; a data variable's bytes read as two-digit lowercase hex joined by `-`, e.g. `0a-ff`).
- `node` — `fullPath`, `networkType`, `databaseName`, `networkName`, `nodeName`.
- `frame` — the same four plus `frameName`.
- `pdu` — the same four plus `pduName`.

`valueType` is shared across kinds: `baseType` (`String`/`Integer`/`Bool`/`Float`/`Double`/`Bytes`/`Enum`/`Void`), `typeName` (the library's name, e.g. `uint16`, `float`, `boolean`), `bitCount`/`isSigned` (Integer and Enum only), `encoding` (String only), `names` (Enum only — value tables on signals, sysvars and linearly encoded DO members do not come through).

A signal with a linear conversion (a physical_value encoding) resolves as its physical type (`Double`/`Float`), so the answer has no raw `bitCount`/`isSigned`. If the raw bit width is needed, read it from the signal's definition in the network database (LDF/DBC/ARXML) and label it as the raw width.

An element of a dynamic DO `list<>` (e.g. `Lst[999]`) resolves without checking the index against the list's current length. Take its real length from the vCDL or at runtime. A fixed-size array (`array<T, n>`) index past n-1 is refused. `networkType` can also read a misleading value for some bus types (seen reading `CAN` for an ARINC 429 network) — go by `networkName` and the environment's own network declaration instead of trusting `networkType` blindly.

## Refusals

- `SymbolNotFound` — the path names no symbol of the given kind; `known` lists the kinds it does resolve as, possibly none. Try one of those, or a path from a `Symbol_Search` line. For a sysvar it also means a missing index on an array, or an index on a non-array.
- `AmbiguousSymbolPath` — the path names several distinct symbols, listed in `detail`. Narrow it.
- `InvalidQuery` — the path is malformed or does not fit the kind.
- `InvalidValue` — the path names a container, struct or array rather than a leaf; name a member or element that holds a single value.
- `SubMemberOrDataTypeNotFound` — the type declares no such member, or a fixed-size array no such index; search the type's members.
- `ContainerIndexOutOfRange` — a sysvar array index lies past its last element.
- `NoSymbolOfTypeLoaded` — the build holds no symbol of that kind at all.
- `NotBuilt` — call `Configuration_Build` first.

## No live values

CANoe MedTech Server Edition's symbol tools answer static metadata from a build, never a running instance's current value — there is nothing in CANoe MedTech Server Edition like DE's `Symbols_GetSymbolValue`/`Symbols_SetSymbolValue`. To observe or drive a value at runtime, use the active-language coding skill's own mechanism (CAPL/C#/Python code running inside the instance).
