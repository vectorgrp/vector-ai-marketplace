# Integrate and adapt the derived project

Read this after `vecu-derive` succeeds and before moving from `derive.md` to
`make.md`. `vecu-derive` produces a starting point, not a build-ready
integration of the real-target application. Both sample scripts adapt the
output under `<output>\VirtualizedECU\` before invoking VttMake. Inspect the
corresponding sources and destinations for the selected ECU, and make these
changes where applicable.

## Keep a change list

Record every file you add, copy or change under the derived output, and every
`.vttmake` entry, as you go. The final report's `Fixes:` list comes from it,
and a `--force` rerun of `vecu-derive` needs it to reapply the work
(`derive.md`).

## Steps

Locate the real-target folders by name (`GenData`, `IncludeVTT` /
`IncludeVtt`) in the real-target project or SIP. Prefer a path the DPA declares
(`Folders/GenData`); otherwise scan for the name. Do not assume its parent
folder. If several folders match, ask the user.

1. vecu-derive writes `Output\Source\GenDataVtt\Compiler_Cfg.h`, which only
   includes the VttMcal template `_Compiler_Cfg.h`. Supplement it with the
   compiler configuration templates of the remaining BSW:
   - Copy the needed templates (`_Compiler_Cfg_*.h` or `_Compiler_Cfg.*.h`)
     into `GenDataVtt\`. The sample's MBP/MCP/MEP/MSP set is an example, not a
     fixed list. Take them from the same BSW/SIP release you build against;
     do not mix releases. Never copy the real target's own `Compiler_Cfg.h` or
     `MemMap.h`.
     `MCP search (vVIRTUALtarget): "_Compiler_Cfg.h template for VttMcal", "real target's own monolithic"`
   - Include each after `_Compiler_Cfg.h`, each followed by
     `#undef COMPILER_CFG_H`: the templates share that include guard, so
     without it every later include is silently skipped.
   - Add ECU-specific definitions, such as compiler abstraction macros
     (`<MODULE>_CODE`, `<MODULE>_VAR`) for application, CDD or MCAL modules no
     template covers, only when the build reports them missing. Do not copy
     the sample's definitions. Group the additions under comments that name their
     source.
   - Edit only `GenDataVtt\Compiler_Cfg.h`; never `_Compiler_Cfg.h` or the
     copied templates.
