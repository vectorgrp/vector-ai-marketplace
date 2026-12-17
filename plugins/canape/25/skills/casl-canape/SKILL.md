---
name: casl-canape
description: 'Write, compile and run CASL scripts in CANape through the CANape MCP server (script_check, script_create, script_start, script_state, writewindow_read), and write CASL project functions for virtual signals, measurement functions and Data Mining methods. Use when automating CANape with CASL, checking CASL code before it runs, or looking up a CASL built-in, its signature or its restrictions.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CASL in CANape through MCP

CASL is CANape's scripting language. Write only what this skill, its references and the CANape
syntax help show, and let `script_check` judge every line before it runs.

The CANape MCP server needs a subscription license once the AI evaluation phase has ended; until
then it runs without one. Default endpoint: `http://127.0.0.1:9090/mcp`. Besides the script
tools it offers the full CANape tool set: projects, configurations, measurement, devices,
networks, signals, recorders, calibration, the Write window and measurement files. Use a
dedicated tool where one exists; use CASL for what the tools do not cover.

## The workflow

There is no tool that runs a snippet and returns its output. Compiling is immediate, but running
goes through the project's task list, and the script's output goes to the Write window.

1. **Compile.** `script_check {code}` compiles in memory: nothing is written, nothing runs, the
   task list is unchanged. A syntax error is a successful answer with `compiled=false` and
   `diagnostics[]`, usually a location line and a reason line. Repeat until `compiled=true`.
   A project must be open.
2. **Put it on disk.** Write the code to a `.cns` file yourself, next to the project; no tool
   writes files. Then `script_create {filePath}` adds it to the task list (`startEvent` defaults
   to `OnDemand`). From now on the script's name is the **file name with extension**.
   `.cns` is CANape's extension for scripts and for the files they pull in with `#include`.
   `.scr` is the obsolete extension for the same language and is still accepted.
3. **Mark the log.** `writewindow_read {sinceNumber: 0, maxCount: 1}` and note `lastNumber` (0
   if the log is empty). Only the `sinceNumber` view returns it. Mark after `script_check`: its
   diagnostics are written to the Write window too.
4. **Start.** `script_start {scriptName}` returns once the scheduler has the task, **not when
   the script finished**.
5. **Poll.** `script_state {scriptName}` until `isRunning` is false. `status` is
   `FinishedReturn` (normal end), `FinishedCancel` (`cancel;`), `Failure`, …; `exitCode` is the
   value of `return expr;`, 0 after `cancel;`, absent after a natural end without `return`;
   `result` is what `SetScriptResult` set.
6. **Read the output.** `writewindow_read {sinceNumber: <lastNumber>}`, newest message first.
   **CANape keeps only the newest 50 messages**; older ones are dropped without a notice. If
   your `lastNumber` has already been dropped, the answer is all 50 retained messages; if the
   oldest `n=` shown is above your mark + 1, messages were lost. So write little: a summary in
   the Write window, the outcome in `SetScriptResult`, bulk data into a file.
7. **Clean up.** `script_delete {scriptName}` removes the task (refused while it runs); delete
   the file yourself.

Also available: `script_list`, `script_get_config`, `script_set_config {scriptName, startEvent,
commandLine, deviceName}`, `script_stop` (a script that is not running is accepted).

## Runtime errors in the Write window

Runtime-error lines reach the Write window, and so `writewindow_read`, only if the project shows
them. If they are missing and you need them, ask the user to switch them on: Options > Display >
Write Window > Message Selection > **CASL runtime errors** (or **Display all**). It is a project
setting, saved with the project; no MCP tool changes it. Independently, judge a call by its
return value and `GetLastError()`. Never conclude success from a missing error line. Details in
`reference/errors.md`.

## Mark generated scripts

When you write a script, propose a comment at its top that names the language model and the
version of this skill, so that a reader can tell later how the script was made. Leave it out if
the user does not want it.

```casl
// Generated with AI: <model>, skill casl-canape <version>
```

The skill's version is the `version` in the plugin's `plugin.json`. Do not guess: leave out
what you do not know.

## Ask before a script has lasting effects

