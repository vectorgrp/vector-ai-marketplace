# File Structure, Imports, and Namespaces

Every vCDL file follows the same skeleton: a mandatory version directive, then imports, then namespace blocks that contain artifacts. This file covers that skeleton, the import forms (including `import proto`), multi-file discipline, namespaces (including the reserved `_Generated`), the family of `using` directives, and basic syntax. For what goes *inside* a namespace, see `data-types.md`, `interfaces-and-distributed-objects.md`, and `attributes-and-bindings.md`.

## File layout, in order

A vCDL file is, top to bottom:

1. `version 2.0;` or `version 2.1;` — mandatory, exactly once, first active statement (whitespace/comments and inactive preprocessor blocks may precede it).
2. Zero or more imports (`import "..."`, `import module "..."`, `import proto "..." into ...`) before the first namespace.
3. One or more `namespace` blocks containing every artifact (interfaces, data types, DOs, sysvars, encodings).

As a rule, put your artifacts inside a (named) namespace: types, interfaces, typedefs, DO instances, and sysvars must live in a namespace. (A file does have an implicit anonymous root namespace that can carry top-level directives and refinements — see Namespaces below — but interfaces/types/DOs/sysvars belong in a named namespace.)

In vCDL 2.x, do not assume `using` directives or refinements are valid before the first namespace; keep the pre-namespace section to imports.

## The `version` directive

The language version declaration must be the **first active statement** of the file; whitespace/comments and inactive preprocessor blocks may precede it.

```vcdl
version 2.0;

namespace MyNamespace
{
  // artifacts
}
```

A file without the version directive will fail to load.

**Which version?** Current CANoe versions support both vCDL **1.x** (deprecated) and **2.x**. In vCDL 2.x, only distributed objects are supported (older communication-object modeling is a 1.x topic). Versioning rules are:

- Imported files must share the same **major** version, and that major version must be supported by the CANoe release in use.
- Minor versions within one import cluster may differ; however, each file may use only features allowed by its own declared minor version.

So:

- When **editing** an existing file, **preserve its existing `version` directive** unless the task explicitly includes a version migration.
- When **creating** a new file, use the version your project targets. Prefer `2.1` for new files when the target environment supports it; use `2.0` only when compatibility requires it.
- Within any file, do not use features newer than that file's declared minor version (for example, no 2.1-only feature under `version 2.0;`).

## Imports

There are three distinct import forms. They are not interchangeable. Imports are global-scope statements and cannot be nested inside a namespace, type, or interface. They must immediately follow the `version` statement before any namespace is opened.

### `import "..."` — another vCDL file

Brings in the types, interfaces, and namespaces declared in another vCDL file. The path is **relative to the current file** and should use forward slashes `/` as the separator; backslashes may work on Windows but are discouraged. A bare filename with no directory component resolves to a file in the **same directory** as the importing file.

```vcdl
version 2.0;

import "Types/CommonTypes.vcdl";
import "../shared/DeviceInterfaces.vcdl";
import "CommonTypes.vcdl";              // same directory as this file
```

Unlike a C/C++ `#include`, a vCDL `import` does **not** textually copy the target — it *links* source files together. CANoe determines the full file set recursively from the root files and only then resolves cross-file references, so **circular/cyclic imports are explicitly allowed** and harmless.

### `import module "..."` — a binding module

Brings in the symbols and modules of a binding. Use this when the file references binding symbols (for example attributes qualified with `SomeBinding::...`). The argument is the binding name as a string literal, without a file path or extension.

```vcdl
version 2.0;

import module "PnDeviceEval";
```

### `import proto "..." into ...` — a Protobuf file

Imports a Google Protobuf definition and optionally remaps it into a namespace.

Protobuf imports are available beginning with vCDL 2.1. The file must declare `version 2.1;`.

```vcdl
version 2.1;

import proto "MyFile.proto" into MyNamespace;
```

All three forms combine freely in one file:

```vcdl
version 2.0;

import module "PnDeviceEval";
import "TestingConfig.Types.vcdl";
```

## Split / multi-file discipline

When a model is spread across several files, each file should be self-sufficient about its imports. Do not rely on the order in which CANoe happens to load files, and do not assume that importing file A transitively gives you file B's imports.

Rules every file must follow on its own:

- Explicitly `import "..."` every other vCDL file whose types, interfaces, or namespaces it uses.
- If it uses symbols from a Protobuf definition, add the corresponding `import proto "..." into ...` declaration.
- If it uses any binding symbols (e.g. `PnDeviceEvalBinding::MemberType`), it must also `import module "PnDeviceEval";`.
- Re-state imports the file actually needs, even if a file it imports already imports them.

### Split-file example

A shared types file:

```vcdl
// TestingConfig.Types.vcdl
version 2.0;

namespace TestingConfig
{
  struct DeviceInfo
  {
    string StationName;
    uint32 DeviceId;
  }
}
```

A file that uses those types and a binding — it imports both the types file and the binding module:

