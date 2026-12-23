# BSW Emulation: authoring a Level 1 vECU

Only ARXML (and optionally CDD) files are available, so there is no MICROSAR
BSW package to integrate. vVIRTUALtarget emulates the basic software and runs
the application SWCs on top.

Level 1 has **no VttMcal and no BSW package at all** - it runs on ProRuntime.
Nothing in this branch touches a SIP, `.dpa`, `.dvjson`, Configurator data,
ECUC configuration, or `Config/ECUC` files.

## 1. Collect the input files

Use the `*.arxml` and `*.cdd` files the user gave or the folder holds. A single
ARXML, or an ARXML plus a CDD, is enough: do not inspect the ARXML up front.
Create the project, complete section 3, then build; VTT validates the ARXML itself. Inspect it only
to resolve a blocker, e.g. to find the ECU or SWC type names, or whether the
user's sources cover every SWC.

Level 1 accepts only certain ARXML types:
`MCP search (vVIRTUALtarget): "SYS-EX-SWC", "System Extract of System Description"`.
VTT works best with one ARXML that holds the SWCs and all their dependencies,
e.g. a DaVinci Developer export
(`MCP search (vVIRTUALtarget): "What is the input for the BSW Emulation use case"`).
VTT does not derive port connections between files. If the folder holds a mix
of ARXMLs, check each file's top-level content (system category, SWC types,
ECUC/BSWMD) against the supported types, without reading whole files. Then:

- If one suitable file is complete, use it (plus any CDD) and tell the user
  which files you skip.
- If several files are complete candidates, ask the user which one to use.
- If the inputs are split, recommend a DaVinci Developer export. Use the split
  set only if the user agrees, and warn that port connections between files
  are lost.

Leave the ECU choice to VTT's `Multiple ECUs found` error (below).

Interpret VTT's errors only if the build fails:

- `The system description "<file>" contains the AUTOSAR SYSTEM category
  "ECU_EXTRACT" which is not supported in the BSW Emulation use case.` Workaround:
  in DaVinci Developer, create a Workspace, import the ECU Extract, right-click
  `TopLevelComposition` -> **XML System Export**, and feed the result in.
- `No valid ECU found in ARXML files.` (exit `5`). The input set holds no ECU
  or SWC VTT can use; a single SWC is enough. Ask the user for the missing
  system description files.
- `The ECU "<name>" does not have any SWCs assigned.` The system description
  lacks the SWC-to-ECU mapping. Ask the user for the missing system description
  files.
- `Multiple ECUs found, choose by 'EcuName' which one should be used. Choose
  from: '<a, b>'` (exit `5`, before any build step). Ask the user which of the
  listed ECUs to virtualize, then set `EcuName` in `BuildBswEmulatedSut`
  with `edit` and rerun.

## 2. Create the project

Call `new` with action `create`, `useCase` `BswEmulation`, `file` the
absolute path of the new `.vttmake`, and `systemDescriptions` every selected
ARXML and CDD path, relative to the folder of the `.vttmake`.

`MCP search (vVIRTUALtarget): "Creates an (incomplete) VTTMAKE file", "BswEmulation"`

Do not pass `bswPackage`; it is only for a DVJSON system description, and
for BswEmulation VttMake ignores it with a warning.

`new` writes a complete, buildable skeleton. Platform, compiler and build
configuration come from the vVIRTUALtarget defaults of this machine; assume
they suit the user's system and change nothing. Do not inspect `vtt.ini`.

## 3. Fill in the Level 1 specifics

Several elements inside `BuildBswEmulatedSut` can be added; many are optional
but usually wanted. Add each with `edit`; `query` with `schema` on
`/BuildBswEmulatedSut` lists them.

- Source files: `File` items in `SourceFiles` of the `Generate*Project`
  element, see "Adding Source Files" below.
