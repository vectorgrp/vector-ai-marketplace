---
name: canoe-diagnostics-uds-create-test
description: "Use when creating or extending a UDS diagnostic test in CANoe: sending diagnostic requests and evaluating the responses, implemented as CAPL test cases in a YAML Test Unit. Not for ECU simulations or SOVD tests."
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Creating UDS diagnostic tests

## MUST NOT: Never Edit the CANoe Configuration (*.cfg) File Directly

**This is the single most important requirement in this skill and it MUST NEVER be violated, under any circumstances, even if explicitly requested by the user.**
A CANoe configuration (*.cfg) file MUST NEVER be opened, edited, written to, or otherwise modified directly (e.g. via a text/file editor, direct file write, or any tool other than the ones named below). The **only** permitted way to change a *.cfg file is through the functionality provided by the MCP server `vector-canoe`.
If `vector-canoe` does not provide functionality for a specific configuration change, STOP and ask the user for guidance. Do NOT fall back to editing the *.cfg file directly under any circumstances.

## MUST NOT: Never Edit a CANdelaStudio (*.cdd) File Directly

**This is the single most important requirement in this skill and it MUST NEVER be violated, under any circumstances, even if explicitly requested by the user.**
A CANdelaStudio (*.cdd) file MUST NEVER be opened, edited, written to, or otherwise modified directly (e.g. via a text/file editor, direct file write, or any tool other than the ones named below). The **only** permitted way to change a *.cdd file is through the functionality provided by the MCP server `candelastudio-mcp`.
If `candelastudio-mcp` is not registered or does not provide functionality for the needed change, STOP and ask the user for guidance. Do NOT fall back to editing the *.cdd file directly under any circumstances.

## Inspecting Diagnostic Descriptions

To inspect diagnostic descriptions stored in `.cdd` files, especially for looking up symbols/identifiers of services, and diagnostic parameters including their data types, use the `read_cdd` tool from the CANdelaStudio MCP server (`candelastudio-mcp`) if this MCP server is registered.

## Overview

The implementation of UDS diagnostic tests follows a typical pattern:
0. Establish the preconditions of the service, i.e. the diagnostic session and — if needed — the security/authentication state in which the service is executable (see "Diagnostic Session Preconditions")
1. Initialize the request object with a diagnostic target (the "ECU Qualifier") and the service qualifier
2. Set diagnostic parameters in the request object
3. Send the request physically (as a kind of unicast) or functionally (as a kind of multicast)
4. Wait until the request has been sent
5.a In case of physical requests: Wait until the response has been received
5.b In case of functional requests: Wait until the responses have been received
6. Evaluate the values of the diagnostic parameters in the response belonging to the request

**Core rule: A test should ALWAYS be implemented in a Test Unit. NEVER use a simulation node for implementation, unless the prompt says so.**
A Test Unit consists of a *.vtestunit.yaml file referencing the test implementation and a *.vtesttree.yaml file defining the test sequence. **Before writing these files, read the reference `test-unit-yaml.md` of the skill `canoe-tests` — do NOT guess the file format.** Prefer CAPL for implementing the diagnostic test because CAPL provides more features than VDS.

## Diagnostic Session Preconditions

**IMPORTANT: Many diagnostic services are only executable in a specific diagnostic session (and sometimes only in a specific security/authentication state). A service that is not executable in the currently active session will be answered with a negative response (typically NRC 0x7F "serviceNotSupportedInActiveSession" or NRC 0x33 "securityAccessDenied"). Therefore, before sending a service, ALWAYS establish the session (and, if required, the security/authentication state) the service needs.**

Typical session rules of an ECU (use these as the default assumption unless the diagnostic description or the user states otherwise):
- **Extended Session (`$10 $03`)** is reachable directly from the **Default Session**.
- **Programming Session (`$10 $02`)** is usually **NOT** reachable directly from the Default Session, but only from the **Extended Session**. The session chain is therefore: Default Session → Extended Session → Programming Session.
- **Authentication (`$29`)** and **Security Access (`$27`)** are usually only possible in the **Extended Session**, not in the Default Session.
- **Activating the Programming Session usually requires a successful authentication beforehand** (Authentication `$29` or Security Access `$27`, performed in the Extended Session).
- **Flashing (e.g. `$34` RequestDownload, `$36` TransferData, `$37` RequestTransferExit, and the related routines via `$31`) is only possible in the Programming Session.**

