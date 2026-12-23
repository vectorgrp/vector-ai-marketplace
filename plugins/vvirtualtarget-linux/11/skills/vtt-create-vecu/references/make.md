# Adjusting and building

Reached from every branch. Three phases: get a `.vttmake` to work on, bring it
to the wanted shape, build it.

Before applying any checks below, identify the `Build*` element. The Level 3
checks in this file apply only to `BuildIntegrationSut` / `BuildDpa`. Never
apply them to `BuildBswEmulatedSut`:

- Level 3 may inspect `.dpa`, `.dvjson`, Configurator real-target data,
  BSW/SIP packages, VTTMCAL, `Config/ECUC`, generated ECUC ARXML, and DaVinci
  Configurator generation state.
- Level 1 must not require, inspect, derive, or modify any of those artifacts.
  Its inputs are system-description ARXML/CDD files only.

Before touching anything, check for a better-matching sibling `.vttmake` /
`.vttproj` in the same directory. Projects commonly ship several pre-built
variants; offering the right one beats editing the wrong one.

## 1. Get a `.vttmake`

Already have one - skip to phase 2.

Selected a `.vttproj`? Convert that exact file before continuing, even if a
sibling `.vttmake` exists: call `new` with action `convert`, `source` the
absolute `.vttproj` and `file` the absolute output `.vttmake`. Identify the
converted file's `Build*` element and return to `routing.md` before phase 2: a
Level 3 pre-derive template goes to `derive.md`, while an integrated Level 3
or Level 1 project continues here.

Check its restrictions before running:
`MCP search (vVIRTUALtarget): "Only the first SimulationSetup element is converted", "version 8 SP2"`

- The `.vttproj` holds several `SimulationSetup` elements: say which one will
  survive and let the user confirm.
- `file` must be in the source directory, and the converter overwrites it
  silently; a project with several ECUs yields `<base>.<ECU>.vttmake` per ECU
  instead. Check whether `<base>.vttmake` or any `<base>.*.vttmake` already
  exists before converting; never overwrite a sibling candidate. If one exists,
  choose an unused name such as `<base>_fromVttproj.vttmake` in that
  directory and check it too. Keep the original sibling distinct from the
  converted selected project.

The converter is silent about these, with exit `0`; check them before
converting:

- It finds `<name>.ini` and `<name>.vttpm` by the `.vttproj` base name.
  Without the `.ini`, a BSW Emulation project loses e.g. `TaskMappings` and
  `RunMinDuration`: ask before continuing. Without the `.vttpm`,
  `PortMonitoring` is dropped: say so if the user expects it.
- Never rename or copy a `.vttproj` without its siblings: `ProjectName` and
  the sibling lookup follow its base name.

The converter may emit warnings and still exit `0`. Do not treat them as
conversion failures. The warning about the source project being saved with an
older vVIRTUALtarget version is ignored for now.

- `[Warning] The VTTPROJ file was saved with vVIRTUALtarget version <old>... may
  contain incorrect or incomplete information` - ignored for now.
- `The execution environment Standalone SUT does not support user-defined
  system variables of vVIRTUALtarget (activated by the preprocessor definition
  "VTT_ENABLE_CUSTOMVARS")` - the source had custom vars on and the converter
  carried them into `PreprocessorDefinitions`.

Asked only for the conversion? Stop here and report
`Created <absolute path of each .vttmake> from <name>.vttproj.`

## 2. Adjust

Read the project file with `query` and work from `vttmake.md` - it holds what
the schema does not tell: the level boundary, the path bases, the defaults that
matter and the structural traps.

For a user-supplied project file only (SKILL.md rule 6):

- Mention the **level** (`Build*` element) in passing.
- Raise it up front when a `Generate*Project` has no paired `Build*` element,
  unless the user clearly wants project files only. Without one, the run
  generates project files and never compiles.

Change the file with `edit` (`vttmake.md`, "Editing"). For a user-supplied
file, describe the change and get it confirmed first, unless SKILL.md rule 6
applies.

