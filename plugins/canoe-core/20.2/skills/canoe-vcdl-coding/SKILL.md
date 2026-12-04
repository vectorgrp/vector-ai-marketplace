---
name: canoe-vcdl-coding
description: Use this skill when writing, reviewing, editing, importing, or validating vCDL (Vector Communication Description Language) files for Vector CANoe — .vcdl/.vCDL files that define namespaces, interfaces, distributed objects, data types (structs, enums, typedefs, arrays/lists, unions), constants, interface members (data/event/field/method with provided/consumed/internal direction), attributes and bindings, encodings (linear and textual), system variables, and the preprocessor, plus importing them as CANoe data sources. Do NOT use for accessing vCDL symbols from CAPL, C#, Python, or other consumer-side CANoe code — use the appropriate coding skills for runtime access.
license: MIT
metadata:
  version: "1.0"
  author: Vector Informatik GmbH
---

# canoe-vcdl-coding

vCDL is a **declarative** description language, not a procedural one. It looks superficially like C/C++ (braces, `struct`, `enum`, `int32`), and that resemblance is exactly where mistakes come from: `typedef` reads backwards from C, there is no statement-level logic, types carry attributes, and every artifact must live in a namespace. This skill exists so you stop assuming C/C++ semantics apply.

vCDL files are loaded by CANoe as **data sources**. From their contents CANoe builds the FunctionBus data model — the **distributed objects (DOs)** that runtime consumers in CANoe then use. Writing vCDL is therefore both a *language* task (get the syntax right) and a *lifecycle* task (validate and re-import so the change reaches the data model).

## File-Edit Conventions

- Preserve the `version` directive, every `import` / `import module` statement, and all namespace declarations.
- Carry forward existing artifacts (interfaces, types, DOs, sysvars) that are not part of the requested change.
- Apply the smallest change that meets the request. Use a write → validate → fix → re-import loop.
- **Remove before editing:** if the exact vCDL file is currently loaded as a data source in CANoe, remove that data source before editing the file on disk. This prevents conflicts with the loaded model. Once edited, re-import the file as a data source. See `references/data-sources-and-validation.md` for details.

## vCDL workflow

1. Identify the task context: a single file or a split/multi-file model, which bindings are in play, who is the provider and who is the consumer of each member, and whether the file is currently loaded as a data source.
2. **Survey the existing data model** — unless the configuration is clean (no data sources loaded), search the already-defined symbols first with the `canoe-symbol-lookup` skill: which namespaces, types, DOs, and sysvars exist, **where they are declared** (declaration-source lookup), and with which properties. New artifacts must not collide with existing names or duplicate existing definitions, and edits must go into the file that actually declares the symbol.
3. Inspect the existing `.vcdl` / `.vCDL` inputs the user provides or references, and any imported files they depend on.
4. Consult the relevant reference from the routing table for the areas being modified.
5. Write the vCDL. Keep every artifact inside a namespace; lead the file with a `version` directive (`2.0` or `2.1` — preserve the existing one when editing) and the required imports.
6. Validate and re-import (`ValidateAndImport`). Fix every reported error, re-validate until clean, then import. No vCDL change is "done" until it validates against the data model. See the *Validation* section for the full syntax and loop; full lifecycle details are in `references/data-sources-and-validation.md`.

## Program structure: every vCDL file

A vCDL file is, in order:

1. A mandatory `version` directive — `version 2.0;` (or `2.1;`), the first statement of the file.
2. Zero or more `import "..."` / `import module "..."` statements (immediately after `version`, before any namespace).
3. One or more `namespace` blocks containing all artifacts (interfaces, data types, DOs, sysvars, encodings, constants).

There are no top-level artifacts: types, interfaces, typedefs, and DO instances must be declared inside a namespace. Statements end with `;`. Comments are `// line` and `/* block */`.

## Cross-cutting rules for all vCDL work

These rules apply consistently across vCDL authoring:

### 1. Everything lives in a namespace; `_Generated` is reserved

