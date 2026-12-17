# Argument values and return values

What `functions.md` does not show: which values an argument accepts and what a return value means,
for built-ins where the name or the signature suggests something else. A built-in that is not
listed here is not necessarily obvious: if a value is not documented in this skill, ask the user
to look it up in the syntax help instead of guessing it.

## Built-ins that can open a dialog

An open dialog blocks every later MCP call. These built-ins have an argument that prevents it, and
the default is often the wrong one for a script that runs unattended.

### `guiMode`: dialog for the file comment

**Always pass 2.**

| Built-in | Default | Position |
|---|---|---|
| `SaveDisplayBuffers` | **0** | 2nd argument |
| `SaveSignals` | 2 | 6th argument |
| `SaveCalculatedSignals` | 2 | 5th argument |

| `guiMode` | Meaning |
|---|---|
| 0 | the configuration settings decide, so the dialog **can** open |
| 1 | the dialog opens |
| 2 | no dialog |

```casl
SaveDisplayBuffers("buffer.mf4", 2);
SaveSignals("signals.mf4", "FILE1", 0, -1, 0, 2);
SaveCalculatedSignals("virtual.mf4", 0, -1, 0, 2);
```

### `silent`: dialog for errors and questions

**Always pass 1.** The default is 0 for all three.

| Built-in | Position | Call |
|---|---|---|
| `RecorderStart` | 3rd argument | `RecorderStart("Recorder", 1, 1);` |
| `RecorderStop` | 3rd argument | `RecorderStop("Recorder", 1, 1);` |
| `ConvertFile` | 8th argument | `ConvertFile("MDF2ASC", "in.mf4", "out.asc", 1, 0, 0, 0, 1);` |

### No argument to prevent the dialog

- `<device>.ImportDatabase` opens a dialog if the imported database conflicts with the device
  database. Do not call it from a script that runs unattended.
- `<device>.ModifyParameterPhysValue`, `<device>.ModifyParameterRawValue` and
  `<device>.ModifyParameterStringValue`: leave out the last argument `modifyAnswer`. Then a value
  outside the standard range is not written and no dialog opens. With a variable that holds 0 or 2
  CANape asks the user; 1 limits the value and 3 keeps the old one without a question.

## Built-ins that overwrite files

| Built-in | Existing file |
|---|---|
| `SaveDisplayBuffers` with `guiMode` 2 | **overwritten without a question** |
| `ExportDisplayPage`, `ExportDisplayPageByIndex`, `ExportWindow`, `CreateLabelListFile` | **overwritten by default**; pass 0 for `overwriteExisting` to prevent it |
| `SaveConfiguration`, `XlsSaveFile`, `<device>.StartCalibrationHistory` | always overwritten |
| `GenerateCanapeKernelConfigs` | configuration files in the target folder are deleted first |
| `SaveSignals`, `SaveCalculatedSignals`, `SplitMeasurementFile`, `RewriteMeasurementFile` | overwritten only if bit 0 of `options` is set |
| `FileCopy`, `FileRename`, `PDFWriteToFile`, `IniFileWrite`, `MdmSaveFile` | overwritten only if the overwrite argument is 1 |

`IniFileWrite` without a file name writes back to the file given to `IniFileCreate` and overwrites it.

## Return values that are easy to misread

There is no common convention: 0 is success for some built-ins and failure for others.

| Built-in | Return value |
|---|---|
| `FileExists` | **0 = the file exists**, 1 = it does not |
| `StrMatch` | **0 = match**, 1 = no match, -1 = error. Wildcards `*` and `?` |
| `RecorderIsStarted` | **0 = started** (running or paused), -2 = no such recorder, -3 = not started |
| `RecorderIsPaused` | **0 = paused**, 1 = running, -2 = no such recorder, -3 = not started |
| `IsNetworkActive` | 1 = active, 0 = not active, -1 = error, e.g. an unknown network |
| `XmlLoadDoc` | 0 = error, otherwise the handle |
| `XmlGetNodeString`, `XmlGetAttributeString` | **0 = error**, any other value = success, also a negative one |
| `XmlWriteNodeStringToFile`, `XmlWriteCodedNodeStringToFile` | **0 = error**, any other value = success |
| `HexFileLoad`, `HexFileSave`, `HexFileSetData`, `HexFileGetData` | **1 = success**, 0 = error |
| `IniFileWrite` | **1 = success**, -3 = invalid handle, -4 = file exists and `overwrite` is 0, -5 = cannot be written, -6 = no path |
| `OpenFile` | the handle; on failure 1 and a last error, so check `GetLastError()` |
| `GetDevice` | 0 = no device found, -1 = error, otherwise the type bits of the device |
| `AddMeasFileAttachment` | index of the new attachment (>= 0), negative = error |
| `SignalValueIteratorIncrement` | 0 = next value, -5 = end of the signal, other values = error |
| `SignalValueIteratorClose` | 0 = closed, -2 = invalid or already closed handle |