**Level 3 dual-target projects** need one extra check: that their `DpaPath` /
`DvjsonReference` points at the intended project for this build, not a stale
copy elsewhere. For reuse-as-is, check the real-target reference; for a derived
project, check the reference against its derived output. A neighboring `.dpa` /
`.dvjson` is not proof of that relationship. VTTMCAL comes from the BSW
package's buildsnippets only; never add it as a source file. Do not run
`vecu-derive` for a reuse-as-is dual-target route. `VEcuDerive` configures
consumption of derived artifacts but does not prove they exist: a pre-derive
template belongs in `derive.md`. For a confirmed integrated project, use its
build configuration without re-deriving. Before generation, verify that
`SnippetExecutor.RealTargetProject.xml` is in the resolved `RootDir` when
`VEcuDerive` is present. For Level 3, review preprocessor definitions,
`SimulationSetup` ECU identity/channel mappings and `RuntimeSettings/AutostartEcu`
when present or needed by the intended ECU; do not copy the vecu-derive
sample's values by default.

`new` with action `create` already writes a working configuration from the
vVIRTUALtarget defaults of this machine; assume they suit the user's system
and change nothing, with one exception: on a Linux host, its Level 3 file has
`GenerateCMakeProject` but no `BuildCMakeProject`, so it only generates and
never compiles. Add `BuildCMakeProject` with `edit` before building. Do not
inspect `vtt.ini`. **Read what the file actually says; do not
assume a platform, toolchain or configuration.**

### Build from the project file

The `.vttmake` is the single source of truth for the platform, generator and
build configuration. Make any required change there with `edit`, describe it
and get it confirmed first unless SKILL.md rule 6 applies, then build directly
from that file without additional setting overrides. This keeps the command and the project definition aligned for the
next run.

`TargetPlatform` and `CMakeGenerator` / `VsTargetVersion` are single-element
changes; `query` with `schema` tells where each one lives. Change the file,
confirm unless SKILL.md rule 6 applies, build.

### Level 3-only input checks

The following checks are only for `BuildIntegrationSut` / `BuildDpa` projects.
Do not perform them for Level 1.

Use `level3-preflight.md` for the single format-aware active ECUC resolver and
the platform ABI versus `TargetPlatform` check. Report the selected active file
paths and comparison result before building.

### Input checks for either level

- **`ExportFMU` with `Linux_x64`** on a Windows host - reject it.
  `MCP search (vVIRTUALtarget): "Generating on Windows for Linux", "ExportFMU"`