- The diagnostic variant name, `DiagnosticVariantName`. Optional; omit it
  unless the user names a variant. Valid values are the CDD's `ECU/VAR/QUAL`
  names. Without it, VTT uses the alphabetically first variant; an invalid
  name only warns.
- `FileRef` of `Settings/PortMonitoring`, e.g. `LightControl.vttpm`, if a
  `.vttpm` file is present and not already referenced in the `.vttmake`.

See `vttmake.md` for editing and what the schema does not tell.

### Adding Source Files

VttMake generates one SWC source file per SWC type, holding empty functions for
the Runnables from the system description, at
`<EcuOutputDir>\Appl\Source\<SwcTypeName>.c`; several instances of one type
share a single file (`EcuOutputDir` resolved as described
in `vttmake.md`). A build only compiles the files registered in the `.vttmake`;
an unregistered SWC file fails at link time with `LNK2019: unresolved external
symbol` (Clang, MinGW: `undefined reference to`) for its Runnables.

`new` registers these files as `File` items in `SourceFiles` of the
`Generate*Project` element before they exist; `make` generates them before it
compiles. The first `make` warns `Path '...' does not exist. This path will
still be processed.` for each; that is expected, do not report it. `new` skips
the registration when it cannot pick a single ECU, e.g. with several ECUs in
the system descriptions. These paths follow the ECU output folder at creation
time: when you change `EcuOutputDir`, move the registered SWC file items to
`<EcuOutputDir>\Appl\Source\` with `edit`. With `LibraryType` `Static`, `make`
generates no SWC files, as the user adds them in their own build: remove the
registered SWC file items with `edit`.

Register the SWC `.c` files the user supplied, if any.

Register a file as a `File` item in `SourceFiles` of the `Generate*Project`
element with `edit`. The path is either absolute or relative to the project
`RootDir`, e.g. `./ECU/Appl/Source/<SwcTypeName>.c`. Do not edit the contents
of generated files.

A user file and the generated file of the same SWC type define the same
Runnables, so keeping both fails with duplicate symbols (`LNK2005`; Clang,
MinGW: `multiple definition of`). With `edit`, remove the generated file's
`File` item for each SWC type whose Runnables the user's files define; match by
symbol (the Runnables in the ARXML), not by file name. Keep the items of SWC
types the user did not cover.

Never write SWC stubs by hand instead. If a user file covers an SWC type only
partly, the build's link errors say so; section 4 handles that.

Register only the SWC source files. VttMake adds the RTE sources and
`GenDataVtt` headers it generates, and their include folders, itself.

## 4. Build

An existing `.vttmake` skips section 3: before its first `make`, register the
user's SWC `.c` files that `SourceFiles` lacks, as in "Adding Source Files".

`make` generates the SWC source files before it compiles, so they exist even
after a failed link.

Link errors: the console capture only says the build step `Failed` and names
its build log in `<EcuOutputDir>\Log\`. Read that log **before** the next
`make`, which clears the folder. Unresolved external symbols for Runnables
(`LNK2019` on MSVC, `undefined reference to` with Clang or MinGW) mean a
generated SWC file is not registered. If the user supplied no SWC files and
`query` finds no `File` item in `SourceFiles` at any depth (converted projects
can nest them in `Filter` elements), register every generated `.c` file in
`<EcuOutputDir>\Appl\Source\`. Otherwise register only the generated files
that define one of the unresolved symbols; match by symbol, not by file name.
Then rebuild. Duplicate Runnable symbols (`LNK2005`; Clang, MinGW: `multiple
definition of`) mean a generated file still covers an SWC type the user's
files implement: remove its `File` item, rebuild. If one SWC type gives both
errors, the user's file covers it only partly: stop and tell the user; never
edit the generated file. This is the build-and-fix step for those errors.

Go to `make.md`. Level 1 **never** runs `trace` - `VttMake trace` only exists
for Classic Integration.

`make` also creates further files and folders in the project directory. They
are not the user's concern (SKILL.md rule 6); leave them and do not report
them.
