# The `.vttmake` file: reference

What the schema does not tell. Read and change a project file only with the
tools `query` and `edit` of the vVIRTUALtarget Project Assistant (MCP server `vector-vvirtualtarget`, see
SKILL.md, Prerequisites). `query` with `schema` tells what a place allows:
members, types, defaults and allowed values.

## Shape

A `.vttmake` has `Settings` and exactly one `Build*` element. Which one it is
determines the vECU level.

| Element | Level |
|---|---|
| `BuildIntegrationSut` | 3 - Classic Integration |
| `BuildDpa` | 3 - deprecated spelling, still valid |
| `BuildBswEmulatedSut` | 1 - BSW Emulation |
| `BuildChiisaiSut` | a fourth build type in the 8.1 schema, outside this skill's scope. Recognise it and say so rather than reporting "no build element found" |

**A file of an older schema version is upgraded only in memory.** `query`
reads it in the newest version; on disk it stays old until `edit` writes it,
which needs `upgrade: true`. Without it, `edit` writes nothing and lists in
`issues` what the upgrade changes or drops in the file. For a user-supplied
file, describe these issues and get the upgrade confirmed first; `edit` keeps
a backup of the old file. An old version on disk can make `make` fail with an
unrelated-looking feature complaint: an element or platform is "not
supported" but looks valid. Then write the upgrade: `edit` with an empty
`operations` list and `upgrade: true`.
`MCP search (vVIRTUALtarget): "is not supported by the element", "before VttMake schema version"`

## Level boundary

`BuildIntegrationSut` and `BuildDpa` are Level 3 only. Only these build types
may contain or use `DpaPath`, `DvjsonReference`, `.dpa`, `.dvjson`,
Configurator data, BSW/SIP packages, VTTMCAL, ECUC configuration,
`Config/ECUC`, or `vecu-derive` artifacts.

`BuildBswEmulatedSut` is Level 1. Do not require, inspect, derive, or modify
any of those artifacts. Level 1 uses its `SystemDescriptionFiles` and optional
CDD files instead.

## `RootDir`

`RootDir` is the base for every relative path in the file. **Default: the
directory of the `.vttmake` itself.** It may be set in `Settings` and inside
the `Build*` element, and the schema says it should be used only once. If you
find it in both places, which one wins is not documented - normalize to a
single occurrence and confirm the value with the user rather than guessing.

This path base is independent of project-file references: paths embedded in a
DPA resolve relative to the DPA, while relative VTTMAKE paths, including
`DpaPath`, resolve from the resolved `RootDir`.

## `BuildIntegrationSut` (Level 3)

- `DpaPath` and `DvjsonReference` are alternatives. Never both.
- `VEcuDerive` activates generation using `vecu-derive` artifacts. It makes the
  generation step expect `SnippetExecutor.RealTargetProject.xml` in `RootDir`.
- `GenerateRte` carries an optional attribute `DisableRteHooks` (default
  `false`). Setting it true also disables port monitoring.

## `BuildBswEmulatedSut` (Level 1)

No `GenerateRte` / `GenerateBsw` and no `trace` - there is no DaVinci project
to generate from.

- `EcuName` picks the ECU instance from the system description. Required when
  the description holds more than one. With exactly one ECU instance, its name
  is the default. Without an ECU definition (SWC-only input), it names the ECU
  VTT creates around the SWCs; default `ECU`.
- `EcuOutputDir` - default `RootDir\<EcuName>`. A skeleton from `new` sets
  neither, so it is `RootDir\<ECU instance name>`, or `RootDir\ECU` for
  SWC-only input.
- `SwcSelection` limits the SWCs. Absent means all of them.
- `SystemDescriptionFiles`: Level 1 paths resolve from `RootDir` unless
  absolute.

## Generation and build elements

**Only one element from each of these two groups may be present:**

- `GenerateVcxProject` | `GenerateCMakeProject` | `BazelProject`
- `BuildVsSolution` | `BuildCMakeProject`

`BazelProject` is stricter than that: when it is present, the schema forbids
`RootDir`, `GenerateCMakeProject`, `BuildCMakeProject`, `GenerateVcxProject`
**and** `BuildVsSolution`. It is self-contained - Bazel drives its own build -
so the "generation element without a build element" trap below does **not**
apply to it. With `BazelProject`, use only relative paths inside the
`.vttmake` directory; `%VAR%` substitution is limited in Bazel's config phase
(it works under CMake).