## Properties of `GetCanapeProperty`

`GetCanapeProperty(<variable>, "<property>")` returns 0, or -1 for an unknown property. The names
are fixed; any other name fails.

| Property | Type | Value |
|---|---|---|
| `ProgramPath` | string | folder of the executable |
| `UserFolder` | string | folder of the installed application |
| `WorkingDirectory` | string | working directory, the project folder |
| `ConfigurationName` | string | active configuration without extension |
| `ConfigurationDirectory` | string | folder of the active configuration |
| `ConfigurationPath` | string | full path of the active configuration |
| `AppTitle` | string | product name, e.g. `CANape` |
| `ContainerTempFolder` | string | user-defined folder for container files, may be empty |
| `AppMainVersion`, `MainVersion` | value | main version of the product / of the common core |
| `MinorVersion`, `ServicePackVersion`, `BuildVersion` | value | remaining parts of the version |
| `vMdmOutputDir`, `vMdmAttachmentsDir` | string | folders of a vMDM preprocessing step |

The paths of `ProgramPath`, `UserFolder`, `WorkingDirectory` and `ConfigurationDirectory` end with
a backslash.

## Type masks of `GetDevice`

The first argument is a bit mask, the second the index among the matching devices. The names are
defined in `DeviceTypeDefinitions.cns`, which CANape installs in its include folder.

| Name | Mask |
|---|---|
| `DEVICE_TYPE_ALL` | `0xFFFFFFFFu` |
| `DEVICE_TYPE_CCP` | `0x8` |
| `DEVICE_TYPE_CAN` | `0x10` |
| `DEVICE_TYPE_HEXEDIT` | `0x80` |
| `DEVICE_TYPE_XCP` | `0x100` |
| `DEVICE_TYPE_LIN` | `0x10000` |
| `DEVICE_TYPE_FLEXRAY` | `0x40000` |
| `DEVICE_TYPE_FILE` | `0x1000000` |

## Conversion types

First argument of `ConvertFile` and `GetConvertFileErrorMessage`:

| Type | Purpose |
|---|---|
| `LOG2MDF`, `ASC2MDF`, `GPS2MDF`, `ATFX2MDF`, `TDMS2MDF` | import into MDF |
| `MDF2ASC`, `MDF2MAT`, `MDF2XLS` | export to ASCII, MATLAB, Excel |
| `MDF2EXT` | MDF batch converter |
| `MDFSplit`, `MDFMerge`, `MDFSort` | cut out a time range, merge, sort |
| `MDFX2MDF` | restore an anonymous MDF file |

## Measurement data filters

- `SetMeasurementDataFilter(<signal>, "<condition>")`: **`X` stands for the signal**, e.g.
  `"X > 0"` or `"(x > 0) && (x < 2)"`. The signal name does not work there.
- The result is 0 for success and -6 for an error in the condition. The last error stays 0, so
  check the return value.
- `AddMeasurementDataFilterValue` is for numerical signals, `AddMeasurementDataFilterString` only
  for string signals; the wrong one returns -6. Up to 20 values can be added.
- While a filter is active, `sizeof(<signal>)` counts only the values that pass it.

```casl
long r;
r = SetMeasurementDataFilter(FILE1.MySignal, "X > 0");
if (r != 0)
{
  Write("filter refused: %d", r);
}
```

## Export of the Write window