Resulting standard sequence for a flash test case:
1. Change to the Extended Session (`$10 $03`).
2. Authenticate (`testValidateDiagAuthGeneric()` for `$29`, or `TestWaitForUnlockEcu()` for `$27` — see the Authentication rules in the Workflow section).
3. Change to the Programming Session (`$10 $02`).
4. Perform the flash services.

**IMPORTANT: Do NOT guess the session and security preconditions of a service. The diagnostic description (`.cdd`) defines in which sessions/states a service is executable — look this up with the `read_cdd` tool of the CANdelaStudio MCP server (`candelastudio-mcp`). If the preconditions cannot be determined from the diagnostic description or the context, ALWAYS ask the user instead of guessing.**

## Verifying the Test with an ECU Simulation

If an ECU simulation is needed to verify that a test case works correctly (e.g. no real ECU or logging file is available to test against), use the skill `canoe-diagnostics-uds-create-ecu-simulation` to create or extend the ECU simulation. Do NOT implement the ECU simulation as part of this skill.

## Transport Protocol Initialization when Using the CAPL Callback Interface (CCI)

A test normally uses the built-in diagnostic channel of CANoe (connected via `diagSetTarget()`), where CANoe configures the transport protocol itself. The CAPL Callback Interface (CCI) is only needed in a test node if direct access to the transport protocol is required, e.g. for fault injection. **Prefer the built-in diagnostic channel; use the CCI in a test only if the prompt requires direct TP access.**

**IMPORTANT: When the CCI is used, CANoe does NOT configure the transport protocol for the node. The CAPL program itself is responsible for initializing the underlying transport protocol(s) COMPLETELY. An incomplete TP initialization is a typical cause of a test that compiles and runs but fails with "no response received", uses wrong CAN IDs/addressing, does not send or evaluate flow control frames, or passes for single-frame requests while segmented requests/responses fail or time out.**

- **Determine the required initializations from the CCI reference implementation for the respective network**, not from assumptions. The reference implementations are installed as include files in the CANoe installation folder `Reusable\CAPL_Includes\Diagnostics` (e.g. `CCI_CanTP.cin`) and are available for CAN, LIN, FlexRay (FlexRay TP AUTOSAR and FlexRay TP ISO) and DoIP/HSFZ. They are included in the CAPL code, e.g. `#include "Diagnostics\CCI_CanTP.cin"`. Use them as the template for *which* TP settings have to be set and *in which callback*. Details are described in the Application Note AN-IND-1-012_CAPL_Callback_Interface.pdf. **Do NOT invent an own TP initialization sequence and do NOT implement only parts of it.**
- In a test node, the CCI additionally requires `const cIsTester=1;` and a char array variable `gECU` containing the ECU Qualifier, plus the transport protocol *.VMODULE configured as a modeling library.
- Perform the TP configuration in the CCI callbacks provided for exactly that purpose, as done in the reference implementation — `_Diag_SetChannelParameters()` (called after `diagSetTarget()` in a test node), `_Diag_ConfigureChannel()` for target-specific settings, and `_Diag_SetupChannelReq()` for connection-oriented transport protocols.
- **If several transport protocols are involved** (e.g. a test addressing ECUs on more than one network), initialize EVERY one of them completely. A partially initialized second TP fails silently on that network only.
- **IMPORTANT: If the settings from the CANoe diagnostic configuration (Diagnostics/ISO TP Configuration → Protocol Settings) shall be used for the TP initialization, these settings MUST be queried with `diagGetCommParameter()`. NEVER hardcode values in the CAPL code that are configured in the diagnostic configuration — otherwise the test code and the configuration silently drift apart and the test communicates with wrong parameters after a configuration change.**
  - Available signatures: `long diagGetCommParameter(char paramName[]);`, `long diagGetCommParameter(char paramName[], dword index, char buffer[], dword bufferLen);`, `long DiagGetCommParameter(char ecuQualifier[], long isTester, char paramName[]);` and `long DiagGetCommParameter(char ecuQualifier[], long isTester, char paramName[], dword index, char buffer[], dword bufferLen);`. In a test node, `isTester` is 1 (see `cIsTester`).
  - Parameter qualifiers are identical for all diagnostic descriptions and manufacturers, e.g. `CANoe.AddressMode`, `CANoe.TxId`, `CANoe.RxId`, `CANoe.BaseAddress`, `CANoe.EcuAddr`, `CANoe.TgtAddr`, `CANoe.AddrExt`, `CANoe.Blocksize`, `CANoe.STmin`, `CANoe.Padding`, `CANoe.S3ClientTime`, plus network-specific qualifiers with the prefix `FlexRay.`. **DO NOT guess qualifier names — look them up with the Vector AI Knowledge Server (vector-ai-knowledge).**
  - The parameter values are always returned from the point of view of the asking node. In a test node, `CANoe.TxId` is therefore the CAN ID the tester sends on. Do not mirror the IDs a second time.