```vcdl
// TestingConfig.Cyclic.vcdl
version 2.0;

import module "PnDeviceEval";
import "TestingConfig.Types.vcdl";

namespace TestingConfig
{
  [Binding="PnDeviceEval"]
  interface ICyclicData
  {
    [PnDeviceEvalBinding::MemberType=CyclicData]
    provided data DeviceInfo info;
  }
}
```

A top-level instances file that pulls together the other files — it imports each one it depends on:

```vcdl
// TestingConfig.Instances.vcdl
version 2.0;

import module "PnDeviceEval";
import "TestingConfig.Cyclic.vcdl";

namespace TestingConfig
{
  ICyclicData cyclicData;
}
```

BAD — `TestingConfig.Cyclic.vcdl` uses `DeviceInfo` and a `PnDeviceEvalBinding::` attribute but omits the imports, assuming some other file loaded them first:

```vcdl
// TestingConfig.Cyclic.vcdl
version 2.0;
// (no imports — relies on implicit load order)

namespace TestingConfig
{
  [Binding="PnDeviceEval"]
  interface ICyclicData
  {
    [PnDeviceEvalBinding::MemberType=CyclicData]
    provided data DeviceInfo info;   // DeviceInfo and the binding are unresolved
  }
}
```

### The same file cannot be reached from two `datasources:` roots (diamond rule)

`import` within vCDL is fine with shared and circular dependencies, but at the **`datasources:`** level there is a constraint: the *same* `.vcdl` file must not be reachable from two roots.

