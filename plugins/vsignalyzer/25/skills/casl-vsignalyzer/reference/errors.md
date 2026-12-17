# Errors: what the script tools and CASL answer in vSignalyzer

An MCP refusal comes back as a tool error (`isError: true`) with one of the texts below. A CASL
runtime error is not a tool error: it is a return value and a last-error number in the script,
plus an entry in the Write window if the project shows those entries.

## MCP tool refusals

### Preconditions: every script tool and `writewindow_read`

| Text | Meaning |
|---|---|
| `Script service not available.` | the server is not fully set up |
| `State service not available.` | the server is not fully set up |
| `Application is closing.` | stop; nothing will run |
| `Project not ready for access.` | the project is still loading; retry later |

### Main-thread dispatch: every script tool

Script tools run on the main thread with a 5 s budget.

| Text | Meaning |
|---|---|
| `Main-thread dispatch timed out after 5s; the operation may still be running.` | the main thread is busy, typically a modal dialog (`Print`, a query) or a long compile. Do not repeat the call blindly; check `script_state` |
| `Main-thread dispatch failed.` | |
| `The request failed.` | the service failed without a message |

### Arguments

| Text |
|---|
| `Argument '<k>' must be a string.` |
| `Missing required argument '<k>'.` |
| `Argument '<k>' must not be empty.` |
| `Arguments are missing or not an object.` |
| `Unknown or read-only property '<n>'.` |
| `Property '<n>' has the wrong type.` |
| `No writable property was given.` |

### Script service

| Text | When |
|---|---|
| `Read-only properties cannot be set: <list>.` | `script_set_config` |
| `No project is open.` | any; `project_new` or `project_open` first |
| `scriptName must not be empty.` | |
| `More than one script is named '<n>'.` | two task-list entries with that file name |
| `No script named '<n>'.` | the name is the file name **with** extension, as `script_list` shows it |
| `filePath must not be empty.` | `script_create` |
| `Unknown startEvent '<e>'. Allowed: <list>.` | in vSignalyzer the list omits `OnBeforeMeaStart`, `OnMeaStart`, `OnMeaStop`, `OnDeviceOnline`, `OnDeviceOffline`, `OnMeaStartOnLogger` |
| `A script named '<n>' is already in the task list.` | `script_create` with a file name already listed |
| `The script at '<p>' could not be added to the task list.` | e.g. the file does not exist; `script_create` never writes one |
| `Script '<n>' is running; stop it before deleting it.` | `script_delete` |
| `The start event of script '<n>' is set by CANape and cannot be changed.` | an `OnCall` / `OnMacro` task; the text says "CANape" in vSignalyzer too |
| `No device named '<d>'.` | `script_set_config deviceName` |
| `Give either scriptName or code, not both and not neither.` | `script_check` |
| `Script '<n>' has no file to compile.` | `script_check scriptName` |
| `Scripts are disabled in this project.` | `script_start` |
| `Script execution is currently paused; the script would not run.` | `script_start` |
| `Script '<n>' is already running.` | `script_start` |
| `Script '<n>' could not be started.` | `script_start`, no better message available |
| `Script '<n>' could not be stopped.` | `script_stop` |

A script that does not compile is **not** a refusal: `script_check` and `script_create` succeed
with `compiled=false` and `diagnostics[]`.

## CASL runtime errors

A failing built-in returns its error value, sets the last error and, if the project shows CASL
runtime errors, writes an entry to the Write window: `'<script>' (<file>:<line>): <text>`. The
script **continues**.

- Read `GetLastError()` directly after the call: calling a built-in clears the last error first.
- Judge a call by its return value and the last error, not by the Write-window entry.
- The refusal text for a built-in that vSignalyzer does not offer names the function; match on
  the function name, not on the wording.

**Runtime-error lines in the Write window.** They reach the Write window (and so
`writewindow_read`) only if the project shows them. If runtime-error lines are missing and you
need them, ask the user to switch them on: Options > Display > Write Window > Message Selection >
**CASL runtime errors** (or **Display all**). It is a project setting, saved with the project; no
MCP tool changes it. Independently, judge a call by its return value and `GetLastError()`.

| Last error | Typical cause in vSignalyzer |
|---|---|
| -3056 | the built-in is not offered in vSignalyzer: it compiles, but at run time returns -1 with this last error |
| -3048 | the built-in is offered but refused in vSignalyzer (VS-NEG-06 in [examples.md](examples.md)); also `SaveSignals` without an input file |
| -9 | the built-in is allowed only during a measurement, which vSignalyzer never has (`ClockControlStart`, `ClockControlStop`) |
| -5040 | `OpenMeasurementFile` on a missing path (VS-MDF-02) |
| -5014 | `MeasFileStartTime` without a file id, or with an unknown file id |
| -3062 | `GetArg` index out of range |

An invalid INI handle writes its own error entry and sets a last error; `IniFile...` built-ins
return -3 for it.

Division by zero ends the script with `status` = `Failure`.

## Compile errors in `diagnostics`

| Cause | Example |
|---|---|
| syntax error; the diagnostic names the line | VS-NEG-01 |
| unknown function: a name that is neither defined in the script nor a built-in | |
| a `<device>.` built-in called without a prefix | |
| unknown device or file prefix | VS-NEG-09 |
| `goto` and labels are not supported | VS-NEG-02 |
| `for` declaration without initializer | VS-NEG-04 |
| a function-only built-in used in a script ("can not execute in this context") | |
| variable names are case-sensitive: an undeclared spelling | VS-LANG-14 in [language.md](language.md) |
| conditional operator without parentheses around the condition | VS-LANG-28 in [language.md](language.md) |
| function parameter of a type other than `var`, `double`, `varref`, `string` | VS-LANG-35 in [language.md](language.md) |
