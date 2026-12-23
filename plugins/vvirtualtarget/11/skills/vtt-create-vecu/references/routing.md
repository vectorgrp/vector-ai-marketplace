# Classifying and routing the project folder

Use this after the initial filename scan in `SKILL.md`, before entering one of
the three routes: Level 1 creation (`bsw-emulation.md`), Level 3 derivation
(`derive.md`), or building an existing project (`make.md`).

A `.dpa` or `.dvjson` without a resolved VTT project means the vECU follows the
Level 3 (Classic Integration) route. `.dpa` is the DaVinci Configurator Classic
project file and `.dvjson` the Configurator 6 equivalent. Both are supported by
`vecu-derive`; a `.dvjson` additionally needs a BSW package directory on the
derive command and in the build project. These are stage-specific paths, not
necessarily the same directory - see `derive.md`.

MCAL artifacts without their `.dpa` / `.dvjson` mean the handover is incomplete.
Ask the user to provide that project file. It is part of every MICROSAR delivery;
do not attempt a vECU from the MCAL artifacts alone.

## Candidate selection

Several candidate project files side by side is normal - projects commonly
ship pre-built variants. **List them with their modified dates and let the user
pick. Never auto-pick, and never edit one when a better-matching sibling
already exists.** First list their modified dates, build generator, and declared
target platform/architecture without reading the DPA or ECUC:

- `.vttmake`: `GenerateVcxProject` with `VsTargetVersion` and `TargetPlatform`,
  `GenerateCMakeProject` with `CMakeGenerator` (for example `MINGW` or `VS2022`)
  and `TargetPlatform`, or `BazelProject`.
- `.vttproj`: show `GeneralPcTargetSettings/CompilerVersion` as declared (for
  example `VS2019_CMAKE`) and `GeneralPcTargetSettings/Platform`; do not infer
  the generator from the compiler name. `Windows-x86` corresponds to
  `Windows_x86` in `.vttmake`.

If a target is absent, including for `BazelProject`, say "platform not
declared"; do not infer it from the compiler, a sibling, or the ECUC. Read a
`.vttproj`'s platform directly for this list; convert the selected project to
determine its `Build*` level, as described below. For candidates whose level is
not established, mark the ECUC comparison "pending classification". Do not
read a DPA merely to complete this preliminary list.

Once the intended project is confirmed as Level 3, resolve its DPA's VTT
reference as described below and **mark the referenced candidate clearly** in
the list, including its path if outside the scan. Resolve that DPA's active
ECUC using `level3-preflight.md` and show one combined platform/ABI result for
each confirmed Level 3 candidate tied to that DPA, for example "Windows x86 /
32-bit - matches active ECUC". If a candidate points to another real-target
project or its reference cannot be resolved, mark its ECUC comparison
unavailable. Only call it a match when the documented VTT CPU and both pointer
sizes agree with the candidate target. The ECUC establishes the ABI, not the
OS: if the target is absent, report the comparison as unavailable rather than
assigning an OS. Report missing or conflicting ECUC data as such, without
inventing a match. Do not inspect a DPA or ECUC for Level 1 candidates.

When the selected project is a `.vttproj`, convert that selected file to a
`.vttmake` before determining its level or building it. A sibling `.vttmake`
does not replace the user's selection. Check the conversion destination for a
collision first; see `make.md`. After conversion, the converted `.vttmake` is
the selected project; do not repeat candidate selection, but still resolve and
confirm any differing DPA VTT reference.

Nothing matched, or the folder is ambiguous: ask whether a MICROSAR BSW
package (`.dpa` / `.dvjson`) exists elsewhere and should go into the vECU.
That answer decides Level 3 versus Level 1.

## Level boundary

The initial filename scan is classification only. Do not inspect the contents
of a `.dpa` or `.dvjson`, or apply any project-specific handling, until the
folder has been classified as Level 3. When a VTT project file exists,
determine the level from its `Build*` element before reading or applying any
level-specific resource guidance. Convert a `.vttproj` to `.vttmake` first so
the `Build*` element can be read. A folder containing only a `.dpa` or
`.dvjson` is already the Level 3 real-target route. Resolve a DPA project
reference first when applicable, then check whether any selected or referenced
VTT project is integrated or still awaiting derivation.

