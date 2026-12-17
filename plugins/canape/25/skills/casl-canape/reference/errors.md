# Refusals and errors

What the script tools answer when they refuse, and how CASL reports compile and runtime
problems. Tool texts are quoted exactly; `<…>` is the value the caller passed.

## Tool layer (every script tool)

| Text | Meaning |
|---|---|
| `Script service not available.` | script support is not available in this CANape |
| `State service not available.` | the application state is unknown |
| `Application is closing.` | CANape shuts down |
| `Project not ready for access.` | a project is loading or closing; retry later |
| `Unknown precondition failure.` | any other state |
| `Main-thread dispatch timed out after 5s; the operation may still be running.` | the main thread did not take the call within 5 s — typically a modal dialog is open. Do not repeat the call blindly; check `script_state` and the Write window, and tell the user |
| `Main-thread dispatch failed.` | the dispatcher refused the call |
| `The request failed.` | the operation failed without a message |
| `Missing required argument '<k>'.` · `Argument '<k>' must be a string.` · `Argument '<k>' must not be empty.` | argument validation |
| `Arguments are missing or not an object.` · `Unknown or read-only property '<n>'.` · `Property '<n>' has the wrong type.` · `No writable property was given.` | `script_set_config` arguments |

## Script tools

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
The text is localized; the English text is quoted where it is fixed.

| Cause | Diagnostic |
|---|---|
| syntax error | a location line and a reason line |
| unknown function name | names the function |
| `<device>.` built-in without a device prefix | "expects device prefix" |
| unknown device prefix | "Unknown Module" |
| `goto` / label | goto and labels are not supported |
| `for (int k; …)` | "Explicit initialization is required for variables declared in a for loop's initialization clause" |
| `function double Twice(int a)` | "Unsupported Data-type for Function header argument. Use 'var', 'double', 'varref' or 'string'" |
| string literal over 1024 characters | "Maximal string length is 1024 characters" |
| character literal such as `'A'` | "Unknown symbol" |
| undeclared global variable, unknown virtual channel `calculated.<Name>` | "Unknown symbol" — such names are resolved when the script compiles |
| `#include` of a file that does not exist | "Cannot open include file" |

## CASL runtime errors

Runtime errors never open a dialog: they are written to the Write window as error text (read
them with `writewindow_read`), the built-in returns its error value and sets the last error,
and the script carries on unless noted.

**The error line may be missing.** Runtime-error lines reach the Write window, and so
`writewindow_read`, only if the project shows them. If runtime-error lines are missing and you
need them, ask the user to switch them on: Options > Display > Write Window > Message Selection >
**CASL runtime errors** (or **Display all**). It is a project setting, saved with the project; no
MCP tool changes it. Independently, judge a call by its return value and `GetLastError()`.

`GetLastError()` returns the code of the **last built-in called**: it is cleared before every
built-in call, so read it immediately after the call you want to judge. `GetLastErrorText(buffer)`
gives the text.

| Cause | Effect | Last error |
|---|---|---|
| built-in not allowed in this product | "not allowed in the current product variant"; the call still compiles | -3056 |
| built-in refused while a measurement runs | not allowed during a measurement | -10 |
| built-in that needs a running measurement, called outside one | allowed only during a measurement | -9 |
| built-in that must run on the GUI thread, called elsewhere | wrong-context error | — |
| wrong number of arguments | illegal or too many arguments for the function | -5002 |
| division by zero, `ln` / `log` of 0 | division-by-zero error; **the script ends**, status `Failure` | — |
| `current_device.` call with no current device | CANape asks the user to pick a device in a dialog; if none is picked, the script is terminated with `FinishedCancel` | — |

Every built-in in `functions.md` is allowed in CANape, so -3056 points to a name taken from
somewhere else.
