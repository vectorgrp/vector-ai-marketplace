# CASL built-ins in CANape

The built-ins that CANape offers to users, by help chapter. A built-in that is not listed here is not available to agent scripts in this skill.

- **Signature**: `(optional)` and `= default` mark optional arguments. `<device>.` needs a device or
  measurement-file prefix (`MyDevice.Name(...)`), or `current_device.` for the current device.
- **During meas.**: `+` usable while a measurement runs, `-` refused while one runs, `*` with
  restrictions; the help topic of the built-in has the details.
- **Values**: accepted argument values, return values that are easy to misread and built-ins that can
  open a dialog are in `values.md`.

## Calibration

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.AttachParametersetForLoad(STRING fileName, VAL LoadAttachedParameters, VALREF CountSucceeded, VALREF CountFailed, VAL filterType (optional), STRING filter1 (optional), ... )` | Connects to a file and optionally loads its parameters within the script call. | + |
| `void <device>.BeginModify()` | This function controls the block-by-block modification of a device. | + |
| `void <device>.DetachParametersetForLoad()` | This script function is called to terminate a connection to a file established with the Device.AttachParametersetForLoad() script function and to close the associated data model (which can be worked on with the GetParameterErrorStatus() or LoadOneParameter() script function). | + |
| `long <device>.DirectCalibrationMode(VAL enable, VAL download = true (optional))` | This function changes the calibration mode of a device. | + |
| `void <device>.EndModify()` | This function controls the block-by-block modification of a device. | + |
| `long GetParameterAdjustable(SIGNALREF <signal>)` | Returns 1 if the parameter is adjustable, 0 if not, -2 if no calibration method is active. | + |
| `long <device>.GetParameterErrorStatus(VAL Index, BUFFER ParameterName)` | This script function is called once a connection to a file has been established with the Device.AttachParametersetForLoad() script function and within which all parameters of the file were loaded. | + |
| `long <device>.GetParameterPhysValue(STRING variableName, VALREF outputVariable, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the physical value of an object is determined as text via the object name. | + |
| `long <device>.GetParameterRawValue(STRING variableName, VALREF outputVariable, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the raw value of an object is determined as text via the object name. | + |
| `long <device>.GetParameterStringValue(STRING variableName, BUFFER outputStringBuffer, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the string value of an object is determined as text via the object name. | + |
| `long <device>.InitCalibrationRam()` | Initializes the calibration RAM of the device. The device must be online in direct calibration mode. Returns 0 on success, 1 on error. | + |
| `long <device>.LoadOneParameter(VAL Index, BUFFER ParameterName)` | This script function is called once a connection to a file has been established with the Device.AttachParametersetForLoad() script function. | + |
| `long <device>.LoadParameterset(STRING fileName, VAL filterType (optional), STRING filter1 (optional), ... )` | This function loads a parameter set file for the selected device. | + |
| `long <device>.ModifyParameterPhysValue(STRING variableName, VAL variableValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the physical value of an object is changed as text via the object name. | + |
| `long <device>.ModifyParameterRawValue(STRING variableName, VAL variableValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the raw value of an object is changed as text via the object name. | + |
| `long <device>.ModifyParameterStringValue(STRING variableName, STRING stringValue, VAL row=0 (optional), VAL column=0 (optional), VAL flag=0 (optional), REFERENCE modifyAnswer (in/out) (optional))` | Using this function, the string value of an object is changed as text via the object name. | + |
| `long <device>.ReadBlock(VAL address, ARRAYREF buffer, VAL bufferSize)` | This function reads a data block from the device memory. | + |
| `long <device>.ReadByte(VAL address)` | This function reads a single byte from the device memory. | + |
| `long <device>.SaveParameterset(STRING fileName, VAL filterType (optional), STRING filter1 (optional), ... )` | This function saves a parameter set file of the selected device. | + |
| `long <device>.SaveParametersetFromMDF(STRING fileName, STRING measurementFileName, VAL time)` | This function creates a parameter set file containing a calibration signal based on a measurement file (MDF). | + |
| `long SetParameterAdjustable(SIGNALREF <signal>, VAL makeAdjustable)` | Makes a parameter adjustable (`makeAdjustable` 1) or not adjustable (0). Returns 0 on success, -1 on error, -2 if no calibration method is active. | - |
| `long <device>.SetParameterPhysValue(STRING variableName, VAL variableValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the physical value of an object is set as text via the object name. | + |
| `long <device>.SetParameterRawValue(STRING variableName, VAL variableValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the raw value of an object is set as text via the object name. | + |
| `long <device>.SetParameterStringValue(STRING variableName, STRING stringValue, VAL row=0, VAL column=0, VAL flag=0)` | Using this function, the string value of an object is set as text via the object name. | + |
| `long <device>.WriteBlock(VAL address, ARRAYREF buffer, VAL bufferSize)` | This function writes a data block to the device memory. | + |
| `long <device>.WriteByte(VAL address, VAL byteValue)` | This function writes a single byte to the device memory. | + |

## Calibration / Datasets

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.ActivateDataset(STRING DatasetName)` | Activates a dataset. | + |
| `long <device>.CreateDataset(STRING A2lFile, STRING HexFile, STRING DatasetName, STRING postProcFile (optional))` | Creates a dataset. | + |
| `long <device>.DeleteDataset(STRING DatasetName)` | Deletes a dataset to the recycle bin. | + |
| `long <device>.DownloadDatasetIntoFlash(STRING DatasetName, STRING DatasetNameOfNewDataset)` | Flashes the dataset. | + |
| `long <device>.DuplicateDataset(STRING DatasetName, STRING DatasetNameOfNewDataset)` | Duplicates a dataset. | + |
| `long <device>.ResetDatasetToReference(STRING DatasetName)` | Discards the previous changes to the dataset and resets it to the reference state. | + |
| `long <device>.SaveDatasetReferenceFile(STRING DatasetName, STRING FileName)` | Saves the reference state of the dataset to a file. | + |
| `long <device>.StartDatasetManagement(STRING DatasetDirectory)` | Starts dataset management for the device. | + |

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
| `long <device>.Activate()` | Activates a device. | - |
| `long <device>.ActualizeDatabase(VAL updateDatatypesYesNo = 1, VAL updateBitOffsetsYesNo = 1, VAL updateDeletedYesNo = 0, VAL deleteOffsetsYesNo = 0)` | This function updates the database of the specified device with the values of the map file. | - |
| `long <device>.CreateLoggerConfigurationFile()` | This function creates a logger configuration file which describes the current DAQ measurement. | + |
| `long <device>.CreateSnapshot(STRING comment = "" (optional), VAL SetAsBaseline = false (optional))` | With this function, a snapshot is taken for the selected device, i.e. the current state of the calibration parameters of a device at this point in time is added to the calibration history of this device. | + |
| `long <device>.Deactivate()` | This function deactivates a device. | - |
| `long <device>.ExportDatabase(STRING fileName, VAL exportConfigurationOnly = 0 (optional))` | This function exports the database to the specified file. | + |
| `long <device>.FrSendFrame(VAL slotId, VAL cycleCount, VAL channelId, ARRAYREF messageData, VAL messageSize)` | This function is used to send raw data to a device via FlexRay. | + |
| `long <device>.GetApplicationName(BUFFER applicationName)` | Returns the program name, i.e. | + |
| `long <device>.GetCommunicationChannel()` | Returns the channel number over which the driver communicates. | + |
| `long <device>.GetDatabaseName(BUFFER databaseName, VAL index = 0 (optional))` | Returns the name(s) of the database(s) of the device or the name of the measurement file associated with a measurement file identifier. | + |
| `long <device>.GetMemoryImageFileName(BUFFER memoryImageFileName)` | Reads the file name of the memory image of the device. Returns 1 if there is one, 0 if none is configured, -1 on error, -2 if the device does not support memory images. | + |
| `long <device>.GetVariable(VARREF output_reference, VAL variableIndex, VAL databaseIndex = 0)` | The function returns the reference to a variable/signal from the device database or a measurement file. | + |
| `long <device>.GetVariableByName(VARREF output_reference, STRING variableName, VAL databaseIndex = 0)` | The function returns the reference to a variable/signal from the device database or a measurement file. | + |
| `long <device>.GetVariableCount(VAL databaseIndex = 0)` | This function returns the number of variables/signals in a device database or a measurement file. | + |
| `long <device>.ImportDatabase(STRING fileName)` | This function imports the content of the specified database file to the current device database. | + |
| `long <device>.IsActive()` | This function checks whether a device is active or not active. | + |
| `long <device>.IsOnline()` | This function returns the online status of the selected device. | + |
| `long <device>.Offline()` | Puts a device in offline mode (disconnect). | + |
| `long <device>.Online()` | Puts a device in online mode (connect). | + |
| `long <device>.PlausibilityCheck(VAL checkLayouts, VAL checkRanges, VAL checkUniqueNames, VAL checkReferences, VAL checkMinMax, VAL checkBitMasks, VAL checkOverlapping, VAL checkInvalidObjects, VAL checkAlignment = 0 (optional), VAL checkStructures = 0 (optional), VAL checkAddressRanges = 0 (optional), VAL checkASAP2Versoin = 0 (optional))` | No longer supported since CANape 19: the call compiles and fails. Use ASAP2 Studio to check the database. | + |
| `long <device>.ReplaceDatabase(STRING filePath, VAL scheduleForLater = 0 (optional))` | This function swaps the database of a device with another one. | - |
| `long <device>.ReplaceMemoryImageFile(STRING filePath, VAL saveModifiedCache = 1 (optional))` | Replaces the memory image file of the device and reloads the calibration values from it; an empty `filePath` removes the file. With `saveModifiedCache` 1 (default) the current calibration values are first saved to the old file. Returns 0 on success, a negative value on error (-2: file not found). | - |
| `long ReplaceScheduledDatabases(VAL onlyClearScheduledList = 0 (optional))` | The function replaces the device databases that were scheduled in the global queue using previous calls to the internal function ReplaceDatabase with the parameter scheduleForLater set to 1. |  |
| `long <device>.SaveDatabase(VAL saveToFile = 1 (optional))` | This function saves a changed database. | + |
| `long <device>.SendMessage(OPT_INLIST optionalArgumentList (minimal 1 - maximal 65 arguments depending on driver type))` | This function sends raw data to a device. | + |
| `long <device>.SetMapFile(VAL mapFileType, STRING mapFileDirectory, STRING mapFileExtension, STRING mapFileName, STRING secondMapFileName (optional))` | This function assigns a map file to a database. | - |
| `long <device>.StartCalibrationHistory(VAL Attach = false (optional), VAL filterType (optional), STRING filter_1 (optional), OPT_INLIST optionalArgList)` | Using this function, the calibration history is started for the selected device. | + |
| `long <device>.StopCalibrationHistory()` | Using this function, the calibration history is stopped for the selected device. | + |

## Device Functions / Global

| Signature | Purpose | During meas. |
|---|---|---|
| `long CreateDevice(STRING dbFileName, VAL driverType = 0)` | This function creates a new device from a database (A2L and DBC). | - |
| `unsigned long GetDevice(VAL type, VAL index, BUFFER deviceName)` | This function outputs the name of a device using the corresponding search mask. | + |
| `long Offline()` | This function switches all modules offline. | + |
| `long Online()` | This function switches all modules online. | + |
| `long ProcessScheduledDevices(VAL onlyClearScheduledList = 0 (optional))` | Executes the jobs scheduled with `scheduleForLater` 1 in `RemoveDevice()` and `LoadDevice()`. `onlyClearScheduledList` 1 discards them instead. | - |
| `long RemoveDevice(STRING deviceName, VAL reloadConfig = 0 (optional), VAL scheduleForLater = 0 (optional))` | Removes a device from the project. `reloadConfig` 0 also deletes all references to the device from the configuration, 1 keeps the configuration. `scheduleForLater` 1 (only with `reloadConfig` 1) waits for `ProcessScheduledDevices()`. Returns 0 on success. | - |
| `long SaveDevice(STRING projectFile, STRING deviceName)` | Saves the settings of a device to another project file. An existing file is updated; the project file that is open is refused. Returns 0 on success. | - |

## Device Functions / VN8900

| Signature | Purpose | During meas. |
|---|---|---|
| `long GetRTKernelVersion(VAL device, REFERENCE majorVer, REFERENCE minorVer, REFERENCE buildVer, REFERENCE revisionVer)` | Queries the version of the CANape RTKernel used on the specified VN8900 device. | - |
| `long UpdateRTKernel(VAL device, BUFFER resultText = "" (optional))` | Updates the CANape RTKernel on the specified VN8900 device. | - |

## Diagnostic Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long DiagCompareMessage(VAL messageHandle_1, VAL messageHandle_2)` | Checks two messages for agreement. | + |
| `unsigned long DiagDeleteMessage(VAL messageHandle)` | Releases the resources tied up with a message handle. | + |
| `unsigned long DiagGetComplexParameter(VAL messageHandle, STRING serviceParameter, VAL iteration, STRING subParameter)` | Provides access to the physical value of a numerical sub-parameter of an iteration (service parameter). | + |
| `unsigned long DiagGetComplexParameterCount(VAL messageHandle, STRING serviceParameter)` | Returns the number of iterations of a complex service parameter, 0 on error. | + |
| `unsigned long DiagGetComplexParameterName(VAL messageHandle, STRING serviceParameter, VAL iteration, STRING subParameter, BUFFER subParameterValue)` | Returns the name of a sub-parameter in an iteration (complex service parameter). | + |
| `unsigned long DiagGetComplexParameterRawByArray(VAL messageHandle, STRING serviceParameter, VAL iteration, STRING subParameter, ARRAYREF subParameterBytes)` | Returns the raw bytes of a sub-parameter in an iteration (complex service parameter). | + |
| `unsigned long DiagGetComplexParameterString(VAL messageHandle, STRING serviceParameter, VAL iteration, STRING subParameter, BUFFER subParameterValue)` | Returns the symbolic or physical representation of a sub-parameter in an iteration (complex service parameter). | + |
| `unsigned long DiagGetComplexParameterUnit(VAL messageHandle, STRING serviceParameter, VAL iteration, STRING subParameter, BUFFER subParameterValue)` | Returns the physical unit of a sub-parameter in an iteration (complex service parameter). | + |
| `unsigned long DiagGetFunctionalResponse(VAL multipleMessageHandle, STRING ecuIdentification)` | Returns a response message handle to a response of a specified ECU. | + |
| `long DiagGetLastError()` | Returns the error status of the most recently executed diagnostic function. | + |
| `unsigned long DiagGetMessageSize(VAL messageHandle)` | Returns the number of bytes of a message (without header bytes). | + |
| `unsigned long DiagGetMultipleResponse(VAL multipleMessageHandle, VAL index)` | Returns a response message handle which points to a partial message of a multiple response message. | + |
| `unsigned long DiagGetMultipleResponseCount(VAL multipleMessageHandle)` | Returns the number of partial messages from which a multiple response message is composed. | + |
| `unsigned long DiagGetNumberOfObjects()` | Returns the number of objects (request and response messages) to which resources are currently tied. | + |
| `unsigned long DiagGetParameter(VAL messageHandle, STRING serviceParameter, VAL index (optional))` | Provides access to the physical value of a numerical service parameter. | + |
| `unsigned long DiagGetParameterBitSize(VAL messageHandle, STRING serviceParameter)` | Returns the number of bits of a service parameter. | + |
| `unsigned long DiagGetParameterName(VAL messageHandle, STRING serviceParameter, BUFFER nameString, VAL nameStringSize (optional), VAL index (optional))` | Returns the name of the specified service parameter. | + |
| `long DiagGetParameterRaw(VAL messageHandle, STRING serviceParameter, ARRAYREF byteOut, VAL byteOutSize)` | Provides access to the raw bytes of a service parameter. | + |
| `unsigned long DiagGetParameterRawByArray(VAL messageHandle, STRING serviceParameter, ARRAYREF byteOut, VAL byteOutSize (optional))` | Provides access to the raw bytes of a service parameter. | + |
| `unsigned long DiagGetParameterString(VAL messageHandle, STRING serviceParameter, BUFFER valueString, VAL valueStringSize (optional), VAL index (optional), BUFFER serviceParamName (optional), VAL serviceParamNameSize (optional))` | Returns the symbolic representation or interpretation of the specified service parameter. | + |
| `unsigned long DiagGetParameterUnit(VAL messageHandle, STRING serviceParameter, BUFFER unitString, VAL unitStringSize (optional), VAL index (optional), BUFFER serviceParamName (optional), VAL serviceParamNameSize (optional))` | Returns the symbolic representation or interpretation of the physical unit of the specified service parameter. | + |
| `long DiagGetRaw(VAL messageHandle, VAL index)` | Provides access to an individual byte of a message. | + |
| `unsigned long DiagGetTimestamp(VAL messageHandle)` | Returns the hardware time stamp of a request or response message. | + |
| `long DiagIsMultipleResponse(VAL messageHandle)` | Serves to differentiate between single response messages and a multiple response message. | + |
| `long DiagIsNegativeResponse(VAL messageHandle)` | Checks whether a message is a negative response message. | + |
| `long DiagIsPositiveResponse(VAL messageHandle)` | Checks whether a message is a positive response message. | + |
| `long DiagIsResponseReady(VAL messageHandle)` | Checks whether a request previously sent with DiagSendRequestAsync has been processed. | + |
| `long DiagNewRawMessage(VAL byte1, VAL byte2 (optional), ...)` | Generates a message of no more than 263 bytes in length. | + |
| `long DiagNewRawMessageByArray(ARRAYREF inArray, VAL inArraySize (optional))` | Generates a message of any desired length using an array. | + |
| `long DiagSetParameter(VAL messageHandle, STRING serviceParameter, VAL numericValue)` | Sets the physical value of a numeric service parameter. | + |
| `long DiagSetParameterRaw(VAL messageHandle, STRING serviceParameter, VAL byte1, VAL byte2 (optional), ... )` | Enables a service parameter to be set via raw bytes. | + |
| `long DiagSetParameterRawByArray(VAL messageHandle, STRING serviceParameter, ARRAYREF byteIn, VAL byteInSize (optional))` | Enables a service parameter to be set via a byte array. | + |
| `long DiagSetParameterString(VAL messageHandle, STRING serviceParameter, ARRAYREF string)` | Enables an ASCII string to be written or a service parameter to be set in the symbolic representation. | + |
| `long DiagSetParameterSymbolic(VAL messageHandle, STRING serviceParameter, ARRAYREF string)` | Enables an ASCII string to be written or a service parameter to be set in the symbolic representation. | + |
| `void DiagSetVerbose(VAL boolValue, VAL fileHandle (optional))` | Activates diagnostic comment mode in the Write Window. | + |

## Diagnostic Functions / Device Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.DiagExecuteJob(STRING job,  STRING commandline = "" (optional), VAL waitToFinish = false (optional))` | Executes a job defined in the database. | + |
| `long <device>.DiagGenerateKeyEx(ARRAYREF seedArray, VAL seedSize, VAL securityLevel, ARRAYREF keyBuffer, VALREF resultKeySize, STRING dllName (optional), STRING variant (optional))` | Generates a security key by calling an external DLL function. | + |
| `long <device>.DiagGenerateKeyExOpt(ARRAYREF seedArray, VAL seedSize, VAL securityLevel, STRING options, ARRAYREF keyBuffer, VALREF resultKeySize, STRING dllName (optional), STRING variant (optional))` | Generates a security key by calling an external DLL function. | + |
| `long <device>.DiagGetAddressingMode(BUFFER functionalGroupName (optional))` | Returns the current addressing mode of a device with a diagnostic-capable driver. | + |
| `void <device>.DiagGetCddName(BUFFER cdd_name)` | Determines the name of the diagnostic database (*.cdd/*.odx) used as the database for a device with a diagnostic-capable driver. | + |
| `unsigned long <device>.DiagGetCddVariant(BUFFER cddVariant)` | Returns the name of the current diagnostic version used for a device with a diagnostic-capable driver. | + |
| `long <device>.DiagGetCommParameter(STRING paramName)` | Returns the current communication parameters of a device with a diagnostic-capable driver. | + |
| `void <device>.DiagGetDbName(BUFFER cdd_name)` |  |  |
| `unsigned long <device>.DiagGetVariant(BUFFER cddVariant)` |  |  |
| `long <device>.DiagNewRawMessage(VAL byte1, VAL byte2 (optional), ...)` | Generates a message of no more than 263 bytes in length. | + |
| `long <device>.DiagNewRawMessageByArray(ARRAYREF inArray, VAL inArraySize (optional))` | Generates a message of any desired length using an array. | + |
| `unsigned long <device>.DiagNewRequest(STRING service)` | Generates a request message corresponding to the diagnostic service of the CDD qualifier path sent. | + |
| `unsigned long <device>.DiagSendRequest(VAL messageHandle, VAL suppressPosRespFlag = false (optional))` | Sends a message defined with a message handle. | + |
| `unsigned long <device>.DiagSendRequestAsync(VAL messageHandle, VAL suppressPosRespFlag = false (optional))` | Sends a message defined with a message handle. | + |
| `long <device>.DiagSetAddressingMode(VAL addressingMode [0-physical; 1-functional], BUFFER functionalGroupName (optional))` | Sets the addressing mode of a device with a diagnostic-capable driver. | + |
| `long <device>.DiagSetCommParameter(STRING paramName, VAL paramValue, VAL immediateFlag (optional))` | Sets the communication parameters of a device with a diagnostic-capable driver. | + |
| `long <device>.DiagSetCommParameterStr(STRING paramName, STRING paramValue)` | Sets a communication parameter of the device to a string value, see `DiagSetCommParameter()`. Returns 0 on success, -1 if overriding communication parameters is not enabled or on another error. | + |
| `long <device>.DiagSetTesterPresent(VAL isPresent)` | Switches the cyclic Tester Present message of the device on (1) or off (0). | + |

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

## File functions / File Functions (HEX)

| Signature | Purpose | During meas. |
|---|---|---|
| `long HexFileClose(VAL handle)` | Deletes a HexFile object. | + |
| `unsigned long HexFileCreate()` | Creates an object that enables the reading and writing of Intel-Hex and Motorola-S-Record files. | + |
| `long HexFileGetData(VAL handle, VAL address, VAL size, ARRAYREF data, VAL fillChar = 0xFF (optional))` | Returns data from the specified data range. | + |
| `unsigned long HexFileGetRegionCount(VAL handle, VAL segSize (optional))` | This function returns the number of non-contiguous data areas in the HexFile object. | + |
| `unsigned long HexFileGetRegionInfo(VAL handle, VAL segRegion, VALREF address, VAL segSize (optional))` | This function returns the address and length of the specified data area. | + |
| `long HexFileIsTouched(VAL handle, VAL address, VAL size)` | Checks whether a specified memory area is empty or filled with data. | + |
| `long HexFileLoad(VAL handle, STRING fileName, VAL binary = false (optional))` | Loads an Intel-Hex or Motorola-S-Record file into the object created with HexFileCreate. | + |
| `long HexFileSave(VAL handle, STRING fileName)` | Saves the content of the HexFile object in an Intel Hex or Motorola S-Record file. | + |
| `long HexFileSetData(VAL handle, VAL address, VAL size, ARRAYREF data)` | Fills a HexFile object with data. | + |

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
| `long RestoreMeasurementFile(STRING measurementFileIdentifier)` | Saves the restored signal description of anonymous measurement files permanently to the file. | + |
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

## File functions / File Functions (PAR)

| Signature | Purpose | During meas. |
|---|---|---|
| `long CloseParameterFile(STRING parameterFileIdentifier)` | The function closes a parameter set file and removes it from the current project. | + |
| `long OpenParameterFile(STRING parameterFileName, STRING datadescriptionFileName,  VAL readMode, STRING swTrackoption (optional), STRING parameterOption (optional), BUFFER assignedFileIdentifier (optional), STRING wantedFileIdentifier (optional))` | The function opens a parameter set file and adds it to the list of open parameter set files. | + |
| `long SaveParameterFile(STRING parameterFileIdentifier)` | The function saves a parameter set file and writes the changes to the file. | + |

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
| `long <device>.DownloadFile(STRING fileName, VAL groupIdx = -1 (optional))` | This function loads the program and the parameter set from the file and saves it to the selected device. | + |
| `long <device>.FlashParameterset(STRING fileName)` | This function loads a parameter set file into the selected device. | + |
| `long <device>.ImportFlashGroups(STRING fileName)` | This function loads a flash group description from an INI file loaded in the selected device. | + |
| `long <device>.MergeToBinFile(STRING sourceFileBinary, STRING sourceFileParameter, STRING targetFileBinary, VAL stopOnError)` | Copies a parameter set from a parameter file to a binary input file. | - |
| `long <device>.UploadFile(STRING fileName)` | The function loads the program and the parameter set file from the device and saves it to a file. | + |

## Measurement

| Signature | Purpose | During meas. |
|---|---|---|
| `long <device>.ClrResumeMode()` | Deactivates resume mode for a CCP or XCP device. | + |
| `long Comment(STRING formatString, OPT_INLIST optionalArgList)` | This function generates an MDF comment. | + |
| `long GetLastMeasurementFileName(BUFFER fileNameBuffer, STRING recorderName (optional))` | Determines the file name of the most recently successfully saved measurement file of a recorder. | + |
| `long GetMeasurementFileName(BUFFER fileNameBuffer, STRING recorderName (optional))` | Reads the file name to which the next measurement is to be saved from the measurement configuration of the default recorder. | - |
| `long <device>.IsMeasurementRunning()` | This function allows you to find out whether a measurement is currently running for a specific device. |  |
| `long IsMeasurementRunning()` | Returns 1 while the measurement is in the running phase, otherwise 0, also while it starts or stops. | + |
| `long IsMeasurementStarted()` | With IsMeasurementStarted() you can determine whether a measurement is currently running. |  |
| `long IsMeasurementStarting()` | Using IsMeasurementStarting() can be used to determine whether a measurement is currently in the start phase., you can determine whether a measurement is currently in the start phase. |  |
| `long IsMeasurementStopped()` | With IsMeasurementStopped() you can determine whether no measurement is currently running. |  |
| `long IsMeasurementStopping()` | With IsMeasurementStopping() you can determine whether a measurement is currently being stopped: It is in the process of shutting down, but the process is not yet complete. |  |
| `long Restart()` | This function stops the current measurement and restarts it with the current configuration. | + |
| `unsigned long SaveDisplayBuffers(STRING fileName, VAL guiMode = 0 (optional), STRING windowTitle = "" (optional), VAL timeMode = 0 (optional), VAL startTime = 0 (optional), VAL endTime = MAXTIME (optional), VAL mdfVersion = 0 (optional), VAL includeStructures = 0 (optional), VAL includeBusMessages = 0 (optional))` | This function saves the contents of the measurement buffer to the specified file. | - |
| `long SaveTaraResult()` | Saves the result of the last tare calculation. | + |
| `long SetDataReduction(STRING recorderName, VAL reductionFactor, VALREF signal = 0 (optional))` | This function writes the respective xth value of a signal to the MDF file of the respective recorder. | + |
| `long SetMeasurementFileName(STRING fileName, STRING recorderName (optional))` | With this function, the name of the measurement file of the default recorder to be created during the next measurement can be changed. | - |
| `long <device>.SetResumeMode()` | Activates resume mode for a CCP or XCP device. | + |
| `long <device>.Start()` | During the measurement, starts measurement for a suspended device or a device whose measurement was ended beforehand. | + |
| `long Start()` | This function starts a measurement with the current configuration. It returns before the measurement runs: 0 = start requested, 1 = error. | - |
| `long StartOffsetCompensation(VAL startMeasurement = false (optional))` | Performs a tare calculation (correction of the offset value). | + |
| `long <device>.Stop()` | Interrupts and prematurely stops the measurement for a special device during the measurement. | + |
| `long Stop()` | This function stops the current measurement. It returns before the measurement has ended. | + |

## Measurement / Recorders

| Signature | Purpose | During meas. |
|---|---|---|
| `long RecorderGetFileSize(STRING recorderName, VALREF fileSize)` | This function returns the current file size of the selected recorder during a measurement. | + |
| `long RecorderIsPaused(STRING recorderName)` | During a measurement, this function can be used to check whether the respective recorder is started and in pause mode. | + |
| `long RecorderIsStarted(STRING recorderName)` |  | + |
| `long RecorderPause(STRING recorderName, VAL pauseRecorder = 1 (optional))` | During a measurement, a recorder can be switched to pause mode and started again with this function. | + |
| `long RecorderRecord(STRING recorderName, VAL startRecording = 1 (optional))` | Starts or interrupts the recording of a recorder. | + |
| `long RecorderStart(STRING recorderName, VAL startRecording = 1 (optional), VAL silent = 0 (optional))` | During a measurement, this function starts the specified recorder to create a new measurement file. | + |
| `long RecorderStop(STRING recorderName, VAL saveRecording = 1 (optional), VAL silent = 0 (optional))` | During a measurement, this function stops the specified recorder and closes its measurement file. | + |

## Measurement / Triggers

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateTrigger(STRING recorderName = "" (optional))` | This function activates triggering for a specified recorder or all recorders. | + |
| `long DeactivateTrigger(STRING recorderName = "" (optional))` | This function deactivates triggering for a specified recorder or all recorders. | + |
| `long Trigger(STRING recorderName = "" (optional), STRING triggerReason = "" (optional))` | This function fires the trigger during a measurement. | + |

## Network Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateNetwork(STRING networkName)` | Activates the passed network. | + |
| `long DeactivateNetwork(STRING networkName)` | Deactivates the passed network. | + |
| `long IsNetworkActive(STRING networkName)` | Determines the activation state of the passed network. | + |

## Program Functions

| Signature | Purpose | During meas. |
|---|---|---|
| `long CreateLabelListFile(STRING fileName, VAL includeMeaMode = 1 (optional), VAL ignoreEmptyGroups = 1 (optional), VAL busSignalSection = 0 (optional), VAL overwriteExisting = 1 (optional))` | This function creates a label list file with the names of all existing signals in the measurement list. | + |
| `void Exit(VAL returnCode = 0 (optional))` | This function exits the program. | + |
| `void ExitSilently(VAL returnCode = 0 (optional))` | This function exits the program like `Exit()`, without dialogs. | - |
| `long ExportWriteWindow(STRING fileName (optional), VAL exportFlag = 0 (optional), VAL absoluteTime = 0(optional))` | Exports the contents of the Write Window to a file or the clipboard. | + |
| `long GetCanapeProperty(REFERENCE outputVariable, STRING propertyNameString)` | This function returns the requested property value or string. | + |
| `long ResolveMacros(STRING inputString, BUFFER outputString, VAL macroMode = 1 (optional))` | Using this function, macros can be resolved to a string. | + |
| `long SelectLabelListFile(STRING fileName, VAL includeMeaMode = 1 (optional), VAL mode = 1 (optional 1 = activate signals  2 = import signals  3 = delete signals), STRING deviceName = "" (optional))` | This function activates the measurement signal list and sets the measurement mode according to the label list file. | - |
| `long SelfDiagnosticsAnalysis()` | Evaluates the four self-diagnostics measurements. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsDisplays()` | Prepares the fourth self-diagnostics measurement: display windows added. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsFunctions()` | Prepares the second self-diagnostics measurement: functions added. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsGetResultStates(VALREF signals, VALREF functions, VALREF recorders, VALREF displays)` | Reads the rating per self-diagnostics measurement: 0 = info, 1 = minor, 2 = major, 3 = critical. Call it after `SelfDiagnosticsAnalysis()`. | + |
| `long SelfDiagnosticsGetResultValues(VALREF signals, VALREF functions, VALREF recorders, VALREF displays)` | Reads the highest thread load per self-diagnostics measurement. Call it after `SelfDiagnosticsAnalysis()`. | + |
| `long SelfDiagnosticsPrintReport()` | Writes the report of the self-diagnostics. Call it after `SelfDiagnosticsAnalysis()`. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsRecorders()` | Prepares the third self-diagnostics measurement: recorders added. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsSignals()` | Prepares the first self-diagnostics measurement: signals only. Returns 0 on success, a negative value on error. | + |
| `long SelfDiagnosticsStart()` | Starts the self-diagnostics, which compare the load of the measurement threads in four measurements. Afterwards call `SelfDiagnosticsSignals()`, `SelfDiagnosticsFunctions()`, `SelfDiagnosticsRecorders()` and `SelfDiagnosticsDisplays()` in this order and run one measurement after each call. Then call `SelfDiagnosticsAnalysis()`, read the result and end with `SelfDiagnosticsStop()`. Returns 0 on success, a negative value on error (-3: already running, -5: close the open editors first). | - |
| `long SelfDiagnosticsStop()` | Ends the self-diagnostics and switches the functions, recorders and displays on again. | + |
| `long SendMail(STRING subject, STRING text, STRING sendTo, STRING sendCC = "" (optional), STRING sendBCC = "" (optional), STRING attachments = "" (optional), VAL flags = 0)` | Sending of an e-mail using the system-internal e-mail client (MAPI). | + |

## Program Functions / Configurations

| Signature | Purpose | During meas. |
|---|---|---|
| `long ActivateConfiguration(STRING configName, VAL immediate = 1 (optional), VAL silent = 0 (optional), VAL loadSequencial = 1 (optional))` | Activates the existing partial configuration with a specific display name. | - |
| `long AddEmptyPartialConfiguration(STRING configFile, STRING displayName, STRING parentConfig = "" (optional), VAL immediate = 1 (optional))` | Creates a new partial configuration and inserts it into an existing partial configuration. | - |
| `long ApplyConfigurationChanges()` | Executes previous calls of ActivateConfiguration() and DeactivateConfiguration() as bulk operations. | - |
| `long DeactivateConfiguration(STRING configName, VAL immediate = 1 (optional))` | Deactivates the existing partial configuration with a specific display name. | - |
| `long GenerateCanapeKernelConfigContainer(STRING containerPath = "" (optional))` | Creates the configuration of the project for the CANape Kernel and saves it as one container file (*.cnkc). A container of the same name is replaced. Without `containerPath` it is named after the project and saved in the folder "configs" of the project. Returns 0 on success, a negative value on error. | - |
| `long GenerateCanapeKernelConfigs(STRING path = "" (optional))` | This function creates the configuration files (*.json or *.mdfheader) of the current project that are required for the CANape Kernel. |  |
| `long IsConfigurationActive(STRING configName)` | Checks whether the partial configuration with a specific display name is currently being displayed (activated). | - |
| `long LoadConfiguration(STRING configurationFile)` | This function merges a configuration file with the currently loaded configuration. | - |
| `long LoadDevice(STRING projectFile, STRING deviceName, VAL durable = 0 (optional), VAL reloadConfig = 0 (optional), VAL scheduleForLater = 0 (optional))` | Creates a device from a project file in the context of the current project. | - |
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
| `long IsAudioCommentRecording()` | This function determines whether an Audio Comment is recorded during the measurement. |  |
| `long MoveWindow(STRING windowTitle, VAL x, VAL y, VAL width, VAL height)` | This function changes the size and position of the window with the specified window title. | - |
| `void <device>.OpenCDMStudio(VAL filterType = 0 (optional), STRING filters = "", VAL bGlobalFilter = false, VAL bShowDevice = false, STRING internalData = "", OPT_INLIST optionalArgList)` | The function opens vCDMstudio with the parameter set of the specified device. | - |
| `void OpenCDMStudio(VAL filterType = 0 (optional), STRING filters = "" (optional), OPT_INLIST optionalArgList)` | This function opens vCDMstudio without a device. | - |
| `void <device>.OpenCDMStudioDbIndex(VAL databaseIndex = 0, VAL filterType = 0, STRING filters = "", VAL showGlobalfilter = false, VAL showDevice = false, OPT_INLIST optionalArgList)` | The function opens vCDMstudio with the parameter set of the specified device. | - |
| `void <device>.OpenDatabaseEditor()` | This function opens the database of the specified device with the corresponding database editor. | + |
| `long OpenMatlabWindow(STRING windowTitle, STRING modelConfigurationPath, STRING deviceName)` | This function opens a MATLAB Window. | - |
| `long OpenPanelWindow(STRING panelConfigurationPath, STRING windowTitle = "" (optional), STRING pageDisplayName = "" (optional))` | Opens a new Panel Window containing a specified panel configuration file (.xvp). | - |
| `void OpenWriteWindow();` | This function opens the Write Window. | + |
| `long SetDisplayElementProperty(STRING guid, STRING propertyName, STRING propertyValue, VAL updateNow = 1 (optional))` | Sets a property of a display element created with `CreateDisplayElement()`, e.g. "Text", "AppendText", "TextFormat" ("Markup", "Markdown", "RTF"; set it before "Text"), "ImagePath", "Active", "Position", "Size", "BackgroundColor". `propertyValue` is always a string. Returns 0 on success, a negative value on error. | + |
| `long SetDisplayPage(VAL pageNumber)` | Opens the display page with the corresponding number. | + |
| `long SetDisplayPageByName(STRING pageName)` | Opens the display page with the corresponding page title. | + |
| `long SetDisplayPageRelative(VAL pageOffset)` | Jumps ahead or behind by a certain number of display pages. | + |
| `void ShowWindow(STRING windowTitle)` | Using this function, focus can be assigned to a window (window is marked as active). | + |
| `void ShowWindowNumber(VAL windowNumber)` | Using this function, focus can be assigned to a window (window is marked as active). | + |
| `long StartAudioCommentRecording(VAL maxRecordingTimeInSeconds = 0 (optional))` | This function starts the Audio Comment recording. |  |
| `long StopAudioCommentRecording()` | This function stops a running Audio Comment recording. |  |
| `void UpdateCalibrationWindows()` | Update all calibration windows. | + |
| `long UpdateDisplayElements()` | Redraws all display elements in the project. | + |
| `long UpdateHTMLWindows(STRING windowTitle = "" (optional))` | This function refreshes all HTML Windows. | + |
| `long UpdateMatlabWindow(STRING windowTitle, STRING modelConfigurationPath, STRING deviceName)` | This function changes the configuration of the MATLAB Window with the specified window title. | - |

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
| `long ReleaseUnusedCalibrationObjects()` | This function removes all internal calibration objects (calibration cache for device variables) which are not referenced by the current configuration. |  |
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
