---
name: casl-vmeasure
description: 'Write, compile and run CASL scripts in vMeasure through the vMeasure MCP server''s script tools (script_check, script_create, script_start, script_state, writewindow_read). Use when automating vMeasure measurements with CASL, checking CASL code before it runs, or looking up a CASL built-in that vMeasure offers, its signature or its restrictions.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CASL in vMeasure through MCP

CASL is the scripting language of vMeasure (shared with CANape). Write only what this skill, its
references and the vMeasure syntax help show, and let `script_check` judge every line before it
runs.

vMeasure measures: devices, measurement start and stop, recording. It has no calibration and no
parameter-set or dataset editing; `reference/functions.md` lists what is available. The MCP
server needs a subscription license once the AI evaluation phase has ended; until then it runs
without one. By default it listens on
`http://127.0.0.1:9090/mcp`. It has no measurement-file tools.

## The workflow

There is no tool that runs a snippet and returns its output. Compiling is immediate, but running
goes through the project's task list, and the script's output goes to the Write window.

1. **Compile.** `script_check {code}` compiles in memory: nothing is written, nothing runs, the
   task list is unchanged. A syntax error is a successful answer with `compiled=false` and
   `diagnostics[]`, a location line and a reason line. Repeat until `compiled=true`. A project
   must be open.
2. **Put it on disk.** Write the code to a `.cns` file yourself, next to the project; no tool
   writes files. Then `script_create {filePath}` adds it to the task list (`startEvent` defaults
   to `OnDemand`). From now on the script's name is the **file name with extension**.
3. **Mark the log.** `writewindow_read {sinceNumber: 0, maxCount: 1}` and note `lastNumber` (0
   if the log is empty). Only the `sinceNumber` view prints it. Mark after `script_check`: its
   diagnostics are written to the Write window too.
4. **Start.** `script_start {scriptName}` returns once the scheduler has the task, **not when
   the script finished**.
5. **Poll.** `script_state {scriptName}` until `isRunning` is false. `status` is
   `FinishedReturn` (normal end), `FinishedCancel` (`cancel;`), `Failure`, …; `exitCode` is the
   value of `return expr;`, 0 after `cancel;`, absent after a natural end without `return`;
   `result` is what `SetScriptResult` set.
6. **Read the output.** `writewindow_read {sinceNumber: <lastNumber>}`, newest message first.
   **The Write window keeps only the newest 50 messages**; older ones are dropped silently, with
   no truncation line. If your `lastNumber` has already been dropped, the answer is all 50
   retained messages; if the oldest `n=` shown is above your mark + 1, messages were lost. So
   write little: a summary in the Write window, the outcome in `SetScriptResult`, bulk data into
   a file.
7. **Clean up.** `script_delete {scriptName}` removes the task (refused while it runs); delete
   the file yourself.

Also available: `script_list`, `script_get_config`, `script_set_config {scriptName, startEvent,
commandLine, deviceName}`, `script_stop` (a script that is not running is accepted).

Start events (`startEvent` in `script_create` / `script_set_config`): `OnDemand` (default),
`OnStartup`, `OnExit`, `OnBeforeMeaStart`, `OnMeaStart`, `OnMeaStop`, `OnDeviceOnline`,
`OnMeaFileOpen`, `OnMeaFileUpdate`, `OnGlobalCursorEnabled`, `OnGlobalCursorMoved`,
`OnGlobalCursorDisabled`, and `OnMeaStartOnLogger` only with a logger configuration. Use no
other start event: vMeasure never fires `OnDeviceOffline`, so a script set to it never runs.

## Runtime errors: check every call yourself

Runtime-error lines may be missing from the Write window: vMeasure's Options dialog does not
offer the Write Window message selection, so the user cannot switch them on there. Judge every
call by its return value and `GetLastError()` right after the call, and write your own error line
with `Write` when a call fails. Never conclude success from a missing error line. Details:
`reference/errors.md`.

## Mark generated scripts

When you write a script, propose a comment at its top that names the language model and the
version of this skill, so that a reader can tell later how the script was made. Leave it out if
the user does not want it.

```casl
// Generated with AI: <model>, skill casl-vmeasure <version>
```

The skill's version is the `version` in the plugin's `plugin.json`. Do not guess: leave out
what you do not know.

## Ask before a script has lasting effects