All artifacts belong to a namespace (nesting is allowed). Never define a namespace named `_Generated` — it is reserved. When recreating vCDL from data-model output, **ignore** all `_Generated` namespaces and their contents, and do not add typedefs for data types inside them.

### 2. Declarative, not C — the syntax traps

- `typedef` is written **`typedef Name = Type;`** (name first, type after `=`), the reverse of C/C++. `typedef Temperature = int16;`, not `typedef int16 Temperature;`.
- There is no executable code, no functions with bodies. Methods are *declarations* (prototypes), not implementations.
- Containers are written with angle brackets and sizes: `array<T, N>`, `list<T>`, `list<T, max>`, `list<T, min, max>` — not `T[]`.

### 3. Reserved keywords

`data` is the member-type keyword in interface declarations (`provided data int32 x;`). The vCDL compiler currently accepts it as a struct-member name, sysvar name, or method-parameter name — but avoid it as an identifier for clarity and forward-compatibility. (For a method parameter holding record data, name it `recordData` rather than `data`.) If the validator ever reports a reserved-keyword conflict, rename the offending identifier and re-validate.

### 4. Direction is mandatory on interface members; you author both sides

Every interface member carries a direction — `provided`, `consumed`, or `internal` — and a member type — `data`, `event`, `field`, or `method`. `provided` is output from CANoe's perspective; `consumed` is input; `internal` is local. The vCDL author declares both the provider and consumer view; which CANoe node fills which role is decided later (and `reverse<>` can invert directions on the consumer side). Members that reference or contain DOs can optionally be marked with the `embedded` keyword.

A `Binding` attribute alone does **not** connect anything: communication flows `provided`→`consumed` between **two** DOs, so a working model instantiates one side from the interface and the other from `reverse<>` of it, both bound (e.g. the `Abstract` binding matches them by virtual network + name/ID). A common mistake is omitting the reversed consumer or forgetting the binding — see **Connecting two DOs** in `references/interfaces-and-distributed-objects.md` for the complete pattern.

### 5. Attributes are inherited and can be overridden

Attributes (`[Name=Value]`, often namespace-qualified like `[Binding::Attr=Value]`) attach to interfaces and members. An attribute set on an interface applies to all its members; if the same attribute is set on a member, the member's value wins (like inheritance overrides in OOP). Namespace-qualified attribute names require the defining namespace; bindings referenced by attributes must be brought in with `import module "..."`. Several attributes may be combined comma-separated in one bracket (an "attribute group") or split one-per-line — the grouping is purely cosmetic; this skill writes one per line by convention, not by requirement.

### 6. Validate and re-import after every change

After modifying a vCDL file, always validate it against the data model and re-import it as a data source. This is the vCDL equivalent of compiling — it is the only way to catch errors and the only way the change reaches the distributed-object model. This applies to every change, no exceptions.

## Routing table

This skill is organized by topic. Consult the matching reference for your task — the syntax variants, attribute rules, and grammar constraints in those files are not reproduced elsewhere, and C/C++ memory is an unreliable guide in this declarative language. Each reference file contains a `## Common Mistakes` section that lists the most frequent errors for that topic area.