2. If vecu-derive logs `Info|Configured Cdd(s)`, use the CDD names on that line
   to identify the Complex Device Drivers requiring manual integration. Find
   their real-target code, especially `*_Cbk.h` callback headers; copy required
   headers from the real-target `GenData` folder to derived
   `Output\Source\GenDataVtt\` where applicable, and integrate needed sources.
   The sample's `SomeCdd_Cbk.h` names are examples, not a fixed list. Resolve
   missing artifacts before `VttMake make` to avoid compilation errors.
3. Check whether generated configuration headers from the real-target project
   are still needed by the derived build but were not carried over. Copy only
   the required headers into the corresponding derived `GenDataVtt` location;
   for example, the TC399 integration copies selected headers from the
   real-target `GenData\inc` into `Output\Source\GenDataVtt\inc`.
4. Check whether VTT-specific application callback headers must accompany the
   application's sources. Copy the required headers into the derived
   application include directory; for example, the TC399 integration copies
   selected headers from the real-target `IncludeVTT` into the derived
   `IncludeVtt`.
5. Adapt the derived `VirtualizedECU.vttmake` to include application sources,
   needed third-party sources, include folders, compiler definitions, build
   settings, simulation setup and startup settings. Most real-target application
   software and its include directories may be needed: obtain the file and
   directory list from the user, or propose one from the real-target project
   and get their approval before adding it. The sample replaces the file
   with a customized `VirtualizedECU.vttmake` containing absolute paths and
   selected hardware integration/Fee sources. Use the derived file as the
   starting point and incorporate only the selected ECU's needs; **never
   hand-add VTTMCAL**.
   Check the derived file's `DpaPath` or `DvjsonReference` and, for DVJSON, its
   `BswPackagePath` against the derived output layout. The sample's replacement
   file references `VirtualizedECU.dvjson` and `..\`, even though the DPA script
   copies it too; those literal paths are not a general rule or a ready-made DPA
   configuration. Relative VTTMAKE paths resolve from its `RootDir`, not from
   the original real-target project directory.
   Evaluate the sample's `MICROSAR_DISABLE_MEMMAP` preprocessor definition,
   `SimulationSetup` ECU identity/channel mappings, and
   `RuntimeSettings/AutostartEcu` for this ECU. Their sample values are not
   universal build requirements.
   Verify that any remaining external source and include paths resolve to the
   intended project files.

After adding include folders, if the build uses an `IncludeVtt` directory,
check it for `MemMap.h` and `Compiler_Cfg.h`. If present, rename those
conflicting headers so the compiler finds the derived versions in `GenDataVtt`
first. Check every `IncludeVtt` path used by the build, including external
real-target or SIP folders found by name; confirm the exact renames
with the user before changing real-target files. Do not rename other headers
merely because they are in `IncludeVtt`.

Finally, before `VttMake make`, locate the generated virtual MCAL/OS callout
stub (`Os_Callout_Stubs.c` in the sample's
`Output\Source\Templates\` directory). Compare its `USERBLOCK` sections with
the real-target OS stub and carry over applicable user code, including startup
hooks. Preserve the derived generated code and USERBLOCK markers rather than
replacing the whole file. The markers are comment lines such as
`* DO NOT CHANGE THIS COMMENT!  <USERBLOCK OS_Callout_Stubs_ErrorHook>` and
`* DO NOT CHANGE THIS COMMENT!  </USERBLOCK>`; match blocks by the name in the
opening marker. Back up the file, replace only the lines between a matching
pair, and compare with the backup afterwards: every marker and every line
outside the blocks must be unchanged. Do not use a multi-block regular
expression over the whole file. For platform-independent BSW modules such as `EcuM`
and `BswM`, locate their real-target stubs, check whether they were carried
into the derived build, and verify their callbacks and user code remain valid
for this vECU. Integrate the required stubs if they are missing; do not assume
a derived `*_Callout_Stubs.c` exists for each module. Empty stubs may compile
but fail at runtime.
`MCP search (vVIRTUALtarget): "only one file for callout stubs", "platform-independent basic software modules"`

`MemMap.h` and `*_MemMap.h` in the derived project are empty by design; do not
populate these files to compensate for the MinGW ECU-reset limitation.
`MCP search (vVIRTUALtarget): "vecu-derive does not support memory mapping"`
This does not describe headers generated by a separately configured
`VttMemMap` module, whose mapping behavior depends on the compiler and
configuration. These integration copies and the extended `Compiler_Cfg.h` are
specific exceptions to the rule against editing generated/static BSW files; do
not edit generated BSW implementation or static MemMap files.

**Third-party or OEM stacks** delivered with the SIP (for example under
`ThirdParty\<Pkg>\Supply`) usually bring their own `*_MemMap.h` files from a
real-target-only folder, full of target-compiler `#pragma section` lines.
Never edit or include those. Create empty headers with the same names in a
vECU-owned include folder of the derive output (for example
`<output>\VirtualizedECU\IncludeVecu`), add that folder to the include
folders, and record it. This follows the empty-MemMap approach of
`vecu-derive` and is not an edit of a static MemMap file.


## Expect several build-and-fix passes

A derived integration rarely compiles on the first `VttMake make`; the
build-and-fix loop in `make.md` is an expected part of this route. Fix each
error with the steps above: missing `Compiler_Cfg.h` definitions, CDD,
configuration or callback headers, application sources or include folders.

## Do not "fix" a missing generated header

A derived project must **not** get `GenerateRte` / `GenerateBsw` added to make a
missing upper-layer header appear. `vecu-derive` guarantees a functional MCAL
only. A missing generated header means the real-target output was not carried
over - fix that instead.

## Post-derive checklist and handoff gate

Before going to `make.md`:

1. Locate the actual derived `VirtualizedECU.vttmake` and `GenDataVtt` in this
   run's output, and resolve any external application sources; do not assume
   the sample layout.
2. Extend `Compiler_Cfg.h` for this ECU and include the needed compiler
   templates, CDD headers, generated configuration headers, and VTT callback
   headers as described above.
3. Review the generated OS callout stub's user code and verify that all needed
   platform-independent BSW callout stubs are present and valid in the build.
4. Adapt the derived `.vttmake` for the intended application sources, paths,
   compiler and build settings; check its project and BSW references. If it
   contains `VEcuDerive`, provide or verify
   `SnippetExecutor.RealTargetProject.xml` in the resolved `RootDir`.
5. Account for the empty derived MemMap headers and the MinGW ECU-reset
   limitation above; do not edit static MemMap files to compensate.

Do not run `VttMake` until the applicable handoffs are complete.

After the handoff gate, go to `make.md` with the derived `.vttmake`.