Before `script_start`, and before setting a start event that runs a script automatically, check
whether the script, or a file it includes, does anything from this table. If so, tell the user
what it will do, with the exact device, data and files, and start it only after they agree. A request
that already names exactly this action and target counts as agreement; a general one ("test the
script") does not.

| Effect | For example |
|---|---|
| Send on the bus | `<device>.SendMessage`, `<device>.FrSendFrame` |
| Delete, rename, replace or overwrite files | `FileRemove`, `FileRename`, `FileCopy`, `MeasEventRemove`, `RemoveMeasFileAttachment` |
| Start programs, load DLLs, send or upload data, run menu commands | `CallExecutable`, `LoadFunctionDll`, `SendMail`, `MdmAddFile`, `ExecuteMenuCommand` |
| Change the project or write project files | `RemoveDevice`, `ProcessScheduledDevices`, `SaveDevice`, `<device>.ReplaceMemoryImageFile` |

A device on the bus can react at once, also in a running vehicle or on a test bench. Before
sending, also ask the user to confirm that this is safe.

`script_check` runs nothing and needs no confirmation. If you cannot tell what a script changes,
ask.

## Rules that keep vMeasure usable

Every tool call needs vMeasure's main thread within **5 s**, and scripts run on that same thread.
Anything that blocks the main thread therefore blocks every later MCP call, which then fails with
`Main-thread dispatch timed out after 5s; the operation may still be running.` When you see that,
assume a dialog is open: do not retry in a loop, tell the user.

- **Output with `Write` / `Writef` only.** `Print` / `Printf` open a modal dialog when no
  measurement is running. Never call dialog built-ins such as
  `EditCommentMeasurementFile`, `UserQueryDialog`,
  `UserSelectDialog` or `QueryMultipleValues`.
- **Never call `Exit` or `ExitSilently`.** They close vMeasure.
- **Set the current device before `current_device.` calls.** Use `SetCurrentDevice` or
  `script_set_config {deviceName}`. With no current device vMeasure asks the user in a dialog.
- **Long loops are fine.** Scripts are time-sliced (100 ms by default), so a busy loop does not
  starve MCP calls. Do not use the blocking mode of `SetScriptPriority`. `Sleep(ms)` waits
  without using the thread. A loop that writes a line per pass can overrun the 50-message log
  (step 6); pace it with `Sleep` and read the log while polling, carrying `lastNumber` forward.
- **`script_start` is allowed during a measurement.** The script runs in normal task context.
- **Respect the runtime gates.** Some built-ins refuse to run during a measurement (column
  *During meas.* in `reference/functions.md`), others outside one. A refusal is not a compile
  error: the built-in returns its error value and sets the last error.
- **Use only listed built-ins.** A built-in that is not in `reference/functions.md` may still
  compile, then fails at run time (last error -3056) and the script continues.
- **`script_start` refusals:** scripts disabled in the project, script execution paused (e.g.
  after a failed measurement start), script already running. The `commandLine` passed to
  `script_start` stays set and is saved with the project.

## CASL in ten lines

- Statements at top level, `;`-terminated, `//` and `/* */` comments, C operators. There is no
  `main`.
- Keywords and built-in names are case-insensitive. **Variable names are case-sensitive.**
- `var` (double) for numbers, `long` for big integers, `string` for text. **`int` is 16 bit.**
- **Initializers must be constants.** Assign computed values in a statement.
- **Variables are static by default.** For a fresh value per call: `local var n;` then assign;
  `local var n = 0;` leaves `n` uninitialized.
- `(cond) ? a : b` needs the parentheses. **No `goto`.**
- Escapes are only `\n \r \t \"`, so write paths with `/` or `\\`.
- `StrCmp` returns 0 / -1 / **-2**. `FileExists` returns **0 when the file exists**.
- Functions: `function <datatype> <Name>(<params>) { … }`; the data type is optional. Parameters
  are only `var`, `double`, `varref` or `string` (VM-LANG-09).
- Device access: `MyDevice.MySignal`, `MyDevice.IsOnline()`, `current_device.IsOnline()`.

**VM-LANG-24** — computed value assigned after the declaration · compiles

```casl
var a = 2;
var b;
b = a * 3;
Write("b=%g", b);
```

**VM-OUT-01** — `Writef` buffers until a line break · compiles

```casl
Writef("a");
Writef("b\n");
Writef("c");
Write("d");
```

**VM-CTRL-01** — runtime gate outside a measurement, judged by `GetLastError` · compiles

```casl
var r;
var err;
r = IsAudioCommentRecording();
err = GetLastError();
Write("r=%d err=%d", r, err);
```

## References

- `reference/language.md`: the language with an example for every rule.
- `reference/functions.md`: the built-ins vMeasure offers, by help chapter, with exact
  signatures and whether they run during a measurement. Look a built-in up here before calling
  it.
- `reference/errors.md`: every refusal of the script tools, verbatim, how compile and runtime
  errors are reported, and the last-error numbers.
- `reference/examples.md`: every example with its expected compile result and output.
