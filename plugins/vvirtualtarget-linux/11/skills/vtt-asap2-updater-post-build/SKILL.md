---
name: vtt-asap2-updater-post-build
description: >-
  Adds an ASAP2 Updater call as a post-build event to a vVIRTUALtarget CLI
  project (*.vttmake), so every build writes an A2L file with the addresses
  of the built vECU, and an exported FMU gets it for FMI-LS-XCP. Does in the
  .vttmake what the GUI button "Add ASAP2 Updater Post-Build Event..." does in
  a .vttproj. Use when the user says "update my A2L after the build", "add the
  ASAP2 Updater", "add an ASAP2Updater post-build event", "the A2L addresses
  are wrong / not updated", "export the FMU with FMI-LS-XCP", "XCP / online
  calibration with the vECU", or
  names an .a2l file to keep up to date with a .vttmake. Windows only. Not for
  writing or editing A2L content, offline calibration, or CANoe XCP setup.
license: MIT
metadata:
  author: Vector Informatik GmbH
argument-hint: "[path/to/project.vttmake] [path/to/file.a2l]"
---

# ASAP2 Updater post-build event in a `.vttmake`

The vVIRTUALtarget GUI has a button **Add ASAP2 Updater Post-Build Event...**
(project settings, application files, next to the build events). VttMake has
no such button. This skill does the same in a `.vttmake`, so a vttmake built
project gets the same result as the GUI project.

What the button does, and what this skill reproduces:

1. Finds the installed ASAP2 Updater.
2. Lets the user pick the A2L file (it does not have to exist yet).
3. Writes the ASAP2 Updater configuration `<name>.updater.ini` next to the
   A2L file.
4. Puts **one** ASAP2 Updater call into the Debug and the Release post-build
   event, replacing any ASAP2 Updater call that was there.

At build time the call reads the A2L file and the debug information of the
built vECU and writes `<name>.out.a2l`. The input A2L stays unchanged. If
the project exports an FMU (`ExportFMU`), VttMake then passes
`--ls-xcp "<name>.out.a2l"` to the FMU export by itself, per
configuration. Nothing else in the `.vttmake` has to change for that.

## Tools

The vVIRTUALtarget Project Assistant (MCP server `vector-vvirtualtarget`) with
its tools `query` and `edit` is the only way this skill reads or changes the
`.vttmake`. If its tools are not available, tell the user that the server
failed to connect; do not edit the XML text. Step 5 gives the paths.

For behavior this skill does not cover, search the vVIRTUALtarget help with
the `search` tool of the Vector AI Knowledge Server (`vector-ai-knowledge`),
product `vvirtualtarget_11.0`, for example "ASAP2 Updater", "Build Events".

## Not supported - stop and say so

- **A GUI project (`.vttproj`)**: point the user to the GUI button
  **Add ASAP2 Updater Post-Build Event...**; do not convert it to a
  `.vttmake`.
- **No `GenerateVcxProject` or `GenerateCMakeProject`** in the `Build*`
  section: VttMake then builds the user's own project, so the call belongs
  into that project's post-build event. Do not add one of these elements.
- **Target platform `Linux_x64`** or a Linux host: build events are not
  supported there and there is no ASAP2 Updater.
- **`BazelProject`**: it has no `BuildEvents`.
- **`LibraryType` `Static`**: the build makes a static library, which has no
  linker PDB and no final addresses. The ASAP2 Updater belongs into the
  user's project that links the DLL; say so.

## Step 1 - Find the ASAP2 Updater

Same order as the GUI; take the first file that exists:

1. ASAP2 Tool-Set: registry `HKLM\SOFTWARE\VECTOR\ASAP2 Tool-Set`, value
   `Path` -> `<Path>\Bin\ASAP2Updater.exe`.