For a Level 3 VTT file, check whether it is an input template awaiting
derivation or an existing derived/dual-target project. `BuildIntegrationSut` and
`VEcuDerive` identify configuration, not completion: the installed vecu-derive
sample ships a `.vttmake` with `VEcuDerive` *before* derivation. Inspect its
location, references, and derived output. Route a template through `derive.md`,
an integrated project through `make.md`; ask if its role remains unclear.
An existing `.vttmake` or `.vttproj` is necessary to identify a configured
dual-target project; VTTMCAL modules in the SIP alone do not establish one.

- `BuildIntegrationSut` or `BuildDpa` is Level 3 (Classic Integration).
- `BuildBswEmulatedSut` is Level 1 (BSW Emulation).
- A `.dpa` / `.dvjson` beside a `BuildBswEmulatedSut` project is an edge case:
  ask whether the VTT project is unrelated or whether the user intentionally
  created a Level 1 extraction that should be built. Do not inspect the
  MICROSAR project unless the user selects the Level 3 route.
- Only Level 3 may use or inspect `.dpa`, `.dvjson`, Configurator
  real-target data, BSW/SIP packages, VTTMCAL, `Config/ECUC`, generated ECUC
  ARXML, `vecu-derive`, or DaVinci Configurator generation state.
- Level 1 must not require, inspect, derive, or modify any of those artifacts.
  The initial filename scan may identify them for classification, but Level 1
  uses only system-description ARXML/CDD inputs and its Level 1 project
  settings.

## Level 3 project-reference routing

After the folder has been classified as Level 3, resolve the selected DPA's
`ProjectAssistant/References/VttProject` relative to the selected `.dpa`. The
initial filename scan is only a classifier, so a reference outside the scanned
directory still identifies a VTT project candidate. If it resolves, check
whether it is integrated or an input template before choosing
`make.md` or `derive.md`.

Once the Level 3 route is established, state the DPA reference explicitly
before asking the user to confirm which VTT project governs. Mark it in the
candidate list even if a same-named `.vttmake` exists; the DPA references the
exact file, not a preferred format.

Preserve an explicitly user-selected `.vttmake` or `.vttproj`. Never silently
replace it with the DPA reference. If both exist and differ, ask which VTT
project governs. If the DPA reference is absent or does not resolve, report that
fact and treat the DPA as having no existing VTT project before continuing to
`derive.md`.

These path bases are independent:

- Paths embedded in a DPA, including `ProjectAssistant` references, resolve
  relative to the DPA directory.
- Relative paths embedded in a VTTMAKE, including `DpaPath`, resolve from that
  VTTMAKE's resolved `RootDir`.

Do not use the DPA directory as the VTTMAKE `RootDir` base, or use `RootDir` to
resolve paths embedded in the DPA.

`vttmake.md` is the reference for the project file format itself - what the
schema does not tell, and how to read and change the file. Read it whenever a
`.vttmake` has to be read or changed.

## Routing scenarios

| Scenario | Required route |
|---|---|
| ARXML/CDD only | Level 1 creation. Do not inspect MICROSAR artifacts. |
| MCAL only | Reject as incomplete and request the `.dpa` or `.dvjson`. |
| `.dpa`, no VTT project after resolving `ProjectAssistant/References/VttProject` | Level 3 `derive.md`; if the SIP contains VTTMCAL, warn and let the user choose derivation (recommended) or a new `.vttmake`. Otherwise check support, prepare inputs, derive, integrate the output, then build. |
| `.dvjson`, no VTT project | Level 3 `derive.md`; if the SIP contains VTTMCAL, offer the same choice; derivation requires `--bsw-package <BSW dir>`. |
| Selected Level 3 `.vttmake` awaiting derivation | `derive.md` with the real-target project, then adapt the derived `.vttmake` before `make.md`. |
| Level 1 VTT project plus `.dpa` / `.dvjson` | Ask whether the VTT project is unrelated or the user intends Level 1. Do not inspect the real-target project first. |
| Selected `.vttproj` | Convert that selected file in its own directory, then determine the level. |
| Level 3 log capture | Resolved `RootDir\Log\vtt-build-<timestamp>\`. |
| Level 1 log capture | Resolved `RootDir\Log\vtt-build-<timestamp>\`, never `EcuOutputDir\Log\`. |
| `SipRelative*` paths | Level 3 only. Do not use them in Level 1. |
