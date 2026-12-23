---
name: vtt-create-vecu
description: >-
  Produces a virtual ECU (vECU/SUT) with vVIRTUALtarget: creates or adapts a
  *.vttmake from a project folder, builds it with VttMake, and fixes compile
  errors on the way. Also converts a GUI project (*.vttproj) into a
  *.vttmake without building. Use for "virtualize my ECU", "build a vECU",
  "make a vttmake", "run vecu-derive", "turn this MICROSAR project into a
  vECU", "convert vttproj to vttmake", "make a vttmake from my GUI project",
  "convert my GUI project to the CLI format", or a folder holding .dpa,
  .dvjson, .vttproj, .vttmake or ARXML files. Covers Level 1 (BSW
  Emulation) and Level 3 (Classic Integration). Not for a running vECU,
  runtime performance, CANoe network mapping, .vttsut / .vmodule import,
  NVRAM, calibration, or CfG5-to-CfG6 migration.
license: MIT
metadata:
  author: Vector Informatik GmbH
argument-hint: "[project-folder]"
---

# Creating a virtual ECU with vVIRTUALtarget

vVIRTUALtarget builds virtual ECUs from a `*.vttmake` project file. This skill
takes a project folder to a built vECU: classify the folder, produce or adjust
a `.vttmake`, then build it.

The core idea: keep the user's cognitive load low and make creating a VTT
project easy. The user hands over a folder and gets a vECU; they never need to
read or approve the `.vttmake` the tools produce.

## When to use

Use when the goal is a vVIRTUALtarget project file or a built vECU (SUT).

**Do NOT use this for**, and say so rather than improvising:

- Fixing failures inside generated BSW/RTE code or the DaVinci generators.
  On a failed generation step this skill reads the log summary
  (`references/generation.md`), reports the failing generator and first error,
  and stops; compile errors elsewhere go through the build-and-fix loop in
  `references/make.md`.
- Anything about a **running** vECU: `VttPlatformEmu_ConsumeTicks`, infinite
  loop detection.
- **Channel/network mapping and the CANoe node TCP/IP stack**.
- **Importing a `.vttsut` / `.vmodule` into CANoe**, **NVRAM** (`.nvram`)
  behavior, and **timing measurement**.
- **Port monitoring and RTE port access** (`.vttpm`), and the VFB trace
  functions beyond the `trace` / `make` decision below.
- **Calibration** (XCP, A2L, `hex-converter`, `CalibrationBenchVise`).
  Exception: updating an A2L file after each build with the ASAP2 Updater is
  `vtt-asap2-updater-post-build`.
- Migrating a project between DaVinci Configurator versions.

Each of those is a real, documented area - it is simply not this skill.
Point at Vector support rather than guessing:
<https://support.vector.com/kb?id=kb_article_view&sysparm_article=KB0023756>

## Prerequisites

Everything runs through the vVIRTUALtarget Project Assistant (MCP server
`vector-vvirtualtarget`) and the installed vVIRTUALtarget executables. No
Python, no helper scripts.

The Project Assistant (`vtt-project-assistant`) ships with vVIRTUALtarget. Its tools `query`
and `edit` are the only way this skill reads or changes a `.vttmake`; its tool
`new` creates one, also from a `.vttproj`, and its tool `make` builds one. If its tools are not available,
tell the user that the server failed to connect; do not fall back to the
command line for what it covers.

For vVIRTUALtarget behavior, options or messages this skill does not cover, search the
vVIRTUALtarget help with the `search` tool of the Vector AI Knowledge Server (`vector-ai-knowledge`)
before guessing. A line `MCP search (vVIRTUALtarget): "kw1", "kw2"` means:
call that `search` tool with product `vvirtualtarget_11.0` and those keywords.
The name in parentheses is the help product, not an MCP server: the
vVIRTUALtarget Project Assistant (`vector-vvirtualtarget`) has no `search` tool
and is not used for this.