Before `script_start`, and before setting a start event that runs a script automatically, check
whether the script, or a file it includes, does anything from this table. If so, tell the user
what it will do, with the exact device, values and files, and start it only after they agree. A request
that already names exactly this action and target counts as agreement; a general one ("test the
script") does not.

| Effect | For example |
|---|---|
| Change calibration values | an assignment to a parameter (`<device>.<parameter> = …`), the `SetParameter…` and `ModifyParameter…` built-ins, `<device>.LoadParameterset`, `<device>.AttachParametersetForLoad`, `<device>.LoadOneParameter`, `<device>.ActivateDataset`, `<device>.ResetDatasetToReference`, `<device>.DirectCalibrationMode`, `<device>.ReplaceMemoryImageFile`, `SetXAxisValueText` and `SetYAxisValueText` on a curve or map |
| Write device memory or flash | `<device>.WriteByte`, `<device>.WriteBlock`, `<device>.InitCalibrationRam`, `<device>.DownloadFile`, `<device>.FlashParameterset`, `<device>.DownloadDatasetIntoFlash` |
| Change an ECU through diagnostics | `<device>.DiagSendRequest`, `<device>.DiagSendRequestAsync` and `<device>.DiagExecuteJob` with a service that writes, erases, resets, controls or unlocks; `<device>.DiagGenerateKeyEx`, `<device>.DiagGenerateKeyExOpt` |
| Send on the bus | `<device>.SendMessage`, `<device>.FrSendFrame`, `<device>.DiagSetTesterPresent` |
| Delete, rename, replace or overwrite files | `FileRemove`, `FileRename`, `FileCopy`, `<device>.DeleteDataset`, `SaveConfiguration`, `RemoveMeasFileAttachment`, `XlsSaveFile`, `<device>.StartCalibrationHistory` (overwrites the device's existing history file), `GenerateCanapeKernelConfigs` (deletes the configuration files in the target folder); `SaveDisplayBuffers`, `ExportDisplayPage`, `ExportDisplayPageByIndex`, `ExportWindow` and `CreateLabelListFile` if the file already exists |
| Start programs, load DLLs, send or upload data, run menu commands | `CallExecutable`, `LoadFunctionDll`, `SendMail`, `MdmAddFile`, `ExecuteMenuCommand` |
| Change the project or write project files | `RemoveDevice`, `ProcessScheduledDevices`, `SaveDevice`, `GenerateCanapeKernelConfigContainer` |

An ECU can react at once, also in a running vehicle or on a test bench. For the first four rows,
also ask the user to confirm that the device is in a state where this is safe. Never unlock
security access or flash as a side step of another task.

`script_check` runs nothing and needs no confirmation. If you cannot tell what a script changes,
ask.

## Rules that keep CANape usable

Every tool call needs CANape's main thread within **5 s**, and scripts run on that same thread.
Anything that blocks the main thread blocks every later MCP call, which then fails with
`Main-thread dispatch timed out after 5s; the operation may still be running.` When you see
that, assume a dialog is open: do not retry in a loop, tell the user.

- **Output with `Write` / `Writef` only.** `Print` / `Printf` open a modal dialog when no
  measurement is running. Never call built-ins that open dialogs, such as
  `EditCommentMeasurementFile`, `UserQueryDialog`,
  `UserSelectDialog` or `QueryMultipleValues`.
- **Switch dialogs off where a built-in has an argument for it.** Pass `guiMode` 2 to `SaveSignals`,
  `SaveCalculatedSignals` and `SaveDisplayBuffers`, and `silent` 1 to `RecorderStart`,
  `RecorderStop` and `ConvertFile`. The defaults can open a dialog. `<device>.ImportDatabase` opens
  one on a conflict and has no such argument: do not call it. Details in `reference/values.md`.
- **Saving without a dialog can overwrite without a question.** Check with `FileExists` first, or
  use a new file name.
- **Never call `Exit`.** It closes CANape.
  The same applies to `ExitSilently`.
- **Set the current device before `current_device.` calls.** Use `SetCurrentDevice` or
  `script_set_config {deviceName}`. With no current device CANape asks the user in a dialog.
- **Long loops are fine.** Scripts are time-sliced (100 ms by default), so a busy loop does not
  starve MCP calls. Keep each single built-in call short and do not use the blocking priority
  of `SetScriptPriority` (3): both can hold the main thread. `Sleep(ms)` waits without using
  the thread.
- **Pace loops that write.** A loop that writes a line per pass can overrun the 50-message log
  within one time slice. If you read the log while polling and carry `lastNumber` forward, the
  script must write fewer than 50 lines between two polls, e.g. paced with `Sleep`.
- **Scripts may be started during a measurement.** The script runs in normal task context.
- **Respect the measurement state.** Some built-ins refuse to run during a measurement, others
  outside one (column *During meas.* in `reference/functions.md`, details in the built-in's help
  topic). A refusal is not a compile error: the built-in returns its error value and sets the
  last error. Check the return value and read `GetLastError()` right after the call.
- **`script_start` refusals:** scripts disabled in the project, script execution paused (e.g.
  after a failed measurement start), script already running. The `commandLine` passed to
  `script_start` stays set and is saved with the project.

## CASL in short

- Statements at top level, `;`-terminated, `//` and `/* */` comments, C operators. There is no
  `main`.
- Keywords and built-in names are case-insensitive. **Variable names are case-sensitive.**
- `var` (double) for numbers, `long` for big integers, `string` for text. **`int` is 16 bit.**
- **Variables are static by default.** A constant initializer runs once, so inside a script
  function the value survives between calls. For a fresh value per call: `local var n = 0;`.
  A computed initializer (`var b = a * 3;`) is evaluated each time the declaration is reached.
- `(cond) ? a : b` needs the parentheses. **No `goto`.**
- Escapes are only `\n \r \t \"`, so write paths with `/` or `\\`.
- **A string is assigned with `StrCpy(s, "abc");`.** `s = "abc";` works only in the declaration.
- `StrCmp` returns 0 / -1 / **-2**. `FileExists` returns **0 when the file exists**.
- Functions: `function <datatype> <Name>(<params>) { … }`; the data type is optional. Parameters
  are only `var`, `double`, `varref` or `string` (CS-LANG-09), or a structure, e.g.
  `typeof<MyDevice::MyStructure> p`.
- Project functions (virtual signals, measurement functions, Data Mining methods) run once per
  sample and are written in the Function Editor: see `reference/project-functions.md`.
- Device access: `<Device>.<Signal>`, `<Device>.<Builtin>(…)`, `current_device.<Builtin>(…)`.

**CS-LANG-24** — computed value assigned after the declaration · compiles · prints `b=6`

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

**CS-OUT-01** — `Writef` buffers until a line break · compiles · prints `ab`, then `cd`

```casl
Writef("a");
Writef("b\n");
Writef("c");
Write("d");
```

**CS-CTRL-01** — a built-in refused outside a measurement, `GetLastError` · compiles · prints
`r=-1 err=-9` when no measurement runs

```casl
var r;
var err;
r = IsAudioCommentRecording();
err = GetLastError();
Write("r=%d err=%d", r, err);
```

## Built-ins by task

Where to start for common jobs. Look up every signature in `reference/functions.md` before the
call: argument order, optional arguments and return values differ from what the name suggests.
Accepted argument values and return values are in `reference/values.md`.

| Task | Built-ins |
|---|---|
| Ask CANape about itself | `GetCanapeProperty` (output first), `GetCurrentDevice`, `GetArgCnt`, `GetArg` |
| Device state | `<device>.IsActive`, `<device>.Activate`, `<device>.IsOnline`, `<device>.Online`, `<device>.Offline` |
| Measurement | `IsMeasurementStarted`, `IsMeasurementStopped`, `WaitForAllSignalsReady`, `GetMeasurementFileName`, `SetMeasurementFileName`; start and stop it with the tools `measurement_start` and `measurement_stop` |
| Calibration | `<device>.GetParameterPhysValue`, `<device>.SetParameterPhysValue`, `<device>.LoadParameterset`, `<device>.SaveParameterset`; ask before changing values (see above) |
| Measurement files | `OpenMeasurementFile`, `CloseMeasurementFile`, `ReplaceMeasurementFile`, `ConvertFile`, `SignalValueIteratorOpen` and its group |
| Diagnostics | `<device>.DiagNewRequest`, `<device>.DiagSendRequest`, `DiagIsPositiveResponse`, `DiagGetParameterString`, `DiagDeleteMessage` |
| Configuration | `LoadConfiguration`, `SaveConfiguration`, `ExecuteMenuCommand` |
| Display pages and pictures | `SetDisplayPageByName`, `ExportWindow`, `ExportDisplayPage` |
| Text files | `OpenFile`, `FPrint`, `CloseFile`, `FileExists`, `FileFindFirst`, `IniFileCreate` |
| Strings | `SPrint` (output first), `SScan`, `StrCpy`, `StrCat`, `StrCmp` |
| Time and processes | `GetClock`, `GetClockHR`, `CallExecutable`, `WaitForProcess`, `IsProcessRunning` |

- **Wait for a condition, not for a fixed time.** Poll a state such as `IsMeasurementStarted()`
  in a loop with `Sleep` and a timeout measured with `GetClock()`; a fixed `Sleep` is too short
  on a slow machine and wastes time on a fast one.
- **Free diagnostic messages.** A request and its response are both handles: delete both with
  `DiagDeleteMessage` when done.
- **Give external programs a timeout.** `CallExecutable` and `WaitForProcess` take one; without
  it a hung program holds the script.
- **Names found in other scripts may not be built-ins.** Helper functions such as `WriteError`
  or `CheckSignalValues` are defined with `function` in a script or an included file. Before
  using such a name, find its definition or check `reference/functions.md`.

## References

- `reference/language.md`: the language with an example for every rule.
- `reference/project-functions.md`: project functions that run once per sample (virtual
  signals, measurement functions, Data Mining methods): execution model, signal access,
  `prefunction` / `postfunction` / `validate`, annotations, patterns. Read it before writing one.
- `reference/functions.md`: the built-ins CANape offers, by help chapter, with signatures,
  purpose and whether they run during a measurement. Look a built-in up here before calling
  it. A name that is not listed is not available to scripts written with this skill.
- `reference/values.md`: accepted argument values (properties, conversion types, masks, flags,
  encodings), return values that are easy to misread, and built-ins that differ from the
  syntax help. Read it before using a built-in whose arguments are numbers or fixed names.
- `reference/errors.md`: every refusal of the script tools, verbatim, how compile and runtime
  errors are reported, and the last-error numbers.
- `reference/examples.md`: every example with its expected compile result and output.