`ExportWriteWindow(<file>, <flag>, <time>)`. **Without a flag the text goes to the clipboard and
no file is written, although the return value is 0.** Exporting to the clipboard replaces what the
user copied.

| `<flag>` | Target | | `<time>` | Time column |
|---|---|---|---|---|
| 0 (default) | clipboard | | 0 | none |
| 1 | CSV file | | 1 | relative |
| 2 | HTML file | | 2 / 3 | absolute, without / with date |

`ClearWriteWindow` empties the window, not the log that `writewindow_read` returns: keep using
`sinceNumber`. An option of the Write window can switch `ClearWriteWindow` off.

## Strings, buffers and encodings

- **`StrFind` needs a variable as first argument.** A literal compiles, but the call returns -2 at
  run time (CS-STR-08).
- **UUIDs are arrays, not strings:** `CreateUUID`, `UUIDtoString` and `StringToUUID` need an array
  of at least 16 elements for the UUID and of at least 36 for its text (CS-SYS-02).
- `ByteArrayToString(<text>, <array>, <encoding>)`: 0 MBCS, 1 ASCII, 2 UTF-8, 3 UTF-16 little
  endian, 4 UTF-16 big endian. The default -1 detects the encoding from the conversion rule of a
  signal and fails for a local array: pass the encoding there.
- `SScan` reads a `double` with `%g` or `%f`. `%lf` leaves the variable at 0 without an error.
- `XmlWriteCodedNodeStringToFile` with format 0 turns hexadecimal text (`48616C`) into binary
  data. It does not decode Base64.
- `ResolveMacros` knows the macros of the print dialog, e.g. `{CONFIGFILE}`, `{YEAR}`, `{MONTH}`,
  `{DAY}`, `{HOUR}`, `{MINUTE}`, `{SECOND}`. It returns 1 for an unknown one.

## Measurement files and recorders

- `SignalValueIteratorOpen`: 0 = by index, 1 = synchronized by time with the first signal added.
  **Close every iterator with `SignalValueIteratorClose`**, also when the script leaves early: it
  stays open after the script has ended and uses resources (CS-MDF-02).
- `SetGlobalCursorMode`: 0 = off, 1 = measurement cursor, 2 = difference cursor.
- `MeasEventCreate`, type: 0 recording period, 1 recording interrupted, 2 acquisition interrupted,
  3 start trigger, 4 stop trigger, 5 trigger, 6 marker. Cause: 0 unknown, 1 error, 2 device,
  3 script, 4 user.
- `AddMeasFileAttachment`, mode: 0 embedded and compressed, 1 embedded, 2 link with checksum,
  3 link without checksum.
- `MeasCommentFieldWrite` writes to an **existing** field of a recorder: `Name`, `Division`,
  `Project`, `Subject`, `Comment` or one created with `MeasCommentFieldCreateEx`. -2 = no such
  field. `"<DefaultRecorder>"` addresses the default recorder, an empty name all recorders.
- `ActivateTrigger` and `DeactivateTrigger` fail while the recorder runs.
- `<device>.SaveParametersetFromMDF` needs a measurement file with a calibration signal, which
  the recorder stores only if this is switched on in the measurement configuration.
- `GetDisplayPageName` counts pages from 1; `GetComment` and the attachment and event functions
  count from 0.
- **A script that uses `FILE2.…` is ended when the file `FILE2` is closed**, also by its own
  `CloseMeasurementFile("FILE2")`. Close the file from another script.
- `GetGroupTimeOffset` and `SetGroupTimeOffset` need a `varref` variable: set it with `SetVarref`
  first.

## Built-ins that differ from the syntax help

| Built-in | Difference |
|---|---|
| `<device>.PlausibilityCheck` | no longer supported since CANape 19; the call compiles and fails. Use ASAP2 Studio |
| `DiagSetParameter`, `DiagSetParameterString`, `DiagSetParameterSymbolic` | the optional `index` that the syntax help shows does not compile ("Too many parameters"): pass three arguments |
| `Online`, `Offline` | without a device prefix they switch **all** devices |
| `<device>.DiagGetAddressingMode` | pass the buffer, and only for a device with a diagnostic driver |
| `EnableControl` | returns 0 also if the panel does not exist |
