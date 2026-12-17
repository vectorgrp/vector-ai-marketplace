---
name: casl-vsignalyzer
description: 'Write, check and run CASL scripts in vSignalyzer through its MCP server (script_check, script_create, script_start, script_state, writewindow_read). Use when an agent connected to vSignalyzer is asked to evaluate measurement files offline with a script, automate vSignalyzer with CASL, or explain why a CASL built-in fails there. vSignalyzer has no measurement, no devices, no online access and no calibration; this skill says which built-ins are available, which refuse at run time, and how to get a script''s output back.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CASL in vSignalyzer, through MCP

vSignalyzer evaluates measurement files offline. There is no measurement, no device, no online
access and no calibration. CASL scripts read measurement files, compute, and write results.

- [reference/functions.md](reference/functions.md): the built-ins vSignalyzer offers, with
  signatures, by help chapter. Use only these.
- [reference/language.md](reference/language.md): the language, one example per rule.
- [reference/errors.md](reference/errors.md): MCP refusal texts, how errors are reported,
  last-error numbers.
- [reference/examples.md](reference/examples.md): worked snippets with expected compile result
  and Write-window output.

## The MCP server

The MCP server needs a subscription license once the AI evaluation phase has ended; until then it
runs without one. Default endpoint:
`http://127.0.0.1:9090/mcp` (set in the plugin's `.mcp.json`). It offers 22 tools:

| Group | Tools |
|---|---|
| Project | `project_get_info`, `project_new`, `project_open`, `project_save`, `project_save_as` |
| Configurations | `config_list`, `config_load`, `config_activate` |
| **Scripts** | `script_check`, `script_create`, `script_delete`, `script_get_config`, `script_list`, `script_set_config`, `script_start`, `script_state`, `script_stop` |
| **Write window** | `writewindow_read` |
| Measurement files | `measurement_file_list`, `measurement_file_open`, `measurement_file_close`, `measurement_file_replace` |

There is **no tool that runs a CASL snippet and returns its output.** A script runs from the task
list, asynchronously, and what it prints is read from the Write window.

## The workflow

1. **Check first.** `script_check {"code": "<CASL>"}` compiles in memory, as a script, and runs
   nothing. A syntax error is a *successful* call with `compiled=false` and `diagnostics[]`.
   `compiled=true` does **not** mean every built-in works in vSignalyzer (see
   [Built-ins that compile but refuse](#built-ins-that-compile-but-refuse)).
2. **Write the `.cns` file yourself**, next to the project. `script_create {"filePath": ...}`
   only adds an existing file to the task list; no MCP tool writes one, so the agent needs its
   own access to the file system of the vSignalyzer host. The script's name is its file name
   with extension.
3. **Anchor the Write window:** `writewindow_read {"sinceNumber": 0, "maxCount": 1}` and keep
   `lastNumber=`. Only the numbered view (`sinceNumber`) prints it; an empty buffer prints none,
   then the anchor is 0. Anchor after `script_check`, whose diagnostics also go to the Write
   window. The first read starts capturing; nothing written before it is returned.
4. **Start:** `script_start {"scriptName": "x.cns", "commandLine": "..."}` returns when the
   scheduler has taken the script, not when it ends. The `commandLine` **persists** and is saved
   with the project; an empty one keeps the previous value.
5. **Poll** `script_state` until `status` is a finished state: `FinishedReturn` (normal end),
   `FinishedCancel`, `Terminated`, `Failure` (with `isCompiled=false`: it never ran), `Timeout`,
   `Exception`. `exitCode` is the value of the script's top-level `return`, omitted if it returns
   nothing; `result` is what `SetScriptResult` set.
6. **Read output:** `writewindow_read {"sinceNumber": <anchor>}`. Entries come newest first;
   match text with *contains*, an entry can carry a prefix. Only the **newest 50** messages are
   kept: older ones vanish without a truncation line, and an anchor that was already dropped
   returns all 50 without a warning. Write little: a tagged summary line, `SetScriptResult`, bulk
   data into a file.
7. **Clean up:** `script_stop` if needed, `script_delete` (refused while running), then delete the
   file; `script_delete` leaves it on disk.

Start events (`startEvent` in `script_create` / `script_set_config`): `OnDemand` (default),
`OnStartup`, `OnExit`, `OnMeaFileOpen`, `OnMeaFileUpdate`, `OnGlobalCursorEnabled`,
`OnGlobalCursorMoved`, `OnGlobalCursorDisabled`. vSignalyzer refuses the measurement and online
start events.

Every script tool call runs on the main thread within **5 s**. Scripts run in the normal
scheduler on the main thread, time-sliced (100 ms per slice by default), so a long loop does not
block tool calls. A **dialog** does: until it is closed, tools answer
`Main-thread dispatch timed out after 5s; the operation may still be running.`

## Mark generated scripts

When you write a script, propose a comment at its top that names the language model and the
version of this skill, so that a reader can tell later how the script was made. Leave it out if
the user does not want it.

```casl
// Generated with AI: <model>, skill casl-vsignalyzer <version>
```

The skill's version is the `version` in the plugin's `plugin.json`. Do not guess: leave out
what you do not know.

## Ask before a script has lasting effects

Before `script_start`, and before setting a start event that runs a script automatically, check
whether the script, or a file it includes, does anything from this table. If so, tell the user
what it will do, with the exact files and targets, and start it only after they agree. A request
that already names exactly this action and target counts as agreement; a general one ("test the
script") does not.

| Effect | For example |
|---|---|
| Delete, rename, replace or overwrite files | `FileRemove`, `FileRename`, `FileCopy`, `SaveConfiguration`, `MeasEventRemove`, `RemoveMeasFileAttachment` |
| Start programs, load DLLs, send or upload data, run menu commands | `CallExecutable`, `LoadFunctionDll`, `SendMail`, `MdmAddFile`, `ExecuteMenuCommand` |

`script_check` runs nothing and needs no confirmation. If you cannot tell what a script changes,
ask.

## Built-ins that compile but refuse

- A built-in that is **not** in [reference/functions.md](reference/functions.md) still
  compiles (`compiled=true`), but at run time it writes an error entry, sets last error
  **-3056** and returns -1. The script continues. Do not use such built-ins.
- Some listed built-ins refuse in vSignalyzer: same behaviour, last error **-3048**.

| Built-in | In vSignalyzer |
|---|---|
| `MeasCommentFieldWrite`, `<device>.SendMessage`, `<device>.FrSendFrame`, `<device>.MergeToBinFile` | always refused, last error -3048 (VS-NEG-06) |
| `ClockControlStart`, `ClockControlStop` | always refused: allowed only during a measurement, last error -9 |
| `MeasFileStartTime` **without** a file id | returns -2, last error -5014; pass the file id |
| `SaveSignals` without an input file | refused, last error -3048; give the input file or identifier |
| `Print`, `Printf` | open a **modal popup**, which blocks all tools. Use `Write` / `Writef` |
| `EditCommentMeasurementFile` | opens a **modal dialog**, which blocks all tools |
| `Exit`, `ExitSilently` | close the application |

Judge every call by its return value and `GetLastError()`, read directly after the call.

**CASL runtime errors in the Write window.** Runtime-error lines reach the Write window (and so
`writewindow_read`) only if the project shows them. If they are missing and you need them, ask the
user to switch them on: Options > Display > Write Window > Message Selection > **CASL runtime
errors** (or **Display all**). It is a project setting, saved with the project; no MCP tool
changes it. Independently, judge a call by its return value and `GetLastError()`. Details:
[reference/errors.md](reference/errors.md).

## Measurement files

Two kinds of access:

- **By file id (string):** `OpenMeasurementFile`, `MeasFileStartTime`, comment fields, events.
  Compiles without any file loaded (VS-MDF-01, VS-MDF-02).
- **By file prefix:** `<file>.SignalValueIteratorAddByName(...)` and other `<device>.` built-ins.
  The prefix is resolved **when the script is compiled**, so the file must already be loaded:
  `measurement_file_open {"filePath": ..., "measurementFileName": "fx"}`, wait for
  `isLoading=false` in `measurement_file_list`, *then* `script_check` / `script_create`. A script
  cannot open a file and use its prefix in the same run (VS-MDF-03).

`OpenMeasurementFile` returns **2** when the file was already open: do not close a file you did
not open.

## Output

`Write(format, ...)` writes one Write-window entry, with printf-like formats. `Writef` collects
until a newline; the next `Write` flushes what is left (VS-OUT-01). Write-window times in
vSignalyzer are application time.

## Return-code traps

| Built-in | Success | Failure |
|---|---|---|
| `StrCmp` | 0 equal, -1 less | **-2** greater (1 means error) |
| `StrMatch` | **0** match | 1 no match |
| `FileExists`, `FileRemove` | **0** | 1 |
| `OpenFile` | handle **>= 2** | **1** |
| `FGets` | 1 line read | 0 end of file, -1 error |
| `OpenMeasurementFile` | 0 opened, **2 already open** | -1 error, 1 or 3 identifier problems |
| `SignalValueIterator...` | 0 | -5 no (more) data, -2 bad handle |
| `SignalValueIteratorOpen` | handle; close it with `SignalValueIteratorClose` | **0** |
| `IniFileGetStringValue` | **0** | -3 invalid handle, -1 bad arguments; the output buffer is unchanged |
| `IniFileWriteStringValue`, `IniFileWriteNumericValue` | **1** | 0 not written, -3 invalid handle, -1 bad arguments |

## Pitfalls

- **`Print`, dialogs (`UserQueryDialog`, `UserSelectDialog`, `QueryMultipleValues`,
  `EditCommentMeasurementFile`), `Exit`, `ExitSilently`**:
  never in an agent script.
- **Asynchronous start**: a successful `script_start` says nothing about the run; poll.
- **Last error**: calling a built-in clears it; read `GetLastError()` right after the call.
- **Initializers are not statements**: variables are static by default; declare, then assign
  (`long n;` ... `n = 0;`). See [reference/language.md](reference/language.md).
- **`WorkingDirectory` is not the project folder**: `GetCanapeProperty(dir, "WorkingDirectory")`
  returns the application's working directory, ending in `\`. Pass target directories on the
  command line instead (VS-FIL-01).
- **Handles belong to the scheduler**, not the script: close file and INI handles yourself,
  also before an early `return`.
- **Backslashes**: write `\\` in a CASL string for one `\`, or use `/`.
- **`VALREF` / `BUFFER` arguments need variables**, not literals.
- **The Write window is shared and short**: tag your lines, match by tag, keep output small.