## Paths: four bases, not two

The `SipRelative*` forms are Level 3-only and resolve against the BSW / SIP
package directory. Do not use them in `BuildBswEmulatedSut`.

| Form | Resolves against |
|---|---|
| `<File>`, `<IncludeFolder>` relative | `RootDir` |
| `<SipRelativeFile>`, `<SipRelativeIncludeFolder>` (Level 3 only) | the BSW / SIP package directory |
| absolute | itself |
| `%VARIABLE_NAME%` anywhere in a path | environment, at build time |

Recursive globs such as `./dir/**/*.c` are supported. `SourceFiles` carries an
optional `IncludeBswTemplates` attribute (default `true`, Level 3 only)
controlling whether DaVinci's generated BSW template files are swept in
automatically.

## Defaults that matter

- `RootDir` - the `.vttmake` file's directory.
- `SutOutputDir` - `RootDir\SUT`.
- Absent `ExecutionEnvironment` / `StandaloneSut` - the SUT runs inside CANoe
  (OpenSUT). `StandaloneSut` starts it as a separate process and always uses
  `DistributedObjects` as the communication interface.
- Level 3: `GenerateRte/@DisableRteHooks` - `false`.
- Level 3: **`AccessToRtePorts` - `true` with `DpaPath`, `false` with
  `DvjsonReference`.** The default flips with the project reference, so a
  `.dpa`-to-`.dvjson` migration silently turns RTE port access off. Set it
  explicitly when migrating.

## Two structural traps

1. **A `Generate*Project` element with no paired `Build*` element** generates
   project files but never compiles. This is the usual cause of "it succeeded
   but there is no new binary". In a user-supplied file, say so up front
   unless the user clearly wants project files only.
2. **`ExportFMU` with `Linux_x64` fails on a Windows host.** On a Windows
   host, reject the combination. Without `ExportFMU`, a Windows host
   generates a `Linux_x64` project but skips its build.

A Linux host builds only `Linux_x64`, from `GenerateCMakeProject` with
`CMakeGenerator` `CLANG` or none, or from `BazelProject`. Windows target
platforms and `GenerateVcxProject` / `BuildVsSolution` are Windows-only;
reject them there. `GenerateCsvFile`, `GenerateZip` and `PluginDlls` are
skipped on Linux with a warning. Paths inside the `.vttmake` and
`.dpa` / `.dvjson` must use `/` on Linux.
`MCP search (vVIRTUALtarget): "Requirements and Restrictions", "VttMake under Linux"`

## Level 3: `.dvjson` instead of `.dpa`

A Configurator 6 project never travels alone - it always needs the BSW package
directory alongside it: `DvjsonReference` holds both the `DvjsonPath` and the
`BswPackagePath`.

The same *requirement for a BSW package* applies when creating a project:
`new` with `bswPackage`, `vecu-derive ... --bsw-package <dir>`.
Derivation uses the real-target BSW directory; the derived `.vttmake` must
reference the package appropriate to its build output. Do not assume the
paths are identical. To migrate an existing project from `.dpa` to `.dvjson`,
replace `DpaPath` by a `DvjsonReference` with `edit` and set
`AccessToRtePorts` explicitly (see "Defaults that matter"). A
`DvjsonReference` build does not imply that `VttMake make` refreshed BSW/RTE
output. When `GenerateRte` / `GenerateBsw` are absent:

- Derived project (`derived-integration.md`): never add them. It needs a
  current real-target generation, which you ask the user for before building
  (SKILL.md rule 8).
- File from `new` with action `create`: add them.
- Any other file, also one converted from a `.vttproj`: ask whether `make`
  shall generate BSW/RTE from now on, and say what that means: VttMake then
  runs DaVinci Configurator itself, so the user no longer has to. Yes: add
  them. No: build without them, from the VTT output the user generates
  outside VttMake.

When they are present, use the captured VttMake summary to confirm which
generation steps ran.

## Editing

Read with `query`: `get` for what the file sets, with the default where it
sets nothing. Change with `edit`: `set`, `add` and `remove`. It checks the
result against the schema and writes all of a call or nothing, so element
order and validity are never your problem. Set the members of a new item in
the same call as its `add`.

Change a file the VTT tools created during this skill run without asking
(SKILL.md rule 6). For a user-supplied file, describe the change and get it
confirmed before `edit`.

**Prefer a clean edit of this file over a `make` command-line override.**
The project file should remain the single source of truth for build settings;
see `make.md`.
