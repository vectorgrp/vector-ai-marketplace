# Virtualization from a real-target project

A real-target project (`.dpa` / `.dvjson`) exists and no integrated VTT project
has been established yet; a supplied `.vttmake` may still be a pre-derive
template. There are **two** routes to a vECU from here, and `vecu-derive` is
only one of them.

## First: decide whether you need `vecu-derive` at all

`vecu-derive` derives a virtual MCAL from a hardware MCAL configuration. A
configured dual-target project requires an existing, integrated `.vttmake` or
`.vttproj` pointing at the intended real-target project and using VTTMCAL from
its BSW package. A pre-derive template does not count. If such a project exists,
deriving an isolated copy can disrupt that integration; offer reuse first.

Check the selected project's existing VTT references and BSW package (SIP)
for evidence of a usable dual-target setup. Resolve the DPA's VTT project
reference even if no VTT file was found in the initial scan. A
`Components\Vtt<Module>` folder or component manifest exposing a VTT package
is positive discovery evidence, not proof that a configured dual-target project
exists; absence is not proof that derivation is impossible. Do not infer the
package contract from folder names alone.

| Project evidence | Route |
|---|---|
| Integrated VTT project using package VTTMCAL, and the user wants to reuse it | **Skip `vecu-derive` entirely.** Use `make.md`. Check the buildsnippets if the build later fails on missing VTTMCAL. |
| Integrated VTT project exists, but the user wants an isolated derived copy | Derive - continue below after confirming that choice. |
| No VTT project file resolves, but the SIP contains VTTMCAL modules | Warn that the package has VTTMCAL but no configured VTT project was found. Recommend `vecu-derive`; also offer to create a new `.vttmake` without derivation. Ask the user which route to take. If they choose a new file, call `new` with action `create`, `useCase` `ClassicIntegration` and the `.dpa` or `.dvjson` in `systemDescriptions`; for `.dvjson` also pass the BSW directory as `bswPackage`. Then go to `make.md`. Do not claim the new file proves the dual-target setup works; check the buildsnippets if the build later fails on missing VTTMCAL. |
| No VTT project file resolves and no VTTMCAL evidence is found | Follow the documented DPA/DVJSON derivation workflow below after its post-build check. Missing VTTMCAL evidence alone is not a blocker. |
| Existing VTT file is a pre-derive template | Derive - continue below; the file does not establish a dual-target configuration. |
| Evidence conflicts about whether an existing VTT project is integrated | Ask whether to reuse the existing setup or derive an isolated copy. Do not guess. |

### When a release requires an upgrade package

If the selected route's package contract or release documentation specifically
requires a **VttMcal Upgrade Package**, ask the user for their BSW release
(RXX) and tell them to get the matching package from Vector.

Applying it - including its readme hints - is outside this skill. Once the
package is applied, reassess the selected route. Do not infer an upgrade
requirement solely from missing VTTMCAL discovery evidence.

**Never hand-add VTTMCAL sources to the `.vttmake` as a substitute.** VTTMCAL
only ever enters a build through the BSW package's buildsnippets.

## Deriving with `vecu-derive`