| Tool | Windows | Linux |
|---|---|---|
| `VttMake` | `$env:vVIRTUALtarget_InstallDir` (the `Exec64\` folder) | `/opt/vector/vvirtualtarget/`, on `PATH` as `vttmake` |
| `vecu-derive` | `$env:vVIRTUALtarget_InstallDir\..\vecu-derive\` - its own top-level folder, not `Exec64\` | `/opt/vector/vvirtualtarget/vecu-derive/` |

`MCP search (vVIRTUALtarget): "Exec64\VttMake.exe", "own folder"`

Commands and paths in this skill use the Windows form. On Linux, drop
`.exe`, write paths with `/`, and call VttMake as `vttmake` or by its full
path; the other tools are not on `PATH`.

## Step 0: Verify the installation

1. Windows: read `$env:vVIRTUALtarget_InstallDir`.

   **It points at the `Exec64\` folder (with a trailing backslash), not the
   install root.** So `VttMake.exe` sits directly in it, and the install
   root - which is what `vecu-derive\`, `VttPlatformEmu\bin\` and the rest
   hang off - is its parent. Never append `Exec64` to it.
   `MCP search (vVIRTUALtarget): "vVIRTUALtarget_InstallDir", "RegisterVTTComponents.exe"`

   Linux: no environment variable is set. The Debian package installs to
   `/opt/vector/vvirtualtarget/`, with no `Exec64` folder: `VttMake` sits
   directly in it, next to `vecu-derive/` and `VttPlatformEmu/bin/`.

   Resolution order: a path the user gave explicitly, then the env var
   (Windows) or `/opt/vector/vvirtualtarget/` (Linux), then `PATH`, then ask.
   **Never guess.** No working `VttMake` is a hard blocker.

   Windows machines commonly carry a dozen versions side by side. The env var
   decides which is active - do not assume the newest is the one in use.

2. Run `VttMake.exe version`. Record it. `version` needs neither a license nor
   CodeMeter, so it is a safe install check. A CodeMeter problem shows later,
   in `make` or signing.

3. Run `VttMake.exe help` and record which subcommands exist.
   `MCP search (vVIRTUALtarget): "VttMake.exe help", "Outputs a description of the available commands"`

An unrecognized command exits `3` and prints `Command line option "<x>" is not
recognized.` Exit codes:
`MCP search (vVIRTUALtarget): "Error while building the project", "Wrong filename extension"`

Only when a MinGW build later misbehaves: check which MinGW VttMake uses.
`MCP search (vVIRTUALtarget): "MinGWInstallationPath", "MinGW-w64"`

## Step 1: Classify the folder

Scan the folder for `*.vttmake`, `*.vttproj`, `*.dpa`, `*.dvjson`, `*.arxml`,
`*.cdd`, and MCAL artifacts. Read `references/routing.md` before selecting a
route; it classifies the project, resolves any DPA VTT reference, and lets the
user choose among multiple candidates. The table below is only a summary:

| Found | Meaning | Go to |
|---|---|---|
| `.vttmake` | existing project or pre-derive template; determine its level and role | `references/make.md` for Level 1 or integrated Level 3; `references/derive.md` for a Level 3 template awaiting derivation |
| `.vttproj` | existing project in older format; convert the selected file to classify it | `references/make.md` for conversion, then return to `references/routing.md` to choose the route |
| `.dpa` or `.dvjson`, **and** a `.vttmake` or `.vttproj` | candidate existing VTT project or template; determine its level from `Build*`, then its role | Level 1: ask first, per the Level 1 + DPA edge case in `references/routing.md`; `references/make.md` for integrated Level 3; `references/derive.md` for a Level 3 template awaiting derivation |
| `.dpa` or `.dvjson`, no VTT project file in the scan | real-target route; a DPA reference may still identify an existing VTT project | resolve the reference in `references/routing.md`, then `references/derive.md` if none resolves |
| only `.arxml` / `.cdd` | no BSW package - Level 1 | `references/bsw-emulation.md` |
| MCAL files or folders, no `.dpa` / `.dvjson` / VTT project | incomplete MICROSAR handover is likely | ask the user for the missing `.dpa` / `.dvjson` before choosing a route |

`references/vttmake.md` is the project-file reference; read it whenever a
`.vttmake` has to be read or changed. Keep Level 1 separate from all MICROSAR
real-target data as specified in `references/routing.md`.

## Cross-cutting rules

These apply to every branch.

1. **One consolidated plan block before the first write**, then act.
   On the `references/derive.md` route, use multiple subagents for independent,
   context-heavy work, especially inspecting and adapting the derived vECU after
   `vecu-derive`. Follow the delegation and handoff rules there.
2. **Never edit generated BSW implementation or static MemMap files** such as
   `*_MemMap.h` and `MemMap_Compatibility.h`. For a derived project, the
   integration step may extend `GenDataVtt\Compiler_Cfg.h` and copy the
   required compiler templates and CDD headers into the derived `GenDataVtt`;
   these are targeted exceptions, not permission to edit other generated files.
   See `references/derived-integration.md`.
3. **Never hand-add VTTMCAL sources.** VTTMCAL only enters a build through the
   BSW package's buildsnippets. Treat `Components\Vtt<Module>` and package-manifest
   VTT entries as positive discovery evidence only; their absence does not prove
   VTTMCAL is absent. Classify a dual-target setup only with an existing,
   integrated VTT project file. Without one, warn if the SIP contains VTTMCAL
   and ask whether to derive (recommended) or create a new `.vttmake` - see
   `references/derive.md`.
4. **Trust the tools.** A `make`, `new`, `VttMake.exe` or `vecu-derive.exe`
   call that exits 0 is correct - do not re-read or
   re-parse its output to verify. Put the effort into the inputs beforehand and
   into non-zero exit codes afterwards. One exception: before reporting a
   **build**, check the console summary for a skipped build step and the SUT
   binary's (`.dll` / `.so`) timestamp - exit 0 also covers a generate-only run.
5. **Ask one question at a time.** Derive from the folder first; ask only what
   the folder cannot answer.
6. **Files the VTT tools created during this skill run are not the user's
   concern.** This covers e.g. a `.vttmake` from `new` or `vecu-derive`:
   change it without asking, and do not
   show its contents or changes. Rule 2 still limits which generated files may
   be edited. Files the user supplied keep every confirmation step: describe
   the change and get it confirmed before `edit`, except fixes from the
   build-and-fix loop in `references/make.md`, which are listed in the final
   report instead.
7. **No invented versions or figures.** A gap gets a positive framing plus the
   support link, never "unsupported, end of story":
   <https://support.vector.com/kb?id=kb_article_view&sysparm_article=KB0023756>
8. **VttMake runs DaVinci Configurator, nobody else.** Never run `DVCfgCmd`
   or `dvcfg-b` yourself and never tell the user to: Level 3 generation for
   the virtual target goes through `GenerateRte` / `GenerateBsw` in the
   `.vttmake`. Only a real-target generation, which VttMake cannot do, is
   asked of the user.

## Output format

Plain text only.

When the build succeeds, use one concise sentence. If a `.vttproj` was
converted, use:

```text
Created <project>.vttmake from <source>.vttproj and successfully built the
vECU with vVIRTUALtarget VttMake. The vECU and auxiliary files are in
<absolute SutOutputDir>.
```

For every other successful route, use:

```text
Successfully built the vECU with vVIRTUALtarget VttMake. The vECU and
auxiliary files are in <absolute SutOutputDir>.
```

Add a short `Warnings:` line only for actionable non-blocking warnings, such as
deprecated compilers or generators, target-platform recommendations, or
invalid or unavailable port-monitoring entries. Do not report the warning that
the source project was saved with an older vVIRTUALtarget version for now.

If the build-and-fix loop in `references/make.md` changed any file, follow the
sentence with a `Fixes:` list, one line per change: file, what changed, and
the error it resolved. Mark files the user supplied, so the user knows their
sources were modified.

Report a failure only after the build-and-fix loop has stopped. Then report the
failure, the relevant captured log path, the step-log folder (Level 3 `RootDir\Log\`, Level 1 `<EcuOutputDir>\Log\`), the
specific preflight finding or exit code, and the fixes applied so far.
Use full absolute paths for failure diagnostics. Keep successful-build
summaries concise unless the user asks for details.

## Common pitfalls

A tool failed, hung, or gave a strange result: read `references/pitfalls.md`.
Skip it otherwise.