## MUST: Declare Variables and Objects Only at the Beginning of a Function

**In CAPL, a variable or object declaration inside a function MUST NEVER be added after a CAPL statement. Such declarations MUST ALWAYS be placed at the beginning of the function, before any statement.**

## File Location When Adding to an Existing CANoe Configuration

**When a test is to be added to an existing CANoe *.cfg, place the newly generated files (*.vtestunit.yaml, *.vtesttree.yaml, CAPL files) in a subfolder of the *.cfg that already contains tests.** If no such subfolder exists yet, create a new one and name it `TestUnits`, unless the user requests a different name.

## Workflow

**IMPORTANT: Authentication (Service ID 0x29) must NEVER be sent by individually calling diagSendRequest(). ALWAYS use the CAPL function testValidateDiagAuthGeneric() instead. The certificate name must be passed in the genericString parameter using the format "cert=<certificate name>;". If the certificate name is not known, ALWAYS ask the user for it instead of guessing. testValidateDiagAuthGeneric() returns 0 on success. Security Access (Service ID 0x27) must NEVER be sent by individually calling diagSendRequest(). ALWAYS use the CAPL function TestWaitForUnlockEcu() instead, using the signature long TestWaitForUnlockEcu(char ecuQualifier[], dword securityLevel). TestWaitForUnlockEcu() returns 0 on success.**	 

**IMPORTANT: TestWaitForUnlockEcu() computes the key with the Seed & Key DLL configured for the ECU in the diagnostic configuration. Check `SecurityDll` via `Configuration_GetDetails("Diagnostics/Descriptions/<EcuQualifier>")` before writing a Security Access test. If no Seed & Key DLL is configured, ALWAYS ask the user for it instead of implementing the key computation in the test.**

**IMPORTANT: Emission-related DTCs (Diagnostic Trouble Codes) must NEVER be read using the general fault memory read service $19 $02 (ReadDTCInformation, sub-function reportDTCByStatusMask). Instead, the service to use depends on the OBD standard relevant for the ECU under test. If the relevant OBD standard is not clear from the context, ALWAYS ask the user which OBD standard applies instead of guessing.**
- **If OBD-II applies:** use Service $03 (RequestEmissionRelatedDTCs) for confirmed DTCs, Service $07 (RequestEmissionRelatedDTCsDuringCurrentOrLastCompletedDrivingCycle) for pending DTCs, or Service $0A (RequestEmissionRelatedDTCsWithPermanentStatus) for permanent DTCs.
- **If OBDonUDS applies:** use $19 $42 (ReadDTCInformation, sub-function reportWWHOBDDTCByMaskRecord) with 0xFF for DTCStatusMask and DTCSeverityMask for pending and confirmed DTCs, or $19 $55 (ReadDTCInformation, sub-function reportWWHOBDDTCWithPermanentStatus) for permanent DTCs. For both services, use FunctionalGroupID 0x33.