Everything below applies to the case where derivation really is the right
route. `vecu-derive.exe` is in `$env:vVIRTUALtarget_InstallDir\..\vecu-derive\`, **not** in
`Exec64\`; on Linux in `/opt/vector/vvirtualtarget/vecu-derive/`.

The installed MICROSAR Classic example at
`C:\Users\Public\Documents\Vector\vVIRTUALtarget\<version>\Sample Projects\Programming\vecu-derive\MICROSAR_Classic\`
documents both DPA and DVJSON workflows. The Linux installation has no
sample projects; this file and `derived-integration.md` summarize what the
sample does. Its scripts are examples for a specific ECU: inspect the
real-target inputs and adapt the operations and artifacts to the selected
project. The sequence is post-build check, prepare real-target inputs,
derive, integrate the output, then build.

### Delegate the derive workflow

Use multiple subagents on this route. Delegate independent inspections and,
especially after `vecu-derive` succeeds, the context-heavy reading, writing,
editing, and adjustment of the derived vECU described in
`derived-integration.md`. Split work by disjoint artifacts, for example compiler
configuration and headers, CDD/callout integration, and application sources and
`.vttmake` adaptation. Give each subagent the relevant project paths and rules
from this skill, including the prohibition on editing generated BSW or static
MemMap files. Parallelize independent work; sequence tasks that depend on
another agent's output.

Keep the route decision, user confirmations, `vecu-derive` invocation, and
final integration handoff with the main agent. Obtain required approvals before
delegating writes, and have subagents report their changes and unresolved
findings. Review their results together against the `derived-integration.md`
handoff gate before running `VttMake make`.

## Prepare the real-target inputs

Do the post-build check below before changing any files. Confirm the real-target
BSW/RTE generation output needed for derivation is present and current; if it
is stale, ask the user to regenerate the real-target project and wait; never
run DaVinci Configurator yourself (SKILL.md rule 8). Resolve DPA-generated paths
from its declared `Folders/GenData` / `Folders/GenDataVtt` rather than assuming
a fixed output layout (see `make.md`). Then check whether the project contains
hardware-target artifacts that would be carried into the virtual ECU. In both
sample scripts, preparation removes
`IncludeVtt\Compiler_Cfg.h` and `MemMap.h`, and removes files directly
under `GenData\inc` whose names do not start with `Fee`. For
this ECU, those were unwanted real-target compiler, memory-map, and hardware
MCAL artifacts. Neither the directory nor the filename filter proves a file
is hardware MCAL; the `Fee` exception is specific to the sample.

Resolve the corresponding paths in the selected real-target project; locate
the folders by name as described in `derived-integration.md`. Identify
the role of each candidate file and preserve unrelated generated headers;
show the exact justified removals and confirm with the user before deleting
anything from the real-target tree. Apply only the preparation needed for the
selected project's inputs; do not run the sample script as-is on another ECU.

## Command

```
vecu-derive.exe --project <project.dpa> --output <output directory>
```

For a `.dvjson`, the real-target BSW package directory is mandatory:

```
vecu-derive.exe --project <project.dvjson> --bsw-package <BSW dir> --output <output directory>
```

These are real-target inputs to derivation. After derivation, VttMake uses
project and BSW references in the derived `.vttmake`; check those references
against the derived output rather than copying the derive command's input
paths into the build file.

The sample passes `--post-config-file PostConfiguration.yaml` in both cases to
add ECU-specific VTT system variables and OS resources. Use a post-configuration
file only when the selected ECU needs those changes; adapt the sample YAML
rather than applying it unchanged. The sample also passes `--force` for a clean
rerun, which overwrites an existing output directory; never copy that option
without the confirmation below. Prefer a new output folder per run.

Options:
`MCP search (vVIRTUALtarget): "--post-config-file", "--post-config-level", "Overwrite a potentially existing output directory"`

**Confirm the constructed command line before running. Never pass `--force`
(`-f`) without asking** - it deletes the previous output.

Before a `--force` rerun on an output you have already integrated: copy the
output's `Log\` folders and every file you changed or added (see the change
list in `derived-integration.md`) to a backup outside the output directory.
After the rerun, reapply the changes from that list; for generated files with
USERBLOCKs, merge only the block contents (`derived-integration.md`), never
restore a whole old file over a newly generated one.

Note `-b` is overloaded: `--bsw-package <directory>` for a MICROSAR DVJSON
project, `--basic-software-artifacts <file>` for the third-party YAML form. A
third-party (non-MICROSAR) form using `--arxml-artifacts` and
`--basic-software-artifacts` exists but is out of this skill's scope.

`vecu-derive` phases:
`MCP search (vVIRTUALtarget): "During the preparation phase", "configuration-specific source code part"`
Application and third-party sources can still be referenced externally by the
`.vttmake`.

The project path bases remain independent during derivation. Paths embedded in
a DPA, including its project references, resolve relative to the DPA directory.
After a VTTMAKE is selected or created, relative VTTMAKE paths, including
`DpaPath`, resolve from that VTTMAKE's resolved `RootDir`. Do not use one base to
resolve paths belonging to the other project format.

Do not carry an old `--post-config-file` across a major version without
checking its schema.
`MCP search (vVIRTUALtarget): "The schema of the post-configuration file was changed"`

## Pre-derive post-build check

Before constructing the command, check for post-build variants using the
format-aware active ECUC resolver in `level3-preflight.md`. Do not duplicate its
path rules, search by filename, or substitute a similarly named artifact.

- For a `.dpa` or a `.dvjson`, inspect the resolved active ECUC set for the
  `IMPLEMENTATION-CONFIG-VARIANT` values `VARIANT-POST-BUILD-LOADABLE`,
  `VARIANT-POST-BUILD-SELECTABLE`, and `VARIANT-POST-BUILD`. Ignore
  `PostBuildLoadableSupport`, `PostBuildSelectableSupport`, and
  `PostBuildLoadable/@CurrentConfigurationPhase`; they describe capability,
  not the active variant; for a `.dvjson` the same holds for
  `environment.postBuildLoadableSupport` and
  `environment.postBuildSelectableSupport`.

If such a variant is found, tell the user that post-build loadable and selectable
variants are not supported yet, then continue; `vecu-derive` can still succeed.
If a required file cannot be resolved or read, say so and continue; do not
search for or hand-add a substitute.

## Exit codes

`MCP search (vVIRTUALtarget): "Successful derivation process"`
On exit `5`, read generatin report in `<output>\VirtualizedECU\Output\Log`; do not guess.

`vecu-derive` may warn that modules "cannot be migrated ... no target definition".
These do not stop derivation. Relay them as one `Warnings:` line in the final report;
act on them only if the build later fails in one of those modules.

`vecu-derive` detects multi-driver instances (several instances of the same
driver module) itself and continues. Mention
them only if it prints a warning about them, and relay that warning as is.

## Result

```
<output>\VirtualizedECU\VirtualizedECU.vttmake
```

## Integrate and adapt the derived project

Follow `derived-integration.md` after derivation succeeds, including its handoff
gate, before running VttMake.

## Next

After the handoff gate in `derived-integration.md`, go to `make.md` with the
derived `.vttmake`.