| If the task touches | Open this reference |
|---|---|
| `version` directive (2.0 / 2.1, preserve existing), `import` / `import module`, link-not-copy & circular imports, split/multi-file discipline & the diamond rule, relative import paths, nested `namespace` blocks & the `A::B` shortcut, `using namespace`, `using` type aliases, `using attribute` directives, the `_Generated` reserved namespace, literals (verbatim ids/strings, hex/binary/time/sparse), file templates | `references/file-structure.md` |
| Primitive types (`bool`, `int1...int64` / `uint1...uint64`, `int`/`uint` = 64-bit, `float`, `double`, `string` + encoded variants, `time`, `bytes` vs `list<uint8>`, `void`), `array<>` / `list<>` / `map<>` containers (incl. `list<T,min,_>` and expression lengths), `struct` (nested, `embed`), `union` (including discriminator syntax), `bitfields` (prefer alternatives in new models), fixed-layout attributes (`BitCount`/`RawBitCount`/`RelOffset`/`Optional`), `typedef` (`typedef Name = Type;`), `const` declarations, reserved keywords | `references/data-types.md` |
| `interface` definitions, single & multiple inheritance (`: Base, …`), the `abstract` keyword vs the `Abstract` binding, member directions (`provided`/`consumed`/`internal`), member types (`data`/`event`/`field`/`method`), `field { get; set; notify; }`, methods (defaults, named prototypes and `typedef`-based function signatures), `embedded` DOs, DO references (`reference<>`), interface reversal (`reverse<>`), **connecting two DOs (provider + reversed consumer + a binding) and the Abstract-binding matching rules**, `refine`, `object` inline DOs, virtual networks, DO instantiation (single, `array`/`list` incl. 3-param DO lists), initial values | `references/interfaces-and-distributed-objects.md` |
| Attribute syntax `[Name=Value]` & comma-separated groups, trailing placement, flag/name-less shorthands, namespace-qualified attributes (`Binding::Attr`) & `using`, attribute inheritance and member-level override, the `Binding` attribute, **available bindings (Abstract/MQTT/DDS/SOME-IP/WebSocket/SIL Kit/…)**, the `Serialization` attribute, custom attributes, `import module "..."` for binding symbols | `references/attributes-and-bindings.md` |
| `enum` (base type, auto-increment, `[Display]`), linear `encoding` (`where` range syntax, contiguity/coverage, mandatory encoded type, float restrictions), textual `encoding`, impl/raw/phys value model, typedef encoding attributes (`Impl2Phys`, `Raw2Phys`, `RawType`, `Unit`) | `references/encodings-and-enums.md` |
| `sysvar` declarations, sysvar initial values (constant expressions), container/struct/named-type sysvars | `references/system-variables.md` |
| The preprocessor: `#define`/`#undef`/`#if`/`#ifdef`/`#elif`/`#else`/`#endif`, `#region`, `#pragma`, conditional parsing, externally-defined constants | `references/preprocessor.md` |
| Importing/validating a vCDL file as a CANoe data source: `ValidateAndImport` (`validateOnly`), the remove-before-edit rule, exact-path matching, transient issues & severities, the validate → fix → re-validate → import loop, the diamond rule and single-root model structure, Windows path JSON encoding | `references/data-sources-and-validation.md` |

For tasks spanning multiple areas — e.g. an interface that uses a typedef'd, encoded type and is imported across split files — check the matching references for each; the syntax rules across these topics must all align.

## Skill boundary: authoring vs. accessing

This skill is about **authoring** vCDL files (and importing/validating them). **Accessing** the distributed objects a vCDL file declares at runtime — reading/writing DO members, listening to value changes, calling methods — belongs to the consumer-side coding skills for the target runtime context (for example simulation code, tests, or other CANoe program models). To search the imported symbols and synthesize the qualified member path for a consumer language, use the `canoe-symbol-lookup` skill.

This skill is structured around the tools needed to author and validate vCDL:

- **CANoe documentation search MCP tool** — semantic search over the CANoe help (find vCDL syntax/attributes/bindings/encodings/concepts with a natural-language query).
- **CANoe configuration tool (`CANoe_Configuration_Execute`)** — loads/validates/imports vCDL as CANoe data sources (the `ValidateAndImport` / remove / list operations in `references/data-sources-and-validation.md`).

## When you're stuck

If a vCDL construct, attribute, binding, or encoding is unclear — either not fully detailed in these references or genuinely ambiguous — do not guess the syntax. Instead, use these resources in order:

1. **Expand the relevant reference** in this skill (listed in the routing table above).
2. **Search the CANoe help** via the documentation search MCP tool with a natural-language query (e.g. `distributed objects`). The CANoe documentation is the authoritative source for vCDL semantics.
3. **Validate a minimal example** with `ValidateAndImport` (`validateOnly: true`) — the validator's error messages and syntax rules are the final word. Write a small test file with just the construct in question, run the validation, and read the result.
