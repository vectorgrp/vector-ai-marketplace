# Refusals and errors

What the script tools answer when they refuse, and how CASL reports compile and runtime
problems in vMeasure. Tool texts are quoted exactly; `<…>` is the value the caller passed.

## Tool layer (every script tool)

| Text | Meaning |
|---|---|
| `Script service not available.` | the script service is not registered |
| `State service not available.` | application state unknown |
| `Application is closing.` | vMeasure shuts down |
| `Project not ready for access.` | a project is loading or closing; retry later |
| `Unknown precondition failure.` | any other state |
| `Main-thread dispatch timed out after 5s; the operation may still be running.` | the main thread did not take the call within 5 s, typically because a modal dialog is open. Do not repeat the call blindly; check `script_state` and the Write window, and tell the user |
| `Main-thread dispatch failed.` | the dispatcher refused |
| `The request failed.` | the service failed without a message |
| `Missing required argument '<k>'.` · `Argument '<k>' must be a string.` · `Argument '<k>' must not be empty.` | argument validation |
| `Arguments are missing or not an object.` · `Unknown or read-only property '<n>'.` · `Property '<n>' has the wrong type.` · `No writable property was given.` | `script_set_config` arguments |

## Script service

| Text | Tool(s) |
|---|---|
| `No project is open.` | all |
| `scriptName must not be empty.` | all with `scriptName` |
| `No script named '<n>'.` | all with `scriptName` |
| `More than one script is named '<n>'.` | all with `scriptName` |
| `Give either scriptName or code, not both and not neither.` | `script_check` |
| `Script '<n>' has no file to compile.` | `script_check` |
| `filePath must not be empty.` | `script_create` |
| `A script named '<n>' is already in the task list.` | `script_create` |
| `The script at '<p>' could not be added to the task list.` | `script_create` (or the scheduler's own error text) |
| `Unknown startEvent '<e>'. Allowed: <list>.` | `script_create`, `script_set_config` |
| `The start event of script '<n>' is set by CANape and cannot be changed.` | `script_set_config` |
| `Read-only properties cannot be set: <list>.` | `script_set_config` |
| `No device named '<d>'.` | `script_set_config` |
| `Script '<n>' is running; stop it before deleting it.` | `script_delete` |
| `Script '<n>' could not be removed from the task list.` | `script_delete` |
| `Scripts are disabled in this project.` | `script_start` |
| `Script execution is currently paused; the script would not run.` | `script_start` |
| `Script '<n>' is already running.` | `script_start` |
| `Script '<n>' could not be started.` | `script_start` (or the scheduler's error text) |
| `Script '<n>' could not be stopped.` | `script_stop` |

Not errors: `script_check` and `script_create` answer a file or snippet that does not compile
with success, `compiled=false` and `diagnostics[]`. `script_stop` on a script that is not
running answers `Script '<n>' was not running.`

## CASL compile errors

They come back in `diagnostics[]` of `script_check` / `script_create`, one entry per line,
usually a location line and a reason line, and are also written to the Write window as errors.
The text is localized; the English text is given where it is known.

| Cause | Text |
|---|---|
| unknown function name (neither script function nor built-in) | names the function |
| `<device>.` built-in without a device prefix | "expects device prefix" |
| unknown device prefix | "Unknown Module" |
| `goto` / label | `goto` and labels are not supported |
| non-constant declaration initializer | reported, but the script still compiles and the variable holds 0 (see `language.md`) |
| `for (int k; …)` | "Explicit initialization is required for variables declared in a for loop's initialization clause" |
| `function double Twice(int a)` | "Unsupported Data-type for Function header argument. Use 'var', 'double', 'varref' or 'string'" |
| string literal over 1024 characters | "Maximal string length is 1024 characters" |

A built-in that exists in CASL but is not offered by vMeasure still compiles; see the runtime
table.

## CASL runtime errors

Runtime errors never open a dialog. The built-in returns its error value and sets the last
error, and the script carries on unless noted. `GetLastError()` returns the code of the **last
built-in called**: it is cleared before every call, so read it immediately.
`GetLastErrorText(buffer)` gives the text.

**Runtime-error lines may be missing from the Write window.** vMeasure's Options dialog does not
offer the Write Window message selection, so the user cannot switch CASL runtime-error lines on
there, and no MCP tool changes it either. Therefore:

- Judge every call by its return value and by `GetLastError()` right after the call.
- When a call fails, write your own error line with `Write`, for example the built-in's name,
  its return value and the last error.
- Never conclude success from a missing error line.

| Cause | Last error | Effect |
|---|---|---|
| built-in not offered by vMeasure (not in `functions.md`) | -3056 | compiles, fails at run time ("not allowed in the current product variant"), script continues |
| built-in marked `-` (refused during a measurement) called while one runs | -10 | returns its error value |
| built-in allowed only during a measurement, called outside one | -9 | returns its error value (VM-CTRL-01) |
| built-in restricted to the GUI thread, called off it | wrong-context error | returns its error value |
| wrong number of arguments | -5002 | returns its error value |
| division by zero, `ln` / `log` of 0 | (division-by-zero error) | **script ends**, status `Failure` |
| `current_device.` call with no current device | (none) | vMeasure asks the user to pick a device in a dialog; if no device is picked the script ends with `FinishedCancel` |