2. CANoe: machine environment variable `CANoe_InstallDir64`, which points to the
   `Exec64` folder and ends with `\`. Trim the trailing `\` first, then take
   the parent folder (or use `Split-Path -Parent`):
   `<parent>\ASAP2Updater\Exec\ASAP2Updater.exe`.

Use the path the user names instead, if any. If none exists, stop: "There is
no installed ASAP2 Updater. Install the ASAP2 Tool-Set or CANoe."

## Step 2 - Pick the A2L file

- Use the A2L file the user names. Otherwise look for `*.a2l` in
  `<RootDir>\A2L` (MICROSAR Pro BSW) or in `Config\McData` in the folder of
  the DaVinci Configurator project (integration projects); if that folder
  does not exist, in the project folder. Ignore `*.out.a2l` and
  propose the first one in alphabetical order. Confirm with the user before
  going on.
- Use absolute paths for every file in the call, as the GUI does, unless the
  user explicitly asks for something else.
- If the A2L file does not exist yet, tell the user: "The A2L file does not
  exist yet. Make sure it does at the time of building the project." Go on.
- The folder of the A2L file must exist at build time: the output A2L and
  the log are written there.

Derived names, all in the folder `<dir>` of the A2L file `<a2l>`. `<name>` is
`EcuName` if the file sets it, otherwise `Settings/ProjectName`:

| File | Name |
|---|---|
| configuration | `<dir>\<name>.updater.ini` |
| output A2L | `<dir>\<name>.out.a2l` |
| log | `<dir>\<name>.out.a2l.log` |

If `<dir>` does not exist, the GUI writes the configuration into the project
output folder instead; here, ask the user to create `<dir>` or to pick another
A2L file.

## Step 3 - Decide the compiler

The map file and the configuration depend on whether MSVC builds the vECU:

| `.vttmake` | Compiler | Map file argument `-a` |
|---|---|---|
| `GenerateVcxProject` | MSVC | `$(TargetDir)$(TargetName).pdb` |
| `GenerateCMakeProject`, `CMakeGenerator` `VS2017` ... `VS2026` | MSVC | `$<TARGET_PDB_FILE:<target>>` |
| `GenerateCMakeProject`, `CMakeGenerator` `MINGW`, `MINGW_NINJA` | MinGW | `$<TARGET_FILE:<target>>` |

(`CLANG` is for `Linux_x64` only, which is not supported.)

`<target>` is the CMake target of the vECU, named after its ECU instance:
`EcuName` if the file sets it, otherwise ask the user for the ECU instance
name.

The `edit` tool writes `<` and `>` as `&lt;` and `&gt;` by itself.

`GenerateCMakeProject` without `TargetPlatform` or `CMakeGenerator`: ask the
user for the missing value, set it in the file with `edit`, then go on.

## Step 4 - Write the configuration file

If `<name>.updater.ini` exists, tell the user it will be overwritten and get a
yes first. Then write it (Windows line endings, exactly this text):

MSVC:

```ini
[OPTIONS]
MAP_FORMAT=154
HIDE_PROGRESS_VIEW=1 ; no cursor move for percent progress (not supported by VS output window)
CREATE_MAPCONV_TMP_FILE=1
[PDB]
PDB_ARRAY_INDEX_FORM=1
MAP_MAX_ARRAY = 256
```

MinGW:

```ini
[OPTIONS]
MAP_FORMAT=156
HIDE_PROGRESS_VIEW=1 ; no cursor move for percent progress (not supported by VS output window)
```

## Step 5 - Add the call to the post-build events

The call is one `<Command>`, on one line:

```text
"<ASAP2Updater.exe>" -i "<a2l>" -a "<map file>" -o "<dir>\<name>.out.a2l" -l "<dir>\<name>.out.a2l.log" -t "<dir>\<name>.updater.ini" || IF NOT ERRORLEVEL 2 (set errorlevel=0)
```

The tail lets ASAP2 Updater warnings (exit code 1) pass; errors (2 and more)
fail the build.

`<G>` below is `/<Build*>/GenerateVcxProject` or
`/<Build*>/GenerateCMakeProject`, as the file has it. A `<Command>` is an
ASAP2 Updater call if it starts, after an optional `call`, with a path whose
file name is exactly `ASAP2Updater` or `ASAP2Updater.exe`, quoted or not
(case does not matter).

1. `query` `get` `<G>/BuildEvents`. `PostBuild` items are `#1`, `#2`, ...;
   each command has its path segment, already escaped, in `$item`. Use that
   segment as it is.
2. In one `edit` call:
   - `remove` every ASAP2 Updater command:
     `<G>/BuildEvents/PostBuild/#n/CommandLines/<$item>`.
   - `remove` the `PostBuild` items that are left without commands, highest
     `#n` first (numbers shift after a remove).
   - Add one item for Debug and one for Release. `add` only appends: `#k` is
     the number of items left after the removes plus 1:
     - `add` `<G>/BuildEvents/PostBuild` -> `#k`
     - `set` `.../PostBuild/#k/Configuration` = `"Debug"`
     - `set` `.../PostBuild/#k/Description` = `"Update ASAP2 database"`
     - `add` `.../PostBuild/#k/CommandLines` -> `#1`
     - `set` `.../PostBuild/#k/CommandLines/#1/value` = the call (a text item
       takes its text at `/value`, not at the item itself)
     - the same for `"Release"` as `#k+1`.
   - Never put the call into an item without `Configuration` (or `All`): it
     runs for Debug and Release, so one of them would get it twice.
3. If `edit` returns `UpgradeNotConfirmed` (the file has an older schema
   version), show the user its `issues`, ask, and repeat the call with
   `upgrade: true`.

The call runs after the other post-build commands of the same configuration,
not before them as in the GUI; that does not matter for the addresses.

Result for a `GenerateVcxProject` project without other build events (as the
GUI exports it):

```xml
<BuildEvents>
  <PostBuild Configuration="Debug">
    <Description>Update ASAP2 database</Description>
    <CommandLines>
      <Command>"C:\Program Files\Vector\ASAP2 Tool-Set 21.0\Bin\ASAP2Updater.exe" -i "D:\Project\A2L\BFC.a2l" -a "$(TargetDir)$(TargetName).pdb" -o "D:\Project\A2L\BFC.out.a2l" -l "D:\Project\A2L\BFC.out.a2l.log" -t "D:\Project\A2L\BFC.updater.ini" || IF NOT ERRORLEVEL 2 (set errorlevel=0)</Command>
    </CommandLines>
  </PostBuild>
  <PostBuild Configuration="Release">
    ...the same...
  </PostBuild>
</BuildEvents>
```

## Step 6 - Report and offer the build

Keep the report short, a few bullets at most:

- the ASAP2 Updater used and the `.updater.ini` written,
- the output A2L the build will write,
- with `ExportFMU`: the FMU gets it for FMI-LS-XCP, which the importer must
  support (name no importer or tool),
- other post-build commands that run before the call, if any.

Leave out what the user already knows, such as that the paths are absolute or
that the A2L file and the `.updater.ini` are not part of the `.vttmake`.

Offer to build (`vtt-create-vecu`). After a build, check that
`<name>.out.a2l` is new and that the log has no errors.

## Do not

- Do not change the input A2L file.
- Do not add more than one ASAP2 Updater call per configuration: VttMake uses
  the first one's `-o` for the FMU export.
- Do not overwrite an existing `.updater.ini` without a yes.