Each root (each entry, and each file in an entry's `file-path` list) is compiled on its own, together with everything it imports, and the roots are then merged. If `A.vcdl` and `B.vcdl` are both roots and both import `Common.vcdl`, the merge sees `Common`'s namespace twice and the build fails with `Namespace with duplicate name found: Common`. Listing both files in one entry's `file-path` list fails the same way. The fix is a single root file that imports both, and only that root listed under `datasources:`:

```vcdl
// Root.vcdl  — the only file listed under datasources:
version 2.0;
import "A.vcdl";
import "B.vcdl";
```

See `data-sources-and-validation.md`.

## Namespaces

Namespaces group artifacts and prevent name collisions. Every artifact must be inside one.

```vcdl
version 2.0;

namespace DeviceSimulation
{
  // everything here belongs to DeviceSimulation
}
```

Namespaces may be nested:

```vcdl
version 2.0;

namespace MyNamespace
{
  namespace MyNestedNamespace
  {
    // artifacts qualified as MyNamespace::MyNestedNamespace::...
  }
}
```

The same namespace may be opened more than once within a file, and in several files that are connected by `import`; the build merges the contents. It may **not** be declared in two separate `datasources:` roots: each root is compiled on its own, so two roots that both declare `namespace WaterTank` fail the build with `Namespace with duplicate name found: WaterTank`. This also applies to two files listed in the same entry's `file-path` list. To add artifacts to an existing namespace in a new file, have the new file `import` the existing one and list only the new file as the root (replacing the old entry). Alternatively, add the artifacts to the existing file, or use a new namespace. See `data-sources-and-validation.md`.

A nested namespace can be opened in one line with the `::` scope operator instead of physically nesting braces — handy when re-opening it in another file:

```vcdl
namespace MyNamespace::MyNestedNamespace
{
  // same as nesting namespace MyNamespace { namespace MyNestedNamespace { ... } }
}
```

Using directives and other namespace/reference behaviors worth knowing:

- **Declaration order is irrelevant** to runtime behavior — you may reference an artifact declared later in the same or another file. (Order can affect how artifacts are *presented* in the CANoe UI.)
- **Qualified references** can be relative (`DataTypes::MyInt`) or **absolute** by leading `::` (`::DataTypes::MyInt`, meaning the full path from the root).
- A **`using namespace A::B;`** directive lets you refer to `A::B::X` as just `X` (ambiguities are an error, resolved by qualifying). You cannot rename a namespace.
- A **`using Alias = Some::Type;`** declaration creates a type alias with `using` syntax. This is another namespace-level declaration, so keep it inside a namespace block like other type declarations.
- A **`using attribute`** directive can apply one or more default attributes across a scope, and attributes declared in namespaces may also be brought into scope with a `using` directive instead of always spelling the full namespace path. See `attributes-and-bindings.md` for exact attribute syntax and validity rules.
- Each file has an implicit **anonymous root namespace**. Top-level directives and refinements live there; it is per-file, so a top-level directive affects only that file, not its imports. (In vCDL 2.x, do not use top-level `const` declarations; declare them inside a named namespace instead.)

### The reserved `_Generated` namespace

`_Generated` is reserved for CANoe.

- Never define a namespace named `_Generated`.
- When recreating vCDL from data-model output, **ignore** all `_Generated` namespaces and everything inside them.
- Do not add typedefs (or any other artifacts) for data types inside a `_Generated` namespace.

## Basic syntax

- Statements end with a semicolon `;`.
- String literals use double quotes with C-style backslash escapes, e.g. `"line1\nline2"`, `"a \"quoted\" word"`, `"C:\\path"`. A **verbatim string** prefixed with `@` treats backslashes literally: `@"C:\path\to"` (no doubling needed). Unicode escapes are supported, e.g. `"\u03A3"` for Σ.
- **Verbatim identifiers**: prefix an identifier with `@` to use a reserved keyword as a name, e.g. `@interface`.
- **Numeric literals** may be decimal (`141`), hex (`0x8D`), binary (`0b10001101`), or use exponents/hex-floats (`141E6`, `0x5e.a3P-2`).
- **Time literals** carry a unit: `6s`, `4.56e6 ns` (units include `h`, `min`, `s`, `ms`, `us`, `ns`).
- **Container/struct literals** can be full (`{1, 2, 3}`) or **sparse** by index / member name (`{2: "third", 0: "first"}`, `{member: value}`); `none`/`null` denote an absent optional / nullable value.
- Comments are `// line comment` and `/* block comment */`.

```vcdl
version 2.0;

namespace MyNamespace
{
  // a line comment
  /* a
     block comment */
  struct Message
  {
    string text;   // statement ends with ;
  }
}
```

## Minimal default file template

Use this as the starting point for a new file:

```vcdl
version 2.0;

// import "relative/path/Other.vcdl";
// import module "BindingName";
// import proto "Message.proto" into MyNamespace;

namespace MyNamespace
{
  // interfaces, data types, distributed objects, sysvars, encodings
}
```

## When in doubt

If you are unsure whether a particular import form, path resolution rule, or namespace nesting case behaves as described, do not guess. Query the Vector AI Knowledge Server (e.g. `vcdl`, `data sources`) and read the top hits, or build a minimal example (see `references/data-sources-and-validation.md`) and let the error messages guide you.

## Common Mistakes

### Defining or relying on a `_Generated` namespace

```vcdl
// WRONG
namespace _Generated { /* ... */ }
```

```vcdl
// RIGHT — ignore _Generated entirely
version 2.0;
namespace MyNamespace
{
  // only artifacts you define; nothing from _Generated
}
```

`_Generated` is reserved for CANoe. Never declare a namespace with that name, and when recreating vCDL from data-model output, skip all `_Generated` namespaces and their contents — do not add typedefs or any other artifacts for types that live inside them.

### Declaring an artifact outside a namespace

```vcdl
// WRONG: artifact at file scope
version 2.0;
struct DeviceInfo { string StationName; }
```

```vcdl
// RIGHT: wrapped in a namespace
version 2.0;
namespace DeviceSimulation
{
  struct DeviceInfo { string StationName; }
}
```

There are no top-level artifacts. Every interface, type, typedef, encoding, sysvar, and DO instance must live inside a `namespace` block. Nested namespaces are allowed. Note the converse constraint as well: `typedef`s, `enum`s, explicit `encoding`s, `union`s, and function prototypes must be at namespace level — they cannot be nested inside a struct, interface, or service.

### Missing imports in split (multi-file) models

```vcdl
// WRONG: uses types from TestingConfig.Types but never imports it
version 2.0;
namespace TestingConfig { /* references Types::... */ }
```

```vcdl
// RIGHT
version 2.0;
import "TestingConfig.Types.vcdl";
namespace TestingConfig { /* ... */ }
```

Each vCDL file must explicitly import every externally defined type, interface, or namespace it uses. Do not rely on an implicit import order through other files. Import paths are relative to the current file and use forward slashes.

### Placing an `import` inside or after a namespace block

```vcdl
// WRONG: import appears after a namespace has been opened
version 2.0;
namespace A { }
import "Types.vcdl";
```

```vcdl
// RIGHT: all imports come immediately after the version line, before any namespace
version 2.0;
import "Types.vcdl";
namespace A { }
```

`import`, `import module`, and `import proto` are global-scope statements. They must appear after the `version` directive and before the first `namespace` block — placing one inside or after a namespace is a parse error.

### Forgetting the `version` directive or a trailing `;`

```vcdl
// WRONG: no version directive, missing semicolons
namespace N { struct Counter { int32 count } }
```

```vcdl
// RIGHT
version 2.0;
namespace N { struct Counter { int32 count; } }
```

Every file must begin with a `version` directive (preserve an existing file's version rather than forcing a version change; for new files prefer `2.1` when the target environment supports it, otherwise `2.0`). Every statement — including type and member declarations — ends with `;`.

### Using `::` scope syntax for an import that requires a file path

```vcdl
// WRONG: treating a namespace qualifier as a file import
version 2.0;
import TestingConfig::Types;   // not valid syntax
```

```vcdl
// RIGHT
version 2.0;
import "TestingConfig.Types.vcdl";
```

vCDL imports refer to file paths (as string literals), not to namespace-qualified names. Use the `import "path/to/File.vcdl"` form for vCDL files, `import module "BindingName"` for binding modules, and `import proto "File.proto" into Namespace` for Protobuf definitions.