- **Linux host:** only `Linux_x64` with `CLANG` (or no `CMakeGenerator`) or
  `BazelProject` builds; reject anything else (`vttmake.md`, "Two structural
  traps").
- Every file and directory the project references actually exists, except
  Level 1 SWC files in `<EcuOutputDir>\Appl\Source\` that `make` generates
  (`bsw-emulation.md`, "Adding Source Files"). Most
  referenced paths (system description, sources, include folders, plugins)
  only warn (`This path will still be processed`). A missing `DpaPath`,
  `DvjsonPath` or `BswPackagePath` is an error (exit `5`). `RootDir` is
  created if absent. `VsSolutionPath` and `CMakeRootPath` are VttMake
  outputs and need not exist.
  Level 1 exits `4` with **no `Log/` file of any kind** only when no system
  description file is found at all (`No system description found`).
  `MCP search (vVIRTUALtarget): "No system description found", "This path will still be processed"`

  A concrete missing-file message always outranks the bare exit code for
  routing.

The resolver in `level3-preflight.md` is also required by the derive preflight
in `derive.md`; do not implement a second active-ECUC path algorithm.

The following checks remain Level 3-only; do not perform them for Level 1:

- **DaVinci Configurator for `GenerateBsw` / `GenerateRte`:** up to R34 it
  ships in the BSW package; from R35, DaVinci Configurator Classic 6 is
  installed separately on Windows and Linux (on Windows, VttMake also finds a
  Chocolatey install). It must be installed on the host where VttMake runs:
  on a Linux host, DaVinci Configurator Classic 6 comes from APT and sits
  next to the Linux VttMake. From R37, every MICROSAR Classic release generates on
  Windows and Linux; before R37, generating on Linux needs extra Linux
  delivery artefacts in the BSW package. A missing Configurator or Linux
  delivery is an environmental stop.
  `MCP search (vVIRTUALtarget): "Linux-capable DaVinci Configurator Classic", "DaVinci Configurator Classic 6"`
- **Linux host, `.dpa` with generation:** the `.dpa` must name the Linux
  `VttCmd` (not `VttMake`) in `ProjectAssistant/Tools/VTT` with
  `UseLatest="false"`, and reference the `.vttmake` in
  `ProjectAssistant/References/VttProject`. A missing entry is a finding for
  the user; the `.dpa` is their DaVinci project.
  `MCP search (vVIRTUALtarget): "path of the VTT Linux application"`
- **`.vttjson` next to the `.dvjson`, when the build does not run
  `GenerateBsw` / `GenerateRte`:** its `vVIRTUALtargetProjectPath` must name
  this `.vttmake` and its `PathTovVIRTUALtarget` the intended `VttCmd` (empty
  means the one on `PATH`), or VttCntrl generation uses the wrong project or
  installation. VttMake sets it itself when it generates; `VttMake update`
  creates it.
  `MCP search (vVIRTUALtarget): "PathTovVIRTUALtarget", "Edit VTTJSON File"`
- **SIP path: trust the `.dpa`, not the `.vttproj`.** A `.vttproj`'s own
  `SipData/Path` can be stale legacy metadata pointing at a nonexistent
  authoring location while the real path lives only in the `.dpa`. Checking
  the `.vttproj` field alone produces a false "SIP missing".
  `MCP search (vVIRTUALtarget): "does not contain a BSW package"`
- **Stale `.~lock` next to the `.dpa`** from an interrupted DaVinci session
  makes DVCfgCmd open a numbered copy (`Project1.dpa`) and can stall silently
  with no exit code. Clear it if no live DaVinci process holds it. But a
  numbered copy **alone** is not evidence of a stall - it also appears when
  the `.dpa`'s "last opened by" does not match the project being built. Only
  call it a stall if output actually stops.

## 3. Decide `trace`

`VttMake trace` exists **only** for Classic Integration.
`MCP search (vVIRTUALtarget): "Generates the RTE VTT VFB Trace Functions", "excludePatchEcuc"`

Run `trace` before `make` when all of these hold:

- Level 3 (`BuildIntegrationSut` or `BuildDpa`), **and**
- `GenerateRte` is present, **and**
- `GenerateBsw` is present, **and**
- the build will not pass `--excludeDVCfgCmd`.

Otherwise `make` only. Level 1 never traces.

For Level 3 only, before skipping `trace` on the assumption that generation
already happened upstream, verify the configured generation state actually
holds files. When `DpaPath` is used, resolve the DPA's `Folders/GenData` and
`Folders/GenDataVtt` relative to the DPA. "Already generated" is confirmed
wrong on a fresh checkout. For a DPA, inspect the resolved `Folders/Logs` for
existing DaVinci generation state, but keep it separate from the VttMake
stdout/stderr capture folder under the resolved `RootDir\Log`. For a DVJSON,
retain the existing VttMake-summary-based freshness behavior and do not add a
generated-folder rule.

## 4. Build

Build with the `make` tool of the Project Assistant: action `build` with the
absolute path of the `.vttmake`. It runs the plain `VttMake make
<project.vttmake>` on the file on disk in the background and returns at once.
Then call it with action `status` until `state` is `succeeded` or `failed`;
`exitCode` is VttMake's exit code. A real Level 3 generation pass takes several
minutes, so wait between `status` calls instead of calling it back to back.
**No mid-run log reads.** Plan block before, recap after, nothing in between.

**Whatever VttMake prints and is not captured is gone.** The file in `log`
gets all of it, and its last line tells how VttMake ended. Once the build has
ended, copy that file into a fresh `vtt-build-<timestamp>\` folder in the
resolved `RootDir\Log\`: this copy is the captured log that the rest of this
skill reads and reports. Never use Level 1's `EcuOutputDir\Log\`: VttMake
clears it at the start of every `make`. Never a session or temp directory; the
log has to be findable afterwards.
`MCP search (vVIRTUALtarget): "no single log file", "MakeParameters.xml"`

The `make` tool takes no options. Run VttMake on the command line only for what
it does not cover: `trace`, when phase 3 says so, and a `make` that needs a
documented workflow option because the preceding decision explicitly requires
it, such as `--excludeDVCfgCmd` to force-disable `GenerateBsw` and
`GenerateRte`:

```
VttMake.exe trace <project.vttmake>
VttMake.exe make  <project.vttmake> --excludeDVCfgCmd
```

For these command-line runs:

- Tee stdout **and** stderr of each command into the same capture folder, one
  file per command. Create the capture directory first.
- **Capture with a tee only, never through a filter** such as `| rg`: the
  filter overwrites the exit code, so a failed build reads as exit 0. In
  PowerShell use `Tee-Object` and read `$LASTEXITCODE`. In bash, `$?`
  after `| tee` is tee's code: read `${PIPESTATUS[0]}` or `set -o pipefail`.
  Read the exit code before any filtering.
- Run as a **background process and wait for completion** with a generous
  timeout. A real Level 3 generation pass takes several minutes, and a short
  default will kill or auto-background a running build.
- **Do not double-background** - the calling environment's background
  primitive *plus* a trailing `&`. The wrapper then reports "completed" while
  VttMake and DVCfgCmd keep running detached. A real run legitimately spawns
  several detached children; that is not a leak.

### Where the logs land

By default, `RootDir` is the directory containing the `.vttmake`, so the normal
capture location is `<project directory>\Log\`. VttMake's own step logs follow
the use case: Level 3 under the project's log folder, Level 1 under the
resolved `EcuOutputDir\Log\`, while the capture stays in `RootDir\Log\`.
Level 1 has no `DVCfgCmd.log`; its DaVinci log name depends on the steps that
ran.
`MCP search (vVIRTUALtarget): "GenerateAll.log", "DVCfgCmdGen.log", "CMakeBuild.log"`

`RootDir` can be relative and resolve to a sibling of the
project tree under a generic name shared with other projects, or name a folder
that does not exist yet. Resolve it and **say in the report where it landed**.

### Reading the outcome

Exit codes from VttMake (`exitCode` of the `make` tool):
`MCP search (vVIRTUALtarget): "Error while building the project", "Wrong filename extension"`

On a non-zero exit, read
the console summary for the failing step. A compiler or linker error enters the
build-and-fix loop below; a failed BSW/RTE generation step goes to
`generation.md`; for any other failure, name the captured log and the
project's own `Log\` folder and stop.

**Exit `5` is never diagnostic on its own.** It covers several different
stages, among them a missing SIP, a `CpuType` / target-platform mismatch, a
toolchain that is not installed, a BSW/RTE generation failure, and a real
compiler or linker error. Some of these print to the console only and leave no
Vector log. Read the console summary for the failing step before naming a
cause.
`MCP search (vVIRTUALtarget): "The selected build environment is not available", "Cannot proceed"`

A CMake step fails and the console summary gives no cause: read
`CMakeBuild.log` in the step-log folder (Level 3 `RootDir\Log\`, Level 1
`<EcuOutputDir>\Log\`). A failed "Building Visual Studio solution" step: read
`BuildVsProject.log` in the same folder. MSBuild repeats each diagnostic,
with the project path appended; extract the lines matching `: error ` /
`: fatal error `, strip the trailing `[...vcxproj]`, and deduplicate before
counting or comparing errors between passes. For more console detail,
propose `VerboseLevel` in the `.vttmake` (not `-v`) and build from the file as
in phase 4.
`MCP search (vVIRTUALtarget): "Generating CMakeLists", "does not stream CMake output"`

Level 3, a step-1 abort with clean generation logs: search the captured
console file for "is currently set to". If it is there, report both options (a
compatible `TargetPlatform`, or a changed `CpuType` in DaVinci Configurator)
and let the user choose. The check before the build is in
`level3-preflight.md`.
`MCP search (vVIRTUALtarget): "is currently set to", "incompatbile with the target platform"`

`Project status: Succeeded` does not by itself prove a fresh binary exists.
Before reporting a build, scan the captured output for a skipped
"Building Visual Studio solution" or "Building with CMake" step and compare
the timestamp of the SUT binary (the `.dll` / `.so` in `SutOutputDir`) against
the start of the run. Not `.vttsut` or `.vmodule`: a generation-only run
rewrites those too. This is the one exception to the skill's "trust the tools" rule.
`MCP search (vVIRTUALtarget): "No compile ran"`

The authoritative record of a run is VttMake's own end-of-run console
summary, which is why it has to be captured. `MakeParameters.xml` lists only
the steps that ran. `Not available` is not a soft pass. The step count is not
fixed, so read the counter in the output rather than assuming a total. Read
these lines as text; do not build a brittle parse around them.
`MCP search (vVIRTUALtarget): "means the step never ran", "MakeParameters.xml"`

### Build-and-fix loop

A failed compile does not end the run. Fix the cause and run `make` again with
a fresh capture folder; repeat while each pass makes progress. Typical causes
are buggy or incomplete user-supplied sources, source files or include folders
missing from the `.vttmake`, and, on a derived project, the integration
artifacts in `derived-integration.md`. Level 1: unresolved or duplicate
Runnable symbols go through `bsw-emulation.md` section 4; never write SWC
stubs.

An undeclared or unresolved symbol on Level 3: check in this order.

1. Is the file that defines it in the compiled set at all? A file on disk that
   is not in `SourceFiles` (or not matched by a glob) is invisible to compiler
   and linker. Compare the `.vttmake` entries with the file on disk.
2. Is the missing code hardware-dependent (peripheral or board access with no
   vECU equivalent)? Then it needs a stub, or the calling site must be left
   out. Propose it and ask; do not guess. Never stub VTTMCAL or a generated
   BSW symbol.
3. Otherwise add the real source to the `.vttmake`.

Keep every fix minimal and record it: file, change, and the error it resolves.
The cross-cutting rules still hold: never edit generated BSW or static MemMap
files, never hand-add VTTMCAL.

Stop and report a failure when:

- the error lies inside generated BSW/RTE code or a DaVinci generator (after
  `generation.md`),
- the cause is environmental: license, CodeMeter, a missing toolchain, or a
  preflight finding,
- a pass ends with the same errors as the previous one.

When a fix needs information only the user has, ask instead of guessing.

### Slow generation or compile

Not an error. Act only when the user complains or one step is far out of
proportion.

- Level 3, generation slow, user needs no RTE port access in CANoe: ask first,
  then set `GenerateRte/@DisableRteHooks="true"`. It changes what CANoe shows.
  Trimming a `.vttpm` is outside this skill.
  `MCP search (vVIRTUALtarget): "DisableRteHooks"`
- A compile that hangs or runs out of memory instead of printing an error:
  preprocess one source file (`-E`), count the lines and the inclusions of
  `MemMap.h`. Never edit a generated `*_MemMap.h`. If it is still huge, go to
  Vector support.

## 5. Report

For successful builds and actionable warnings, follow the output contract in
`SKILL.md`.

For a failed build, use label/value lines:

```text
Result:   failed
Project:  <absolute project path>
Log:      <absolute captured log path>
Log dir:  <absolute step-log folder: Level 3 RootDir\Log\, Level 1 EcuOutputDir\Log\>
Reason:   <specific preflight finding or exit code>
Fixes:    <fixes applied by the build-and-fix loop, one per line, or none>
```

Use full absolute paths for failure diagnostics. Do not list every generated
artifact after a successful build unless the user asks for details.

Signing is not part of the normal successful summary. An SUT must be signed by
`vtt-sign-sut` or it does not run. A VttMake-generated build environment signs
automatically; a custom build workflow does **not**: say so when one is used.
`MCP search (vVIRTUALtarget): "The signature of", "signing is not carried out automatically"`
