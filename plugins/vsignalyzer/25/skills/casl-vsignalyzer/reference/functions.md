# CASL built-ins in vSignalyzer

The built-ins that vSignalyzer offers to users, by help chapter. A built-in that is not listed here is not available to agent scripts in this skill.

- **Signature**: `(optional)` and `= default` mark optional arguments. `<device>.` needs a device or
  measurement-file prefix (`MyDevice.Name(...)`), or `current_device.` for the current device.
- **During meas.**: `+` usable while a measurement runs, `-` refused while one runs, `*` with
  restrictions; the help topic of the built-in has the details.

## Calibration

| Signature | Purpose | During meas. |
|---|---|---|
| `void <device>.BeginModify()` | This function controls the block-by-block modification of a device. | + |
| `void <device>.EndModify()` | This function controls the block-by-block modification of a device. | + |
| `long GetParameterAdjustable(SIGNALREF <signal>)` | Returns 1 if the parameter is adjustable, 0 if not, -2 if no calibration method is active. | + |
| `long <device>.GetParameterPhysValue(STRING variableName, VALREF outputVariable, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the physical value of an object is determined as text via the object name. | + |
| `long <device>.GetParameterRawValue(STRING variableName, VALREF outputVariable, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the raw value of an object is determined as text via the object name. | + |
| `long <device>.GetParameterStringValue(STRING variableName, BUFFER outputStringBuffer, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the string value of an object is determined as text via the object name. | + |
| `long <device>.LoadParameterset(STRING fileName, VAL filterType (optional), STRING filter1 (optional), ... )` | This function loads a parameter set file for the selected device. | + |
| `long <device>.ModifyParameterPhysValue(STRING variableName, VAL variableValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the physical value of an object is changed as text via the object name. | + |
| `long <device>.ModifyParameterRawValue(STRING variableName, VAL variableValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the raw value of an object is changed as text via the object name. | + |
| `long <device>.ModifyParameterStringValue(STRING variableName, STRING stringValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the string value of an object is changed as text via the object name. | + |
| `long <device>.SaveParameterset(STRING fileName, VAL filterType (optional), STRING filter1 (optional), ... )` | This function saves a parameter set file of the selected device. | + |
| `long SetParameterAdjustable(SIGNALREF <signal>, VAL makeAdjustable)` | Makes a parameter adjustable (`makeAdjustable` 1) or not adjustable (0). Returns 0 on success, -1 on error, -2 if no calibration method is active. | - |
| `long <device>.SetParameterPhysValue(STRING variableName, VAL variableValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the physical value of an object is set as text via the object name. | + |
| `long <device>.SetParameterRawValue(STRING variableName, VAL variableValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the raw value of an object is set as text via the object name. | + |
| `long <device>.SetParameterStringValue(STRING variableName, STRING stringValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the string value of an object is set as text via the object name. | + |

## Constructs / Miscellaneous Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `double MakeARGB(VAL alpha, VAL red, VAL green, VAL blue)` | Calculates the color value from an alpha value and the additive mixture of the three basic colors red, green and blue. | + |
| `long MakeRGB(VAL red, VAL green, VAL blue)` | Calculates the color value based on the additive mixture of the three primary colors red, green and blue. | + |

## Data Mining Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long DataMiningCloseAnalysisFile(VAL handle)` | Closes a result file previously opened with DataMiningOpenAnalysisFile(). | + |
| `long DataMiningDisplayHit(VAL index, VAL flags = 0 (optional), VAL dmrHandle = 0 (optional), VAL waitToFinish = false (optional))` | Corresponds to the Show Hits menu entry in the Symbol Explorer. | + |
| `long DataMiningGetFileCount(VALREF fileCount, VAL flags = 0 (optional), VAL source = 0 (optional), VAL dmrHandle = 0 (optional))` | Returns either a number of analysis measurement files or the number of available result files (DMR), depending on the source specification. | + |
| `long DataMiningGetFileName(BUFFER fileName, VAL index = -1 (optional), VAL flags = 0 (optional), VAL source = 0 (optional), VAL dmrHandle = 0 (optional))` | Returns a specified file name whose source can be determined using a parameter. | + |
| `long DataMiningGetHitCount(VALREF hitCount, VAL index = -1 (optional), VAL flags = 0 (optional), VAL dmrHandle = 0 (optional))` | Returns the number of hits of an entire analysis or the number of hits of individual measurement files of such an analysis. | + |
| `long DataMiningGetHitProperty(REFERENCE outputVariable,  STRING propertyNameString, VAL index, VAL flags = 0 (optional), VAL dmrHandle = 0 (optional))` | Returns either a string or a double value, depending on the requested property of a hit. | + |
| `unsigned long DataMiningOpenAnalysisFile(STRING fileName)` | Returns a handle to a requested result file (DMR). | + |

## Data Mining Functions / Runtime Control

| Signature | Purpose | During meas. |
|---|---|---|
| `long DataMiningCreateHit(VAL time, STRING fileName = "" (optional), STRING comment = "" (optional), STRING hitName = "" (optional), STRING analysisProfile = "" (optional))` | Creates a data mining hit at a desired time stamp. | + |
| `long DataMiningExit(STRING comment = "" (optional))` | Stops the analysis. | + |
| `long DataMiningExitFile(STRING comment = "" (optional), VAL flags = 0 (optional))` | Stops the analysis of the current file. | + |
| `long DataMiningExitMethod(STRING comment = "" (optional))` | Stops the analysis of the current method. | + |

## Data Mining Functions / Server Control

| Signature | Purpose | During meas. |
|---|---|---|
| `long DataMiningCompareResults(STRING resultFileName1, STRING resultFileName2)` | Compares two data mining results for equivalence. | + |
| `long DataMiningStart(STRING resultFileName = "" (optional), STRING configFileName = "" (optional), VAL overwriteExisting = 0 (optional), VAL maxHitsPerFile = 0 (optional), VAL maxHitsTotal = 0 (optional), STRING comment = "" (optional), STRING fileFilters = "" (optional), STRING fileFiltersFileName = "" (optional), VAL flags = 0 (optional))` | Starts a data mining analysis for a specified data mining configuration (DMT file template). | - |
| `long DataMiningStatus(STRING resultFileName = "" (optional), VALREF progress = 0 (optional), BUFFER progressFileName = 0 (optional))` | Returns the status and, optionally, the processing progress of a data mining analysis which has been started. | + |
| `long DataMiningStop(STRING resultFileName = "" (optional), VAL savePartialResults = 1 (optional))` | This function stops a data mining analysis in progress. | + |

## Database

| Signature | Purpose | During meas. |
|---|---|---|
| `long CreateAttributeIncludeFile(STRING filename)` | Writes an include file with one `#define` per attribute of database variables. The names are the attribute IDs for `GetDatabaseVariableAttribute()` and the other attribute functions. The file must not exist yet. Returns the number of defines, a negative value on error (-5: the file exists). | + |
| `long GetAttributeDescr(BUFFER attributeDescr, VAL iitemInformationId)` | Copies the description of an attribute into a string. `iitemInformationId` is an attribute ID, see `CreateAttributeIncludeFile()`. Returns 0 on success, -1 on error. | + |
| `long GetAttributeIdentifier(BUFFER attributeIdentifier, VAL iitemInformationId)` | Copies the identifier of an attribute, the name used in the include file of `CreateAttributeIncludeFile()`, into a string. Returns 0 on success, -1 on error. | + |
| `long GetAttributeTitle(BUFFER attributeTitle, VAL iitemInformationId)` | Copies the title of an attribute into a string. `iitemInformationId` is an attribute ID, see `CreateAttributeIncludeFile()`. Returns 0 on success, -1 on error. | + |
| `long GetDatabaseVariableAttribute(BUFFER attributeValueText, SIGNALREF <signal>, VAL iitemInformationId)` | Copies the value of an attribute of a database variable as text into a string. `iitemInformationId` is an attribute ID, see `CreateAttributeIncludeFile()`. Returns 0 on success, -1 on error. | + |
| `long GetDatabaseVariableAttributeDescr(BUFFER attributeValueDescr, SIGNALREF <signal>, VAL iitemInformationId)` | Copies the description of an attribute of a database variable into a string. Returns 0 on success, -1 on error. | + |
| `long GetDatabaseVariableAttributeValue(VALREF attributeValue, SIGNALREF <signal>, VAL iitemInformationId)` | Reads the value of an attribute of a database variable as a number. Returns 0 on success, -1 on error. | + |
| `long GetDatabaseVariableComment(BUFFER resultString, SIGNALREF <signal>)` | Copies the comment of a database variable into a string. | + |
| `long GetDatabaseVariableConfigName(BUFFER resultString, SIGNALREF <signal>)` | Copies the name under which the configuration stores a database variable into a string. | + |
| `long GetDatabaseVariableLongName(BUFFER resultString, SIGNALREF <signal>)` | Copies the full name of a database variable into a string. | + |
| `long GetDatabaseVariableShortName(BUFFER resultString, SIGNALREF <signal>)` | Using this function, you can access the shortened name of a database variable to send it to another device, e.g. by way of a CAN message. | + |
| `long GetDatabaseVariableUnit(BUFFER resultString, SIGNALREF <signal>)` | Using this function, you can access the unit of measure of a database variable to send it to another device, e.g. by way of a CAN message. | + |

## Device Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.FrSendFrame(VAL slotId, VAL cycleCount, VAL channelId, ARRAYREF messageData, VAL messageSize)` | This function is used to send raw data to a device via FlexRay. | + |
| `long <device>.GetApplicationName(BUFFER applicationName)` | Returns the program name, i.e. | + |
| `long <device>.GetDatabaseName(BUFFER databaseName, VAL index = 0 (optional))` | Returns the name(s) of the database(s) of the device or the name of the measurement file associated with a measurement file identifier. | + |
| `long <device>.GetMemoryImageFileName(BUFFER memoryImageFileName)` | Reads the file name of the memory image of the device. Returns 1 if there is one, 0 if none is configured, -1 on error, -2 if the device does not support memory images. | + |
| `long <device>.GetVariable(VARREF output_reference, VAL variableIndex, VAL databaseIndex = 0)` | The function returns the reference to a variable/signal from the device database or a measurement file. | + |
| `long <device>.GetVariableByName(VARREF output_reference, STRING variableName, VAL databaseIndex = 0)` | The function returns the reference to a variable/signal from the device database or a measurement file. | + |
| `long <device>.GetVariableCount(VAL databaseIndex = 0)` | This function returns the number of variables/signals in a device database or a measurement file. | + |
| `long <device>.SendMessage(OPT_INLIST optionalArgumentList (minimal 1 - maximal 65 arguments depending on driver type))` | This function sends raw data to a device. | + |

## Evaluation

| Signature | Purpose | During meas. |
|---|---|---|
| `long CalculateSignal(SIGNALREF calculatedSignal, VAL waitToFinish = true)` | This function initiates recalculation of a virtual measurement file channel. | - |
| `long CrossCorrelation(SIGNALREF <signal1>, SIGNALREF <signal2>, VAL deltaTime, VAL options, VALREF timeShift, ARRAYREF crossCorArray (optional))` | This function calculates the cross-correlation of two input signals and the time shift which maximizes the cross-correlation. | + |
| `long GetComment(VAL position, BUFFER outputString, VALREF time (optional))` | Together with the GetCommentCnt() function, this function permits access to the comments which were entered during the measurement. | + |
| `long GetCommentCnt()` | Together with the GetComment() function, this function permits access to the comments which were entered during the measurement. | + |
| `long GetCursorTime(VALREF time, VAL mode)` | Reads the time of a cursor in seconds: `mode` 1 = measurement cursor, 2 = difference cursor. Uses the global cursor, or the cursor of the window if the global cursor is off. Returns 0 on success, 1 if no cursor is active. | + |
| `long GetDifferenceCursor(VALREF time)` | This function reads the time stamp at the current position of the global difference cursor (second cursor) and returns it in the specified variable (in seconds since the start of the measurement). | + |
| `long GetGlobalCursor(VALREF time)` | This function reads the time stamp at the current position of the global measurement cursor and returns it in the specified variable (in seconds since the start of the measurement). | + |
| `long GetGlobalCursorMode(VALREF mode)` | This function returns the mode of the global measurement cursor. | + |
| `long <device>.GetGlobalTimeOffset(VALREF timeOffset)` | With the global time offset, all signals of an opened measurement file can be shifted in time. |  |
| `long GetGroupTimeOffset(VARREF signal, VALREF timeOffset)` | The Group Time Offset allows all signals belonging to a common channel group to be shifted in time. |  |
| `long GetMeasurementDataBytes(ARRAYREF byteOut, SIGNALREF <signal>, VAL indexIntoMbuffer, VALREF byteOutSize (optional))` | This function returns RAW data bytes of the measured value from the measurement signal. | + |
| `long GetMeasurementString(BUFFER resultString, SIGNALREF <signal>, VAL indexIntoMbuffer)` | Determines the measured value of a signal at a given index as a string. | + |
| `long GetRawBitsFromSignal(VALREF signal, VAL bitOffset, VAL bitCount)` | Using this function, parts of a signal of the integer data type can be extracted. | + |
| `long GetRawByteFromSignal(VALREF signal, VAL byteIndex)` | Using this function, parts of a signal of the integer data type can be extracted. | + |
| `long GetTriggerCount(STRING fileID)` | This function returns the number of trigger events which were recorded in a loaded measurement file or in the measurement buffer (for the last measurement). | + |
| `long GetTriggerInfo(STRING fileID, VAL index, VALREF triggerTime, BUFFER triggerText = NULL (optional), VALREF preTriggerTime = NULL (optional), VALREF postTriggerTime = NULL (optional), VALREF triggerType = NULL (optional))` | This function returns information on a specific trigger event in a loaded measurement file or in the measurement buffer (for the last measurement). | + |
| `long GetXAxisValueText(REFERENCE arrayReference, VAL axisElementValue, BUFFER outputValue)` | Copies the text of an X axis point of a curve or map into a string. Returns 0 on success, -1 on error. | + |
| `long GetYAxisValueText(REFERENCE arrayReference, VAL axisElementValue, BUFFER outputValue)` | Copies the text of a Y axis point of a map into a string. Returns 0 on success, -1 on error. | + |
| `long SetDifferenceCursor(VAL time, VAL refreshGUI = 1 (optional))` | This function sets the global difference cursor to a time to be specified (in seconds). | + |
| `long SetGlobalCursor(VAL time, VAL refreshGUI (optional))` | This function sets the global measurement cursor to the specified time (in seconds). | + |
| `long SetGlobalCursorMode(VAL mode)` | This function switches the global measurement or difference cursor on and off. | + |
| `long <device>.SetGlobalTimeOffset(VAL timeOffset)` | With the global time offset, all signals of an opened measurement file can be shifted in time. |  |
| `long SetGroupTimeOffset(VARREF signal, VAL timeOffset)` | The Group Time Offset allows all signals belonging to a common channel group to be shifted in time. |  |
| `void SetValidateResult(STRING formatString, OPT_INLIST optionalArgList)` | The SetValidateResult() function is called by the validation block if validation failed. | + |
| `long SetVarref(VARREF output_reference, SIGNALREF <signal>)` | Initialize a reference variable. | + |
| `long SetXAxisValueText(REFERENCE arrayReference, VAL axisElementValue, STRING inputValue)` | Sets an X axis point of a curve or map from a text. Returns 0 on success, -1 on error. | + |
| `long SetYAxisValueText(REFERENCE arrayReference, VAL axisElementValue, STRING inputValue)` | Sets a Y axis point of a map from a text. Returns 0 on success, -1 on error. | + |

## File functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long CloseFile(VAL fileHandle)` | This function closes a text file that was opened with OpenFile(). |  |
| `long CreateDirectory(STRING directoryPath)` | The function creates a new directory. |  |
| `long FGets(VALREF fileHandle, BUFFER buffer, VAL maxCharactersToGet, VAL ignoreNewline (optional))` | The function reads a string from a text file and saves it in the buffer. |  |
| `long FileCopy(STRING sourceFileName, STRING targetFileName, VAL replaceExistingFile = false (optional))` | Copies a file. | + |
| `long FileExists(STRING fileName)` | This function checks whether the specified file exists. | + |
| `long FileFindClose(VAL findHandle)` | The FileFind functions can be used to search for files in the file system using a file name with wildcards. | + |
| `long FileFindFirst(STRING fileSpec, BUFFER filename, VALREF attributes (optional), VALREF size (optional), VAL flags = 0 (optional))` | The FileFind functions can be used to search for files in the file system using a file name with wildcards. | + |
| `long FileFindNext(VAL findHandle, BUFFER filename, VALREF attributes (optional), VALREF size (optional))` | The FileFind functions can be used to search for files in the file system using a file name with wildcards. | + |
| `long FileRemove(STRING fileName)` | This function deletes the specified file. | + |
| `long FileRename(STRING oldFileName, STRING newFileName, VAL replaceExistingFile = false (optional))` | The function renames (or moves) a file. | + |
| `void FPrint(VAL fileHandle, STRING formatString, OPT_INLIST optionalArgList)` | This function writes formatted data to a text file. |  |
| `long FScan(VALREF fileHandle, STRING formatString, OPT_OUTLIST optionalOutputArgList (maximal 16 arguments))` | This function reads formatted data from a text file. |  |
| `long GetFileDirFromPath(STRING path, BUFFER directory)` | These functions extract the respective component of a transmitted file path. |  |
| `long GetFileDriveFromPath(STRING path, BUFFER drive)` | These functions extract the respective component of a transmitted file path. |  |
| `long GetFileExtFromPath(STRING path, BUFFER extension)` | These functions extract the respective component of a transmitted file path. |  |
| `long GetFileNameFromPath(STRING path, BUFFER name)` | These functions extract the respective component of a transmitted file path. |  |
| `long MergeFilePath(BUFFER path, STRING drive, STRING directory, STRING name, STRING extension)` | This function creates a complete file path from the transferred component. |  |
| `unsigned long OpenFile(STRING fileName, STRING fileOpenMode)` | This function opens a text file. |  |

## File functions / File Functions (INI)

| Signature | Purpose | During meas. |
|---|---|---|
| `long IniFileClose(VAL iniHandle)` | This function closes the handle of an ini file. |  |
| `long IniFileCreate(STRING filename = ""(optional), VALREF errorcode_reference = NULL (optional))` | This function creates a new IniFile handle in order to create a new .ini or .cna file. |  |
| `long IniFileExistsKey(VAL iniHandle, STRING key, STRING section)` | This function tests whether a key exists in this section. |  |
| `long IniFileExistsSection(VAL iniHandle, STRING section)` | This function tests whether a section exists in the ini file. |  |
| `double IniFileGetNumericValue(VAL iniHandle, STRING key, STRING section, VAL default)` | This function reads a numeric value associated with a given key in a specified section. |  |
| `long IniFileGetStringValue(VAL iniHandle, STRING key, STRING section, STRING default, BUFFER out)` | This function reads a string from a key-value pair in a section and writes the value to a buffer. |  |
| `long IniFileWrite(VAL iniHandle, STRING fileName, VAL overwrite = 0)` | This function writes the content of the IniFile handle to the specified file. |  |
| `long IniFileWriteNumericValue(handle, key, section, value);` | This function writes a numerical value to the section as a key-value pair. |  |
| `long IniFileWriteStringValue(handle, key, section, value);` | This function writes a numerical value to the section as a key-value pair. |  |

## File functions / File Functions (MDF)

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateAllMeasurementDataFilters(STRING fileID = "", int active = 1);` | Activates/deactivates all signal value filters of the entire configuration or of the signals of a loaded measurement file (see help in the program). | - |
| `long ActivateMeasurementDataFilter(SIGNALREF <signal>, VAL activate = 1)` | Activates/deactivates all signal value filters of the entire configuration or of the signals of a loaded measurement file (see help in the program). | - |
| `long AddMeasFileAttachment(STRING mf4FileIdOrName, STRING attachmentFileName, VAL mode = 0, STRING mimeType (optional), STRING comment (optional))` | Adds a new attachment to a measurement file in MDF4 format. | + |
| `long AddMeasurementDataFilterString(SIGNALREF <signal>, STRING filterValue)` | Adds a tabular signal value filter with the specified value or text to a measurement signal (see program help). | - |
| `long AddMeasurementDataFilterValue(SIGNALREF <signal>, VAL filterValue)` | Adds a tabular signal value filter with the specified value or text to a measurement signal (see program help). | - |
| `long CloseMeasurement(STRING fileName)` | Closes a loaded measurement with all its files. Returns 0 on success, 1 if the identifier is unknown, -1 on error. | * |
| `long CloseMeasurementFile(STRING measurementFileIdentifier)` | This function closes a measurement file that was opened with OpenMeasurementFile(). | + |
| `long ConvertFile(STRING conversionTypeString, STRING inputFile, STRING outputFile = "" (optional), VAL wait = false (optional), VAL options = 0 (optional), VAL time1 = 0 (optional), VAL time2 = 0 (optional), VAL silent = false (optional))` | This function converts MDF measurement files into another file format or other file formats into the MDF format. | + |
| `long EditCommentMeasurementFile(STRING measurementFileIdentifier (optional), STRING titleForFileSelectionDialog (optional))` | Opens a dialog for editing the measurement file comment. Do not call it from a generated script: the open dialog blocks the MCP server. | - |
| `long GetConvertFileErrorMessage(STRING conversionTypeString, VAL errorCode, STRING errorMessage)` | This function returns the corresponding error text for an error code of the ConvertFile() function. | + |
| `double GetFileSize(STRING fileName)` | Returns the size of a file. | + |
| `long GetMeasFileAttachmentCount(STRING mf4FileIdOrName)` | Returns the number of attachments contained in the measurement file (MDF4 format). | + |
| `long GetMeasFileAttachmentProperties(STRING mf4FileIdOrName, VAL indexOfAttachment, BUFFER fileName, REFERENCE embedded (optional), BUFFER mimeType (optional), REFERENCE fileSize (optional), BUFFER comment (optional))` | Returns various properties of an attachment of a measurement file in MDF4 format. | + |
| `long MeasCommentFieldCreateEx(STRING fieldID, STRING fileID = "" (optional), VAL readOnly = 0 (optional), VAL dataType = 0 (optional), STRING initialValue = "" (optional), STRING unitName = "" (optional), STRING description = "" (optional), STRING language = "" (optional))` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentFieldGetInfo(STRING fileID, VAL index, BUFFER fieldIDBuffer (optional), VALREF readOnly (optional), VALREF dataType (optional), BUFFER valueBuffer (optional), BUFFER unitNameBuffer (optional), BUFFER descriptionBuffer (optional), BUFFER languageBuffer (optional))` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentFieldGetValue(STRING fieldID, STRING fileID, BUFFER valueBuffer)` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentFieldRemove(STRING fieldID, STRING fileID = "" (optional))` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentFieldSetValue(STRING fieldID, STRING fileID, VAL replace, STRING valueFormatString, OPT_INLIST optionalArgList)` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentFieldWrite(STRING fieldID, STRING recorderName, VAL replace, STRING valueFormatString, OPT_INLIST optionalArgList)` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasCommentGetFieldCount(STRING fileID = "" (optional))` | When a measurement is saved, a file comment consisting of various fields is also written to the file. | + |
| `long MeasEventCreate(STRING mf4FileIdOrName, STRING name, VAL type, VAL cause, VAL timestamp, STRING comment (optional), REFERENCE channelScope (optional))` | Adds a new event to the specified MDF file. | - |
| `long MeasEventGetCount(STRING mf4FileIdOrName)` | Returns the number of all events in an MDF file. | + |
| `long MeasEventGetInfo(STRING mf4FileIdOrName, VAL index, BUFFER name, REFERENCE scope, BUFFER comment (optional), REFERENCE type (optional), REFERENCE cause (optional), REFERENCE rangetype (optional), REFERENCE timestamp (optional))` | Provides detailed information (e.g. name, type, timestamp, etc.) about an event in an MDF file with the specified index. | + |
| `long MeasEventModify(STRING mf4FileIdOrName, VAL index, STRING comment)` | Modifies the comment of an existing event of the specified MDF file with a given index. | - |
| `long MeasEventRemove(STRING mf4FileIdOrName, VAL index, VAL compact = 0)` | Removes an event with the specified index from the specified MDF file. | - |
| `long MergeMeasurementFiles(STRING outputFile, VAL options, VAL voidTime, VAL reserved, STRING inputFile1, STRING inputFile2, ...)` | This function merges a series of MDF measurement files and saves the result in a new MDF file. | + |
| `long OpenMeasurementFile(STRING fileName, BUFFER assignedFileIdentifier (optional), STRING wantedIdentifier = "" (optional))` | This function opens a measurement file. | + |
| `long RemoveAllMeasurementDataFilters(STRING fileID = "");` | Removes all signal value filters from the entire configuration or from the signals of a loaded measurement file (see help in the program). | - |
| `long RemoveMeasFileAttachment(STRING mf4FileIdOrName, VAL indexOfAttachment, VAL compact = 0)` | Removes an existing attachment from a measurement file in MDF4 format. | + |
| `long RemoveMeasurementDataFilter(SIGNALREF <signal>)` | Deletes the signal value filter of a measurement file signal (see help in the program). | - |
| `long ReplaceFile(STRING fileName, VAL index)` | The function replaces the currently loaded measurement file with a previously saved measurement file. | + |
| `long ReplaceMeasurementFile(STRING measurementFileIdentifier, STRING newFileName, VAL hideMsgFileOpened = false (optional))` | This function replaces an already opened measurement file and assigns the identifier to another measurement file. | + |
| `long RewriteMeasurementFile(STRING mf4FileIdOrName, STRING outputFileName, VAL options = 0)` | Rewrites a measurement file in MDF4 format (compresses/uncompresses or removes deleted areas of attachments). | + |
| `unsigned long SaveCalculatedSignals(STRING outputFileName, VAL timeRangeStart = 0.0, VAL timeRangeEnd = -1.0, VAL options = 0, VAL guiMode = 2, VAL mdfVersion = 0, VAL mdfCompressionRate = 0, VAL signalFilterOption = 0, VAL signalListOption = 0, STRING signalList = "")` | This function can be used to select calculated virtual signals and write them to a new file. | - |
| `long SaveMeasFileAttachment(STRING mf4FileIdOrName, VAL indexOfAttachment, STRING outputFileName, VAL wait = false)` | Saves an attachment of a measurement file in MDF4 format to the file system. | + |
| `unsigned long SaveSignals(STRING outputFileName, STRING intputFileNameOrIdentifier = "", VAL timeRangeStart = 0.0, VAL timeRangeEnd = -1.0, VAL options = 0, VAL guiMode = 2, VAL mdfVersion = 0, VAL mdfCompressionRate = 0, VAL signalFilterOption = 0, VAL signalListOption = 0, STRING signalList = "", VAL includeStructures = 0, VAL includeBusMessages = 0)` | With this function, the number of signals and/or the time range of a measurement file or the measurement buffer can be selected and written to a new file. | - |
| `long SetMeasFileAttachmentProperties(STRING mf4FileIdOrName, VAL indexOfAttachment, STRING attachmentName, VAL mode = -1 (optional), STRING mimeType = "" (optional), STRING comment = "" (optional))` | Sets various properties of an attachment to a measurement file in MDF4 format. | + |
| `long SetMeasurementDataFilter(SIGNALREF <signal>, STRING filterCondition)` | Sets an algebraic signal value filter for the measurement file signal (see help in the program). | - |
| `long SplitMeasurementFile(STRING inputFile, STRING outputFile, VAL startTime, VAL endTime, VAL options = 0 (optional), VAL wait = false (optional))` | This function is used to cut out any time period from an MDF file and save it as a new file (see also MDFSplit). | + |

## File functions / File Functions (MDF) / SignalValueIteratorFunctions (overview)

| Signature | Purpose | During meas. |
|---|---|---|
| `long SignalValueIteratorAdd(VAL iteratorHandle, SIGNALREF <signal>)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long <device>.SignalValueIteratorAddByName(VAL iteratorHandle, STRING signalName)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorClose(VAL iteratorHandle)` | Closes an iterator opened with SignalValueIteratorOpen() and releases its resources. | + |
| `long SignalValueIteratorGetPhysValue(VAL iteratorHandle, SIGNALREF <signal>, VALREF value, VAL row=0, VAL column=0, VAL interpolate=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long <device>.SignalValueIteratorGetPhysValueByName(VAL iteratorHandle, STRING signalName, VALREF value, VAL row=0, VAL column=0, VAL interpolate=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorGetRawValue(VAL iteratorHandle, SIGNALREF <signal>, VALREF value, VAL row=0, VAL column=0, VAL interpolate=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long <device>.SignalValueIteratorGetRawValueByName(VAL iteratorHandle, STRING signalName, VALREF value, VAL row=0, VAL column=0, VAL interpolate=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorGetStringValue(VAL iteratorHandle, SIGNALREF <signal>, BUFFER outputStringBuffer, VAL row=0, VAL column=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long <device>.SignalValueIteratorGetStringValueByName(VAL iteratorHandle, STRING signalName, BUFFER outputStringBuffer, VAL row=0, VAL column=0)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `double SignalValueIteratorGetTime(VAL iteratorHandle)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorIncrement(VAL iteratorHandle)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `unsigned long SignalValueIteratorOpen(VAL iteratorMode)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorSeek(VAL iteratorHandle, VAL position)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |
| `long SignalValueIteratorSeekFirst(VAL iteratorHandle)` | The SignalValueIterator functions allow easy access to the signal values in a measurement file. | + |

## File functions / File Functions (XLS)

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.XlsAddWorksheet(STRING sheetName, VALREF newSheetIndex, VAL positionIndex=0, VAL copySheetIndex=0)` | This function adds a new worksheet to the Excel document in RAM. | + |
| `long <device>.XlsClearCells(VAL sheetIndex, VAL firstCol, VAL lastCol, VAL firstRow, VAL lastRow)` | This function deletes the Excel cells from the Excel document in RAM in the specified range. | + |
| `long <device>.XlsGetCellDoubleValue(VAL sheetIndex, VAL column, VAL row, VALREF value)` | This function supplies the value of the specified cell if it is a number | + |
| `long <device>.XlsGetCellFormula(VAL sheetIndex, VAL column, VAL row, BUFFER value)` | Reads the formula of a cell. Returns 0 on success, -2 if the sheet index is invalid, another negative value on error. | + |
| `long <device>.XlsGetCellHyperlink(VAL sheetIndex, VAL column, VAL row, BUFFER value)` | This function returns the hyperlink of the specified cell as a string. | + |
| `long <device>.XlsGetCellStringValue(VAL sheetIndex, VAL column, VAL row, BUFFER value)` | This function returns the value of the specified cell as a string. | + |
| `long <device>.XlsGetCellType(VAL sheetIndex, VAL column, VAL row, VALREF type)` | This function returns the type of the specified Excel cell. | + |
| `long <device>.XlsGetWorksheetByName(STRING sheetName)` | This function supplies the index of the specified worksheet as the return value. | + |
| `long <device>.XlsGetWorksheetCount()` | This function supplies the number of worksheets in the Excel document. | + |
| `long <device>.XlsGetWorksheetName(VAL sheetIndex, BUFFER sheetName)` | This function supplies the index of the specified worksheet as the return value. | + |
| `long <device>.XlsGetWorksheetSize(VAL sheetIndex, VALREF firstCol, VALREF lastCol, VALREF firstRow, VALREF lastRow)` | This function supplies the rectangle of Excel cells used in the specified worksheet. | + |
| `long <device>.XlsRemoveWorksheet(VAL sheetIndex)` | This function deletes a specified worksheet from the Excel document. | + |
| `long <device>.XlsSaveFile(BUFFER errorMessage)` | This function saves the version of the Excel document that exists in RAM. | + |
| `long <device>.XlsSetCellDoubleValue(VAL sheetIndex, VAL column, VAL row, VAL value)` | This function writes the value of the specified cell of type Number. | + |
| `long <device>.XlsSetCellFormula(VAL sheetIndex, VAL column, VAL row, STRING formulaString)` | Writes a formula, e.g. `"=SUM(A1:A3)"`, into a cell. Returns 0 on success, -2 if the sheet index is invalid, another negative value on error. | + |
| `long <device>.XlsSetCellHyperlink(VAL sheetIndex, VAL column, VAL row, STRING value, STRING hyperlink)` | This function writes the value of the specified cell of type string and links the cell with a hyperlink to the specified path. | + |
| `long <device>.XlsSetCellStringValue(VAL sheetIndex, VAL column, VAL row, STRING value)` | This function writes the value of the specified cell of type String. | + |

## File functions / File Functions (XML)

| Signature | Purpose | During meas. |
|---|---|---|
| `long XmlGetAttributeString(VAL xmlFileHandle, STRING xPath, STRING attr, BUFFER outValue, VAL iterationIndex = 0 (optional))` | This function is used within an XML file to copy the attribute value in the XML node addressed by the XPath syntax into the transferred string buffer. | + |
| `double XmlGetNodeNumeric(VAL xmlFileHandle, STRING xPath, VAL iterationIndex = 0 (optional))` | This function returns the numerical value of an XML node addressed by the XPath syntax within an XML file. | + |
| `long XmlGetNodeString(VAL xmlFileHandle, STRING xPath, BUFFER outValue, VAL iterationIndex = 0 (optional))` | This function copies the value string of an XML node addressed by the XPath syntax into the transferred string buffer within an XML file. | + |
| `unsigned long XmlGetNumberOfNodes(VAL xmlFileHandle, STRING xPath)` | This function is used to determine the number of values addressed within an XML file using XPath syntax. | + |
| `unsigned long XmlLoadDoc(STRING fileName)` | This function opens an XML file for later access. | + |
| `unsigned long XmlReleaseDoc(VAL xmlFileHandle)` | This function is used to close an XML file loaded by XmlLoadDoc(). | + |
| `long XmlWriteCodedNodeStringToFile(VAL xmlFileHandle, STRING xPath, STRING fileName, VAL format, VAL iterationIndex = 1 (optional))` | This function is used within an XML file to write the value string of an XML node addressed by the XPath syntax to the transferred file. | + |
| `long XmlWriteNodeStringToFile(VAL xmlFileHandle, STRING xPath, STRING fileName, VAL iterationIndex = 0 (optional))` | This function is used within an XML file to write the value string of an XML node addressed by the XPath syntax to the transferred file. | + |

## Flash Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.MergeToBinFile(STRING sourceFileBinary, STRING sourceFileParameter, STRING targetFileBinary, VAL stopOnError)` | Copies a parameter set from a parameter file to a binary input file. | - |

## Measurement

| Signature | Purpose | During meas. |
|---|---|---|
| `unsigned long SaveDisplayBuffers(STRING fileName, VAL guiMode = 0 (optional), STRING windowTitle = "" (optional), VAL timeMode = 0 (optional), VAL startTime = 0 (optional), VAL endTime = MAXTIME (optional), VAL mdfVersion = 0 (optional), VAL includeStructures = 0 (optional), VAL includeBusMessages = 0 (optional))` | This function saves the contents of the measurement buffer to the specified file. | - |

## Program Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `void Exit(VAL returnCode = 0 (optional))` | This function exits the program. | + |
| `void ExitSilently(VAL returnCode = 0 (optional))` | This function exits the program like `Exit()`, without dialogs. | - |
| `long ExportWriteWindow(STRING fileName (optional), VAL exportFlag = 0 (optional), VAL absoluteTime = 0(optional))` | Exports the contents of the Write Window to a file or the clipboard. | + |
| `long GetCanapeProperty(REFERENCE outputVariable, STRING propertyNameString)` | This function returns the requested property value or string. | + |
| `long ResolveMacros(STRING inputString, BUFFER outputString, VAL macroMode = 1 (optional))` | Using this function, macros can be resolved to a string. | + |
| `long SendMail(STRING subject, STRING text, STRING sendTo, STRING sendCC = "" (optional), STRING sendBCC = "" (optional), STRING attachments = "" (optional), VAL flags = 0)` | Sending of an e-mail using the system-internal e-mail client (MAPI). | + |

## Program Functions / Configurations

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateConfiguration(STRING configName, VAL immediate = 1 (optional), VAL silent = 0 (optional), VAL loadSequencial = 1 (optional))` | Activates the existing partial configuration with a specific display name. | - |
| `long AddEmptyPartialConfiguration(STRING configFile, STRING displayName, STRING parentConfig = "" (optional), VAL immediate = 1 (optional))` | Creates a new partial configuration and inserts it into an existing partial configuration. | - |
| `long ApplyConfigurationChanges()` | Executes previous calls of ActivateConfiguration() and DeactivateConfiguration() as bulk operations. | - |
| `long DeactivateConfiguration(STRING configName, VAL immediate = 1 (optional))` | Deactivates the existing partial configuration with a specific display name. | - |
| `long IsConfigurationActive(STRING configName)` | Checks whether the partial configuration with a specific display name is currently being displayed (activated). | - |
| `long LoadConfiguration(STRING configurationFile)` | This function merges a configuration file with the currently loaded configuration. | - |
| `long SaveConfiguration(VAL saveToFile = 1, STRING filename = "")` | This function saves the current configuration (*.cna) |  |

## Program Functions / Control

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateGraphicalElement(STRING axisTemplateName, STRING groupID, VAL activate)` | This function activates or deactivates graphical elements which are assigned to a defined group. | + |
| `long BrowserWindowExecuteJavascript(STRING windowTitle, STRING javaScript)` | Executes JavaScript in the loaded document of a browser window. |  |
| `void ClearWriteWindow();` | This function deletes the contents of the Write Window. | + |
| `long CloseWindow(STRING windowTitle)` | This function closes the window with the specified window title. | - |
| `void ComeToForeground()` | This function brings the program to the foreground. | + |
| `long CreateDisplayElement(VAL displayElementType, BUFFER inOutGuid, VAL displayPageIndex = -1, VAL flags = 0)` | Creates a display element on a display page: `displayElementType` 0 = text box, 1 = label, 2 = graphic, 3 = arrow. If `inOutGuid` is empty it receives a generated identifier; an identifier of your own must start with `DISPLAY_ELEMENT_`. `displayPageIndex` -1 = active page, `flags` 1 = create hidden. Returns a negative value on error (-5: the identifier is in use). | + |
| `long ExecuteMenuCommand(STRING commandIdString, VAL wait = false (optional), VAL secureMode = false (optional))` | This function calls menu commands of the application. | + |
| `long ExecuteWindowMenuCommand(STRING commandIdString, STRING windowTitle, VAL wait = true (optional))` | This function sends a menu command to a Program Window. | + |
| `void FitDisplayWindow(STRING windowNameOrGuid, VAL startValue, VAL endValue, VAL targetAxis (optional), STRING signalName = "" (optional))` | This function can be used to modify the range of an axis displayed in a Graphic Window in XY or Xt mode. |  |
| `long GetDisplayPageCount()` | Returns the number of available display pages. | + |
| `long GetDisplayPageName(BUFFER pageName = NULL (optional), VAL pageIndex = -1 (optional))` | Returns the index and, optionally, the name of the current display page or, in the case of specification of an optional page number, the associated name of the display page. | + |
| `long MoveWindow(STRING windowTitle, VAL x, VAL y, VAL width, VAL height)` | This function changes the size and position of the window with the specified window title. | - |
| `long OpenPanelWindow(STRING panelConfigurationPath, STRING windowTitle = "" (optional), STRING pageDisplayName = "" (optional))` | Opens a new Panel Window containing a specified panel configuration file (.xvp). | - |
| `void OpenWriteWindow();` | This function opens the Write Window. | + |
| `long SetDisplayElementProperty(STRING guid, STRING propertyName, STRING propertyValue, VAL updateNow = 1 (optional))` | Sets a property of a display element created with `CreateDisplayElement()`, e.g. "Text", "AppendText", "TextFormat" ("Markup", "Markdown", "RTF"; set it before "Text"), "ImagePath", "Active", "Position", "Size", "BackgroundColor". `propertyValue` is always a string. Returns 0 on success, a negative value on error. | + |
| `long SetDisplayPage(VAL pageNumber)` | Opens the display page with the corresponding number. | + |
| `long SetDisplayPageByName(STRING pageName)` | Opens the display page with the corresponding page title. | + |
| `long SetDisplayPageRelative(VAL pageOffset)` | Jumps ahead or behind by a certain number of display pages. | + |
| `void ShowWindow(STRING windowTitle)` | Using this function, focus can be assigned to a window (window is marked as active). | + |
| `void ShowWindowNumber(VAL windowNumber)` | Using this function, focus can be assigned to a window (window is marked as active). | + |
| `void UpdateCalibrationWindows()` | Update all calibration windows. | + |
| `long UpdateDisplayElements()` | Redraws all display elements in the project. | + |
| `long UpdateHTMLWindows(STRING windowTitle = "" (optional))` | This function refreshes all HTML Windows. | + |

## Program Functions / Output

| Signature | Purpose | During meas. |
|---|---|---|
| `void Beep(VAL frequency, VAL durationMs = 100 (optional))` | This function emits a signal tone. | + |
| `long CASLConsoleWrite(STRING formatString, OPT_INLIST optionalArgList)` | Writes a formatted text to the output view of the Functions Editor, or to the Write Window if the Functions Editor is not open. | + |
| `int ExportDisplayPage(STRING displayPageName, STRING filePathVar = "", int overwriteExisting = 1, STRING outputLayoutString = "", double zoomFactor = 1.0)` | Exports a display page to an image file. | + |
| `int ExportDisplayPageByIndex(int index, STRING filePathVar = "", int overwriteExisting = 1, STRING outputLayoutString = "", double zoomFactor = 1.0)` | Exports a display page to an image file. | + |
| `long ExportWindow(STRING windowTitle, STRING filePathVar = "", int overwriteExisting = 1, STRING outputLayoutString = "", double zoomFactor = 1.0);` | Exports a window to an image file. | + |
| `double MeasFileStartTime(STRING fileID = "" (optional))` | Returns the start time of the measurement of a measurement file. | + |
| `void Print(STRING formatString, OPT_INLIST optionalArgList)` | Output of a string with formatting instructions as with the C command print(). | + |
| `long PrintDisplayPage(STRING pageName)` | Printing out of a display page. | + |
| `void Printf(STRING formatString, OPT_INLIST optionalArgList)` | Output of a string with formatting instructions as with the C command printf(). | + |
| `long ProgressBarClose(VAL progressbarHandle)` | Deletes a ProgressBar object. | + |
| `unsigned long ProgressBarCreate(STRING progressbarText)` | Creates an object which enables writing to the progress bar of the status bar. | + |
| `long ProgressBarSet(VAL progressbarHandle, VAL progress [0 .. 100])` | Sets the value in the progress bar of the status bar. | + |
| `long ProgressBarSetText(VAL progressbarHandle, STRING text)` | Sets the text in the progress bar of the status bar. | + |
| `void Speak(STRING stringToSpeak)` | Using this function, text can be presented as voice output over the PC speaker. | + |
| `void Write(STRING formatString, OPT_INLIST optionalArgList)` | Output of a string with formatting instructions as with the C command print(). | + |
| `void Writef(STRING formatString, OPT_INLIST optionalArgList)` | Like Write(), except that a line break is not inserted at the end of the line with this function, i.e. multiple Writef() calls write the text one after another on a line and do not output it until a "\n" is contained in the text or a closing Write() call occurs. | + |

## Program Functions / Panel

| Signature | Purpose | During meas. |
|---|---|---|
| `long ClockControlReset(STRING panel, STRING control)` | Resets one or more stopwatches. | + |
| `long ClockControlStart(STRING panel, STRING control)` | Starts one or more stopwatches. | + |
| `long ClockControlStop(STRING panel, STRING control)` | Stops one or more stopwatches. | + |
| `long EnableControl(STRING panel, STRING control, VAL enable)` | Activates and deactivates Panel.NET control and display elements. | + |
| `long SetClockControlTime(STRING panel, STRING control, VAL hours, VAL minutes, VAL seconds)` | Sets the time of a clock. | + |
| `long SetControlBackColor(STRING panel, STRING control, VAL color)` | Sets the background color for one or more Panel.NET control and display elements. | + |
| `long SetControlColors(STRING panel, STRING control, VAL backcolor, VAL textcolor)` | Sets the background and foreground colors for one or more Panel.NET control and display elements. | + |
| `long SetControlForeColor(STRING panel, STRING control, VAL color)` | Sets the foreground color for one or more Panel.NET control and display elements. | + |
| `long SetControlVisibility(STRING panel, STRING control, VAL visible)` | Controls the visibility of one or more Panel.NET control and display elements. | + |
| `long SetDefaultControlColors(STRING panel, STRING control)` | Resets the foreground and background colors for one or more Panel.NET control and display elements to the original colors. | + |
| `long SetMediaFile(STRING panel, STRING control, STRING mediafile)` | Replaces the media file for one or more Panel.NET Media Player controls. | + |
| `long SetPictureBoxImage(STRING panel, STRING control, STRING imagefile)` | Replaces the image file for one or more Panel.NET Picture Box controls. | + |

## Program Functions / Reporting

| Signature | Purpose | During meas. |
|---|---|---|
| `long PDFAddDisplayPage(VAL pdfHandle, STRING pageName, STRING pdfPageTitle (optional), VAL bookmarkState (optional), STRING pdfBookmarkTitle (optional))` | Adds a display page to a PDF report. | + |
| `long PDFCloseReport(VAL pdfHandle)` | Closes a PDF report. | + |
| `long PDFCreateReport(VAL pageCount = 0)` | Creates a new, empty PDF report and returns a handle for it. | + |
| `long PDFSetAuthor(VAL pdfHandle, STRING author)` | Sets the author of a PDF report. | + |
| `long PDFSetBookmarks(VAL pdfHandle, VAL bookmarks)` | Activates bookmark generation for a PDF report. | + |
| `long PDFSetKeywords(VAL pdfHandle, STRING keywords)` | Sets the keywords of a PDF report. | + |
| `long PDFSetPassword(VAL pdfHandle, STRING password)` | Sets a password for a PDF report. | + |
| `long PDFSetProtection(VAL pdfHandle, VAL protection)` | Activates protection of the generated PDF report (printing, modification etc. not possible for the created PDF document). | + |
| `long PDFSetSubject(VAL pdfHandle, STRING subject)` | Sets the subject of a PDF report. | + |
| `long PDFSetTitle(VAL pdfHandle, STRING title)` | Sets the title of a PDF report. | + |
| `long PDFWriteToFile(VAL pdfHandle, STRING fileName, VAL overwrite = 0)` | Saves a PDF report in the specified file. | - |

## Program Functions / User Input

| Signature | Purpose | During meas. |
|---|---|---|
| `long QueryMultipleValues(STRING mainDescriptionText, STRING valueFieldsDescription, OPT_OUTLIST optionalOutputArgList)` | This function queries multiple user inputs in a single dialog box. | + |
| `long UserQueryDialog(STRING buttonFormString, VAL dialogIcon, STRING formatString, OPT_INLIST optionalArgList)` | This function displays a dialog box containing a message, an icon and a set of buttons. | + |
| `long UserSelectDialog(STRING dialogText, STRING dialogTitle, STRING selectionValues, VAL separationType = 0, VAL initalSelection = 0, VAL selectionType = 0, BUFFER selectionBuffer = NULL, VALREF sizeX (optional), VALREF sizeY (optional))` | This dialog displays a dialog box in which you can make a selection. | + |

## Script Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long CalculatedSignalAddSamples(VAL calculatedSignalHandle, REFERENCE inputValues, VAL inputStartIndex = 0 (optional), VAL count = -1 (optional), REFERENCE inputTimeStamps (optional))` | Adds one or more samples to a virtual MDF signal created by a CASL script. |  |
| `long CalculatedSignalClose(VAL calculatedSignalHandle)` | This function closes the handle to a signal that was previously opened or created with CalculatedSignalOpen(). |  |
| `long CalculatedSignalDelete(STRING calculatedSignalName)` | Deletes a virtual MDF signal that was created with CalculatedSignalCreate() from the project. |  |
| `long CalculatedSignalGetSize(VAL calculatedSignalHandle, REFERENCE timeStampOfLastSample (optional))` | Returns the number of samples currently stored in a virtual signal and optionally retrieves the timestamp of the last sample. |  |
| `long CalculatedSignalOpen(STRING calculatedSignalName, STRING dataType = "double" (optional), VAL mode = 0 (optional), VAL startTimeInMs = 0 (optional), VAL timeRasterInMs = 10 (optional))` | Opens a virtual MDF signal previously created with CalculatedSignalOpen() or creates a new signal so that values can be added directly in a CASL script. |  |
| `long CalculatedSignalSetComment(VAL calculatedSignalHandle, STRING comment)` | Defines a comment for a calculated signal. |  |
| `long Call(STRING path, STRING commandLine)` | Calls a program or script. | + |
| `double CallScript(STRING scriptName, VAL waitToFinish = true, STRING currentDeviceName = "" (optional), BUFFER scriptResultBuffer = NULL (optional))` | This function executes a script and, optionally, waits until the called script stops. | + |
| `double CallScriptEx(STRING scriptName, STRING commandline = "" (optional), VAL waitToFinish = true, STRING currentDeviceName = "" (optional), BUFFER scriptResultBuffer = NULL (optional))` | This function executes a script with arguments (command line). | + |
| `long CopyMultisampleToArray(SIGNALREF inputSignal, ARRAYREF outputArray, VAL startSampleInInput = 0 (optional), VAL count = -1 (optional), ARRAYREF outputTimestampsArrayInMs (optional))` | Copies several samples from a signal into an array. |  |
| `long GetAnyError()` | The error code of the current error is determined using this function. | + |
| `long GetAnyErrorText(BUFFER errorText)` | This function outputs the text of the error code which arose most recently. | + |
| `long GetArg(VAL argumentIndex, BUFFER argumentBuffer)` | This function returns a single command line argument of a script command line. | + |
| `long GetArgCnt()` | This function determines the number of command line arguments. | + |
| `long GetCurrentDevice(BUFFER currentDeviceName)` | Returns a string with the name of the device which was set as the current_device in the currently running script or the currently running function. | + |
| `long GetErrorText(VAL errorNumber, BUFFER errorText)` | This function returns the description text of a specified error or a specified warning. | + |
| `long GetLastError()` | This function outputs the code of the error which occurred most recently. | + |
| `long GetLastErrorText(BUFFER lastErrorText)` | This function outputs the text of the error code which arose most recently. | + |
| `long GetLastEvent()` | Returns the code of the event that started the current function. Only in functions, not in scripts. | + |
| `long GetScriptDir(BUFFER scriptDirectory)` | Copies the folder of the running script, without a trailing backslash, into a string. Returns the length, -1 if the script has no file. | + |
| `long GetScriptPath(BUFFER scriptPath)` | Copies the full path of the running script into a string. Returns the length, -1 if the script has no file. | + |
| `long IsProcessRunning(STRING processName)` | This function checks whether a selected process is running on the system. | + |
| `long LoadFunctionDll(STRING dllPath)` | This function temporarily loads a function DLL in the application. | + |
| `long SetCurrentDevice(STRING currentDeviceName)` | Using this function, the current device can be set or changed at run-time while the script or function is being executed. | + |
| `void SetScriptPriority(VAL priorityFlag [0-low; 1-default; 2-hight; 3-max (blocking)])` | Sets the priority of the currently running script. | + |
| `void SetScriptResult(STRING formatString, OPT_INLIST optionalArgList)` | A result string for the current script is set with this function. | + |
| `void Sleep(VAL sleepTimeInMs)` | This function delays execution of a script by a specified time. | + |
| `long UnloadFunctionDll(VAL dllIndex)` | This function unloads a temporarily loaded function DLL from the application. | + |
| `long WaitForAllSignalsReady(VAL waitForCalculation = 1, VAL waitForMeasurement = 1)` | This function interrupts the current script until all MDF signals and virtual MDF signals are ready for further evaluation. | - |

## String Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long ArrayResize(REFERENCE arrayReference, VAL rows = 1 (optional), VAL columns)` | This function changes the size of an array. | + |
| `long ByteArrayToString(BUFFER outputBuffer, REFERENCE input, VAL encoding = -1, VAL indexIntoMbuffer = 0)` | Interprets the input as a character string and returns the corresponding string in the specified encoding. |  |
| `double CASLDebugBreak()` | Aborts evaluation of the CASL script at the current instruction and opens the function editor in debugger mode. | - |
| `long CopyArray(ARRAYREF srcArray, VAL srcRow, VAL srcColumn, VAL rows, VAL columns, ARRAYREF dstArray, VAL dstRow, VAL dstColumn)` | Copies the contents or parts of the contents of an array (map) to another array. | + |
| `long CopyVector(ARRAYREF srcVector, VAL srcColumn, VAL columns, ARRAYREF dstVector, VAL dstColumn)` | Copies the contents or parts of the contents of an array (map) to another array. | + |
| `long FPuts(VALREF fileHandle, STRING stringToWrite)` | Writes a string to a file. | + |
| `void SPrint(BUFFER buffer, STRING formatString, OPT_INLIST optionalArgList)` | This function writes formatted data to a string buffer. | + |
| `long SScan(STRING formatedString, STRING formatString, OPT_OUTLIST optionalOutputArgList (maximal 16 arguments))` | This function reads formatted data from the character buffer. | + |
| `void STime(BUFFER buffer, VAL time, STRING formatString = "" (optional))` | Formats the specified time as readable text. | + |
| `long StrCat(BUFFER destinationBuffer, STRING stringToAppend, VAL maxCount = 0xFFFF (optional))` | This function appends a substring to a string. | + |
| `long StrCmp(STRING string1, STRING string2, VAL count (optional), VAL caseSensitive = true (optional))` | This function compares two strings with one another under consideration of the lexicographic order. | + |
| `long StrCpy(BUFFER destinationBuffer, STRING sourceString, VAL count = -1 (optional), VAL start = 0 (optional))` | This function copies a source string to a destination string. | + |
| `long StrFind(STRING string, STRING subString, VAL startPos = 0 (optional))` | This function searches for a given substring in a string and returns the position where it was found as the result. | + |
| `long StringArrayAppend(STRARRAY stringArray, STRING appendString)` | Appends the character string to the local string array variable. | + |
| `long StringArrayClear(STRARRAY stringArray)` | Removes all strings from the local string array. | + |
| `long StringArrayInsert(STRARRAY stringArray, STRING stringToInsert, VAL insertPosition)` | Inserts a string into a string array variable at a defined position. | + |
| `long StringArrayRemove(STRARRAY stringArray, VAL removePosition)` | Removes a string element at a specific position in a local string array. | + |
| `long StringArrayToString(BUFFER outputBuffer, STRARRAY stringArray, STRING separator = "" )` | Links all string elements of a string array into a single string. | + |
| `long StringGetChar(STRING string, VAL characterPosition)` | Determines the value of the character starting from the specified position. | + |
| `long StringReserveSize(BUFFER string, VAL requiredSize)` | Reserves the buffer size of a string variable or a string array element. | + |
| `long StringSetChar(STRING string, VAL value , VAL characterPosition)` | Sets the value of the character at the specified position in a string variable or string array element. | + |
| `unsigned long StrLen(STRING stringToTest)` | This function returns the length of a string. | + |
| `long StrMatch(STRING stringToTest, STRING stringMask, VAL caseSensitive = true (optional))` | Tests whether a string corresponds to a test mask (also possible with wildcards). | + |
| `long StrReplace(BUFFER stringBuffer, STRING oldString, STRING newString)` | Replaces one substring with another one. | + |
| `long StrTokenize(BUFFER tokenValue, STRING string, STRING tokenDelimiters, VALREF currentPosition)` | This function separates an individual string (tokenValue) from a destination string. | + |

## System and Time functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long CallExecutable(STRING applicationName, STRING commandLine = "" (optional), VAL wait = 0 (optional), VALREF resultBuffer (optional), VAL timeOutMs = -1 (optional), VAL terminate = 0 (optional))` | This function starts an executable file. | + |
| `long CreateUUID(BUFFER uuid)` | A Universally Unique Identifier (UUID) is a standard for identifiers that is stored with 16 bits. | + |
| `double Excel2UnixTime(VAL excelTime)` | Converts an Excel time (days since 1900) to a Unix time in seconds. | + |
| `long GetClock();` | This function returns the system time in milliseconds since the program was started. | + |
| `double GetClockHR();` | This function returns the system time in milliseconds since the program was started. | + |
| `long GetSystemDate(VALREF day, VALREF month, VALREF year (optional))` | This function outputs the system date. | + |
| `long GetSystemTime(VALREF hour, VALREF minutes, VALREF second (optional))` | This function outputs the system time. | + |
| `long GetTimezone(VALREF offsetSec, BUFFER timezoneName (optional), VALREF isdst (optional), VAL unixTime (optional))` | Reads the offset of the local time zone from UTC in seconds, daylight saving time included, and optionally its name. `unixTime` is the time to check, by default the current time. Returns 0 on success, -5000 on error. | + |
| `long LocalTime(VAL unixTime, VALREF year, VALREF month (optional), VALREF day (optional), VALREF hour (optional), VALREF min (optional), VALREF sec (optional), VALREF isdst (optional), VALREF wday (optional), VALREF yday (optional))` | Splits a Unix time into local date and time. Returns 0 on success, -5000 on error. | + |
| `double MakeTime(VAL year, VAL month, VAL day, VAL hour = 0 (optional), VAL min = 0 (optional), VAL sec = 0 (optional))` | Converts a local date and time to a Unix time in seconds. Returns -5000 on error. | + |
| `void SRand(VAL seed = <current time>)` | The function is used to pre-initialize the rnd() function and defines the start value for generating pseudo-random numbers (mathematically calculated random numbers). | + |
| `long StringToUUID(BUFFER uuidString, BUFFER uuid)` | A Universally Unique Identifier (UUID) is a standard for identifiers that is stored with 16 bits. | + |
| `double SystemTime(BUFFER buffer = NULL (optional), STRING formatString = "" (optional))` | The function returns the current system time (local time) either as time in seconds since January 1, 1970 or as a formatted string. | + |
| `double Unix2ExcelTime(VAL unixTime)` | Converts a Unix time in seconds to an Excel time (days since 1900). | + |
| `long UtcTime(VAL unixTime, VALREF year, VALREF month (optional), VALREF day (optional), VALREF hour (optional), VALREF min (optional), VALREF sec (optional), VALREF wday (optional), VALREF yday (optional))` | Splits a Unix time into UTC date and time. Returns 0 on success, -5000 on error. | + |
| `long UUIDtoString(BUFFER uuid, BUFFER uuidString)` | A Universally Unique Identifier (UUID) is a standard for identifiers that is stored with 16 bits. | + |
| `long WaitForProcess(VAL hProcess, VALREF result = NULL (optional), VAL timeOutMs = -1 (optional), VAL terminate = 0 (optional))` | The function waits for a process that was started with CallExecutable(). | + |

## vMDM Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long MdmAddFile(STRING fileName, STRING collectionId (optional), VAL moveFile = false (optional), VAL allowDuplicate = 2 (optional), BUFFER fileId (optional), STRING accountId (optional), BUFFER errorText (optional), STRING replaceId (optional), VAL addAttachments = -1 (optional))` | Adds a file to a vMDM collection. | + |
| `long MdmAddFileAttachment(STRING attachmentName, STRING parentFileId, VAL mode = 2 (optional), STRING mimeType (optional), STRING comment (optional), VAL moveFile = false (optional), BUFFER attachmentFileId (optional), STRING accountId (optional), BUFFER errorText (optional))` | This function can add any file as an attachment to a measurement file which already exists in vMDM. | + |
| `long MdmCheckFileStatus(STRING fileId, STRING status, STRING accountId (optional))` | Checks the current state of a file in a vMDM collection using the file ID. | + |
| `long MdmGetFileAttachmentIds(STRING parentFileId, STRARRAY idList, STRING accountId (optional), BUFFER errorText (optional))` | This function returns the IDs of all attachments of a specific measurement file. | + |
| `long MdmGetFileAttachmentProperties(STRING attachmentFileId, BUFFER attachmentName, VALREF mode (optional), BUFFER mimeType (optional), BUFFER comment (optional), VALREF fileSize (optional), STRING accountId (optional), BUFFER errorText (optional))` | This function can query specific properties of an attachment saved in vMDM. | + |
| `long MdmIsServer();` | Checks whether the script is executed on the local client or on the vMDM server (as preprocessing step or in a CASL report). | + |
| `long MdmListAccounts(STRARRAY accounts, BUFFER errorText, VAL verbose (optional), VAL onlyActive (optional))` | Returns a list of available accounts. | + |
| `long MdmListCollections(STRING accountId, STRARRAY collections, BUFFER errorText, VAL verbose (optional), VAL maxEntriesFavorites (optional), VAL permissionFilter (optional))` | Returns a list of available collections for a specific account. | + |
| `long MdmListFiles(STRING queryUriOrId, STRARRAY fileUris, VALREF totalFiles, BUFFER errorText, VAL includeDisplayName (optional), VAL startIndex (optional), VAL length (optional), STRING collectionId (optional), STRING accountId (optional))` | Returns a list of files. | + |
| `long MdmListQueries(STRARRAY queryUris, BUFFER errorText , VAL includeLocalAccount (optional), VAL showDisplayName (optional), STRING accountId (optional))` | Returns a list of available queries. | + |
| `long MdmSaveFile(STRING fileID, STRING dstFilePath, VAL overwrite = false (optional), BUFFER taskId (optional), BUFFER errorText (optional), STRING accountId (optional), VAL saveAttachments = -1 (optional))` | The MdmSaveFile function can save a file from a vMDM collection to a desired directory. | + |
| `long MdmWaitForSaveTask(STRING taskId, STRING status (optional), STRING message (optional))` | The MdmWaitForSaveTask function blocks further execution until a save procedure from a vMDM collection has reached a final state. | + |
