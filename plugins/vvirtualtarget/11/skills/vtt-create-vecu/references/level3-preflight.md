# Level 3 active ECUC and platform preflight

Use this procedure only after the project is classified as Level 3
(`BuildIntegrationSut` / `BuildDpa`, or a real-target `.dpa` / `.dvjson` with no
resolved VTT project). `routing.md` uses it when comparing Level 3 candidates;
`derive.md` uses the active ECUC resolver for its post-build check; `make.md` uses
both checks before building. Never inspect these artifacts for Level 1.

## Active ECUC resolver

Use this single format-aware resolver for every Level 3 check that reads the
active ECUC. Resolve every path relative to the file that declares it, and
report the full path of each selected file.

- For a `.dpa`, resolve `ProjectAssistant/ECUC/Active` relative to the DPA.
  Treat `Folders/ECUC` only as the ECUC directory root; never glob it for an
  assumed active file.
- If `ProjectAssistant/EcucSplitter` is present, resolve every
  `Splitter/@File` relative to the DPA. The active ECUC set is the aggregate
  file plus all declared splitters.
- For a `.dvjson`, resolve `arxmlProjectContent` relative to the DVJSON. The
  resolved JSON file must exist and be readable before continuing. Then resolve
  `content.ecuc.activeEcuc.file` relative to that JSON file.
- If `content.ecuc.splitters.fileList` is present, resolve every entry relative
  to that same JSON file. The active ECUC set is the active file plus all
  declared splitters.
- Require the resolved project-content JSON and every selected active-set file
  to exist and be readable. A missing declared project-content, active, or
  splitter file is a preflight finding; do not search for a similarly named
  artifact.
- Do not substitute `ECUC/Derived`, `*.Initial.arxml`, recommended IFP ECUC,
  `content.ifp.ecuc.file`, or `*.ecuc.Postinitial.arxml` for a declared active
  file.

## Platform ABI versus TargetPlatform

After a Level 3 `.vttmake` is selected or created, compare its target platform
with the platform ABI in the resolved active ECUC set. Read the platform data
only from these exact `DEFINITION-REF` values, never with a generic text
search:

- `/MICROSAR/VTT/VTTEcuC/EcucGeneral/CPUType`
- `/MICROSAR/VTT/VTTEcuC/EcucGeneral/SizeOfRAMPointer`
- `/MICROSAR/VTT/VTTEcuC/EcucGeneral/SizeOfROMPointer`
- `/MICROSAR/VTT/VTTvSet/vSetPlatform/vSetCPUType`
- `/MICROSAR/VTT/VTTvSet/vSetPlatform/vSetSizeOfRAMPointer`
- `/MICROSAR/VTT/VTTvSet/vSetPlatform/vSetSizeOfROMPointer`

The values may be in one aggregate ARXML file or in the declared splitters.
For a DPA only, also read and report these legacy compatibility candidates when
present:

- `/MICROSAR/vSet/vSetPlatform/vSetCPUType`
- `/MICROSAR/vSet/vSetPlatform/vSetSizeOfRAMPointer`
- `/MICROSAR/vSet/vSetPlatform/vSetSizeOfROMPointer`

They are not an automatic replacement for absent `VTTvSet` data. Never use
non-VTT `EcuC` or `vSet` values as a DVJSON substitute.

Read `TargetPlatform` from the active `GenerateCMakeProject` or
`GenerateVcxProject` element in the selected or created `.vttmake`. If neither
element supplies it, report platform unavailable and do not infer one. Map the
platform to the required CPU type and RAM/ROM pointer sizes:
`MCP search (vVIRTUALtarget): "CPU32Bit", "Size of RAM Pointer"`

For a multi-candidate selection, summarize the comparison in one result per
candidate (for example, "Windows x86 / 32-bit - matches active ECUC"), not as
three separate ECUC values. A 32-bit ECUC alone cannot identify Windows or
Linux. If the target is not declared, say the comparison is unavailable. Report
the active ECUC file path; give exact definition references and values when
explaining a mismatch, missing data, or conflict. Missing documented VTT
containers mean incomplete platform data. If available candidates conflict,
report the conflict and stop the preflight; do not choose a winner or prescribe
an edit. ARXML uses `CPUType` / `CPU32Bit`, while VttMake diagnostics use
`CpuType` / `Cpu32Bit`.