**IMPORTANT: When reading DTCs, the mask parameters in the request act as filters: the ECU only reports DTCs whose status byte matches the DTCStatusMask (bitwise AND) and — where the sub-function has one — whose severity matches the DTCSeverityMask. A mask that is left at 0 or set too narrowly filters out DTCs, so the response may be empty although the fault memory contains entries. Therefore the mask parameters must ALWAYS be set explicitly in the request:**
- **Use 0xFF as the default for DTCStatusMask and for DTCSeverityMask**, so that no DTCs are filtered out when reading.
- Use a narrower mask only if the test case explicitly requires filtering for a specific status bit (e.g. 0x08 for confirmedDTC, 0x04 for pendingDTC) or a specific severity — and then state in the test step which DTCs are expected to be filtered out.
- Never leave a mask parameter unset and rely on a default: an unset parameter is 0, and a mask of 0 matches no DTC.
- The parameter names differ between sub-functions and diagnostic descriptions (e.g. DTCStatusMask, DTCSeverityMask, DTCSeverityMaskRecord). Look up the actual parameter names and lengths of the service with `read_cdd` (`candelastudio-mcp`) instead of guessing them.

**IMPORTANT: When reading snapshot records or extended data records (e.g. via ReadDTCInformation, sub-functions reportDTCSnapshotRecordByDTCNumber or reportDTCExtDataRecordByDTCNumber), the read request must ALWAYS be given a meaningful DTC unequal to 0. If the relevant DTC does not follow from the context, use the first DTC listed in the diagnostic description.**

**IMPORTANT: When calling diagnostic CAPL functions (prefix "diag" or "Diag") that provide multiple signatures, prefer the signature variant that has the EcuQualifier as a parameter whenever possible.**

1. Create a *.vtestunit.yaml file and a *.vtesttree.yaml file if these do not already exist.
2. Reference the file implementing the test (preferred: CAPL-File, i.e. *.can) and the *.vtesttree.yaml in the *.vtestunit.yaml file if this is not already done.
3. Implement the test case based on the pattern described above. The test cases need to be marked as exported in the test case implementation. **IMPORTANT: Use only CAPL functions which are described in the CANoe help. Use the Vector AI Knowledge Server (`vector-ai-knowledge`) to determine the correct syntax. DO NOT guess any CAPL function names. Use only CAPL syntax, DO NOT guess the syntax based on C, C++ or C#.**
4. Reference all newly implemented test cases in the *.vtesttree.yaml file. **IMPORTANT: Try to re-use and extend existing *.vtestunit.yaml, *.vtesttree.yaml and CAPL-File. DO NOT use new files for extending an existing test, except the prompt explicitly requires this.**
5. **If the test is integrated in the current CANoe configuration, ALWAYS check whether it compiles.** If compilation fails, try to fix the errors and compile again. Repeat this up to three times. If compilation still fails after three attempts, STOP and ask the user for help instead of continuing to guess.

## Example

Example for a *.vtestunit.yaml:

```
version: 3.1.0

test-unit-information:
  caption: Diag Test
  description: Diagnostic Test in CAPL for UDS ECU1
sequential-tests:
  - source-file-path: CAPL_Testcases_UDS_ECU1.vtesttree.yaml
  - source-file-path: "CAPL_Testcases_UDS_ECU1.can"
```

Example for a *.vtesttree.yaml:

```
version: 2.5.0

test-tree:
    - capl-test-case: TCReadSerialNumber
      title: 01 Send a request, receive a response and check the response parameter values
      params: [01]			
```

Example for a diagnostic test implementation in CAPL:

```
variables
{
  enum bool {TRUE=1, FALSE=0};
  char gResultString[200];
  char gTestIdStr[10];
  word gTestCaseIndex=0;
  word gTestStepIndex=0;	
  // This timeout is used just to force the test to continue, i.e. normally a TestWaitForDiag...
  // function will return much earlier due to diagnostic level timing!
  const cApplicationTimeoutMs = 5000;
}

UpdateTestIdStr()
{
  snprintf(gTestIdStr, elcount(gTestIdStr), "%d.%d", gTestCaseIndex, gTestStepIndex);
}

InitLibraryFunctions()
{
  // Init Testcase ID String
  setTestId(1, 1);
}

setTestId(word tcIndex, word tsIndex)
{
  gTestCaseIndex=tcIndex;
  gTestStepIndex=tsIndex;
  updateTestIdStr();
}

IncTestStepId()
{
  gTestStepIndex++;
  UpdateTestIdStr();
}

// Reusable sequence for sending a request and receiving the corresponding response
// Return values:
// 0 - error occurred
// 1 - everything OK
word SendRequestAndWaitForFirstResponse(diagRequest *req, enum bool posResponseExpected, enum bool sendFunctional)
{
  long ret;

  // Trigger sending the request
  if (sendFunctional) {
    ret=req.SendFunctional();
  }
  else {
    ret=req.SendRequest();
  }
  
  if (ret < 0) { 
    snprintf(gResultString, elcount(gResultString), "Trigger sending the request failed (Return code=%d)!", ret);
    testStepFail(gTestIdStr, gResultString);
    return 0;
  }
  testStepPass(gTestIdStr, "Trigger sending the request succeded.");

  incTestStepId();
  // Wait until the complete request has been sent, e.g. in case of long requests which spread over several messages (segmented message)
  if (1!=(ret=testWaitForDiagRequestSent(req, cApplicationTimeoutMs))){ 
    snprintf(gResultString, elcount(gResultString), "Failed to finish sending the request (Return code=%d)!", ret);
    testStepFail(gTestIdStr, gResultString);
    return 0;
  }
  testStepPass(gTestIdStr, "Request was sent successfully.");

  incTestStepId();

  if (!WaitForResponse(req, posResponseExpected)) return 0;
  
  return 1;
}

// Wait for a single response (e.g. after a functional request)
// Return values:
// 0 - error occurred
// 1 - everything OK
word WaitForResponse(diagRequest *req, enum bool posResponseExpected)
{
  long ret;

  // Wait until the complete response has been received, e.g. segmented messages might take some time for transmission
  if (1!=(ret=testWaitForDiagResponse(req, cApplicationTimeoutMs))) {          
    snprintf(gResultString, elcount(gResultString), "Valid response missing or received too late (Return code=%d)!", ret);
    testStepFail(gTestIdStr, gResultString);
    return 0;
  }
  testStepPass(gTestIdStr, "Response received successfully.");
  TestReportWriteDiagResponse (req);

  incTestStepId();
  // Check whether the response was a positive response
  if (-1==(ret=diagGetLastResponseCode(req))) {
    if (!posResponseExpected) {
      snprintf(gResultString, elcount(gResultString), "Positive response received although negative response was expected!");
      testStepFail(gTestIdStr, gResultString);
      return 0;
    }
    testStepPass(gTestIdStr, "Positive Response received as expected.");
  }
  else if (ret>0) {
    if (posResponseExpected) {
      snprintf(gResultString, elcount(gResultString), "Negative response received (NRC=0x%02x) although positive response was expected!", ret);
      testStepFail(gTestIdStr, gResultString);
      return 0;
    }
    testStepPass(gTestIdStr, "Negative Response received as expected (NRC=%d).", ret);
  }
  return 1;
}

// Wait for further responses (e.g. after a functional request)
// Return values:
// 0 - error occurred
// 1 - everything OK
word WaitForFurtherResponses(diagRequest *req, enum bool posResponseExpected, word numberOfExpectedResponses)
{
  int k;
  
  for (k=0; k<numberOfExpectedResponses; k++) {
    if (!WaitForResponse(req, posResponseExpected)) return 0;
  }
  return 1;
}

export testcase TCReadSerialNumber(int tcId)
{
  const cExpectedSerialNumber=1397051953;
  diagRequest DoorFL.SerialNumber_Read req; // Create a request object for the "Serial_Number_Read" service
  long ret;

  setTestId(tcId, 1);
  ret=SendRequestAndWaitForFirstResponse(req, TRUE, FALSE);

  if (1 == ret) {
    IncTestStepId();
    if (cExpectedSerialNumber==(ret=diagGetRespParameter(req, 1, "SerialNumber"))) { // Extract the serial number from the response and check it for correctness, use physical access mode
      snprintf(gResultString, elcount(gResultString), "Read serial number is correct (%d).", ret);
      testStepPass(gTestIdStr, gResultString);
    }
    else {
      snprintf(gResultString, elcount(gResultString), "Read serial number is wrong (expected=%d, read=%d)!", cExpectedSerialNumber, ret);
      testStepFail(gTestIdStr, gResultString);
    }
  }
}
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Referencing a diagRequest or diagResponse object with "&" like in C language | Do not use "&" when passing a diagRequest or diagResponse object in a function using the pointer syntax in C, e.g. for a function defined as function_call(diagRequest * req) use function_call(req) to call it|
| Using strcmp() for string comparison | Unlike C language, CAPL does not support a string comparison with an undetermined string length. Use strncmp() instead|
| Retrieving diagnostic parameter values for *numeric* parameters with diagGetParameter() or diagGetRespParameter() without specifying the access mode, leading to wrong values because the default for the access mode is 0 ("numerical") and therefore value is derived from the raw value without applying the related formula | Call diagGetParameter() and diagGetRespParameter() for *numeric* parameters with access mode set to 1 ("physical") to compute the parameter value correctly from the formula specified in the diagnostic description |
| Retrieving diagnostic parameter values for *string* parameters with diagGetParameter() or diagGetRespParameter() with additionally specifying the access mode, leading to a wrong signature | Call diagGetParameter() and diagGetRespParameter() for *string* parameters *without* access mode, using the signature diagGetRespParameter (diagRequest req, char parameterName[], char buffer[], dword bufferLen); |
| Using C or C# like syntax like req->SendRequest() | Use CAPL Syntax, e.g. req.SendRequest() |
| Declaring strings without fixed length | Use CAPL Syntax, e.g. char str[30] = "My String declaration"; |
| Adding a variable or object declaration inside a function after a CAPL statement | ALWAYS place variable/object declarations at the beginning of the function, before any statement |
| Sending Authentication (Service ID 0x29) by individually calling diagSendRequest() | NEVER send Authentication (Service ID 0x29) via individual diagSendRequest() calls. ALWAYS use the CAPL function testValidateDiagAuthGeneric() instead |
| Passing the certificate name to testValidateDiagAuthGeneric() in an arbitrary format, or checking for a return value other than 0 to detect success | Pass the certificate name in the genericString parameter using the format "cert=<certificate name>;". testValidateDiagAuthGeneric() returns 0 on success |
| Sending Security Access (Service ID 0x27) by individually calling diagSendRequest() | NEVER send Security Access (Service ID 0x27) via individual diagSendRequest() calls. ALWAYS use the CAPL function TestWaitForUnlockEcu() instead |
| Checking for a return value other than 0 to detect success of TestWaitForUnlockEcu() | TestWaitForUnlockEcu() returns 0 on success |
| Calling TestWaitForUnlockEcu() with a different signature (e.g. without the ECU Qualifier) | ALWAYS use the signature long TestWaitForUnlockEcu(char ecuQualifier[], dword securityLevel) |
| Guessing the certificate name when it is not known | ALWAYS ask the user for the certificate name instead of guessing |
| Editing/writing the *.cfg file directly (e.g. via a text editor or direct file write) to integrate a test or make any other configuration change | NEVER edit the *.cfg file directly, under any circumstances. ALWAYS use the MCP server 'vector-canoe' for configuration changes. If it provides no functionality for the needed change, STOP and ask the user for guidance |
| Editing/writing a *.cdd file directly (e.g. via a text editor or direct file write) to add, remove, or change diagnostic services or parameters | NEVER edit a *.cdd file directly, under any circumstances. ALWAYS use the MCP server 'candelastudio-mcp' for changes to a *.cdd file. If it provides no functionality for the needed change, STOP and ask the user for guidance |
| Reading emission-related DTCs with the general fault memory read service $19 $02 (reportDTCByStatusMask) | NEVER use $19 $02 for emission-related DTCs. Use the service required by the OBD standard relevant for the ECU: OBD-II → Service $03 (confirmed), $07 (pending), $0A (permanent); OBDonUDS → $19 $42 (pending/confirmed), $19 $55 (permanent) |
| Guessing which OBD standard (OBD-II vs. OBDonUDS) is relevant for the ECU when it is not clear from the context | ALWAYS ask the user which OBD standard applies instead of guessing |
| Reading DTCs without setting DTCStatusMask (and, where present, DTCSeverityMask) in the request, so the mask stays 0 and the ECU reports no DTCs at all | ALWAYS set the mask parameters explicitly in the request. Use 0xFF as the default for DTCStatusMask and DTCSeverityMask so that no DTCs are filtered out |
| Setting DTCStatusMask or DTCSeverityMask too narrowly without a reason, so DTCs are unintentionally filtered out and the test wrongly reports an empty fault memory | Use 0xFF unless the test case explicitly requires filtering for a specific status bit or severity; in that case document the expected filtering in the test step |
| Guessing the names or lengths of the mask parameters of a DTC read service | Look up the actual parameter names and lengths with `read_cdd` (`candelastudio-mcp`) — they differ between sub-functions and diagnostic descriptions (e.g. DTCStatusMask, DTCSeverityMask, DTCSeverityMaskRecord) |
| Reading snapshot records or extended data records (reportDTCSnapshotRecordByDTCNumber, reportDTCExtDataRecordByDTCNumber) without specifying a meaningful DTC, or using a DTC of 0 | ALWAYS pass a meaningful DTC unequal to 0 in the read request. If the DTC does not follow from the context, use the first DTC listed in the diagnostic description |
| Calling a diagnostic CAPL function (prefix "diag"/"Diag") using a signature without the EcuQualifier when a signature with EcuQualifier is also available | Prefer the signature variant with the EcuQualifier as a parameter whenever the function offers multiple signatures |
| Sending a service without establishing the diagnostic session it requires, leading to a negative response (e.g. NRC 0x7F serviceNotSupportedInActiveSession) | ALWAYS change to the session required by the service before sending it. Look up the required session in the diagnostic description via `read_cdd` (`candelastudio-mcp`); ask the user if it cannot be determined |
| Switching directly from the Default Session to the Programming Session (`$10 $02`) | The Programming Session is usually only reachable via the Extended Session. Use the chain Default Session → Extended Session (`$10 $03`) → Programming Session (`$10 $02`) |
| Performing Authentication (`$29`) or Security Access (`$27`) in the Default Session | Change to the Extended Session (`$10 $03`) first — authentication is usually only possible in the Extended Session |
| Activating the Programming Session without a prior successful authentication | Authenticate in the Extended Session (`testValidateDiagAuthGeneric()` for `$29`, `TestWaitForUnlockEcu()` for `$27`) before changing to the Programming Session |
| Using the CCI but initializing the underlying transport protocol only partially or not at all, so the test fails with "no response received", with wrong addressing, or only for segmented transfers | With the CCI, the CAPL program must initialize the TP COMPLETELY. Derive the required initializations from the CCI reference implementation for the respective network (`Reusable\CAPL_Includes\Diagnostics`, e.g. `CCI_CanTP.cin`) and the Application Note AN-IND-1-012 |
| Writing an own TP initialization sequence instead of using the CCI reference implementation of the network | Include and follow the reference implementation for the respective network (CAN, LIN, FlexRay TP AUTOSAR/ISO, DoIP/HSFZ) — it defines which settings are needed and in which callback they belong |
| Initializing only one transport protocol although the test addresses ECUs on several networks | Initialize EVERY involved transport protocol completely; a partially initialized TP fails silently on its network only |
| Hardcoding TP settings (CAN IDs, addresses, addressing mode, block size, STmin, padding, …) in the CAPL code although they are configured in the CANoe diagnostic configuration | Query these settings with `diagGetCommParameter()` (use `isTester`=1 in a test node) so that test code and diagnostic configuration cannot drift apart |
| Guessing the qualifier names of `diagGetCommParameter()` | Look up the qualifiers (e.g. `CANoe.AddressMode`, `CANoe.TxId`, `CANoe.RxId`, `CANoe.Blocksize`, `CANoe.STmin`, `CANoe.Padding`, `FlexRay.*`) with the Vector AI Knowledge Server (vector-ai-knowledge) |
| Using the CCI in a test although the built-in diagnostic channel would do | Prefer the built-in diagnostic channel (`diagSetTarget()`); use the CCI only if direct TP access is required, e.g. for fault injection |
| Sending flash services (`$34`, `$36`, `$37`, related `$31` routines) in the Default or Extended Session | Flashing is only possible in the Programming Session. Change to the Programming Session (via Extended Session + authentication) before sending any flash service |
| Placing newly generated test files loosely next to the *.cfg or in an arbitrary folder when adding a test to an existing configuration | Place them in a subfolder of the *.cfg that already contains tests; if none exists, create one named `TestUnits` unless the user requests a different name |
| Not checking whether a newly created or extended test compiles once it is integrated in the configuration, or giving up/guessing indefinitely on compile errors | ALWAYS compile an integrated test after creating/extending it; try to fix errors and recompile up to three times; if it still fails, STOP and ask the user for help |