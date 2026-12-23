---
name: canoe-diagnostics-uds-create-ecu-simulation
description: "Use when creating or extending a UDS diagnostic ECU simulation in CANoe: a CAPL simulation node that receives diagnostic requests and sends responses. Not for diagnostic tests or SOVD ECU simulations."
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Creating UDS diagnostic simulations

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

Use the shortcut qualifier of a service (e.g. `VIN_Read`) in `on diagRequest <EcuQualifier>.<ShortcutQualifier>`. To simulate the session and security behavior of the ECU, call `read_cdd` with `depths: ["Data", "StateInfo"]`: the state info lists per service in which session/security states it is executable and which state transition it causes.

## Overview

The implementation of an UDS ECU simulation follows a typical pattern:
1. Implement "on diagRequest" handlers for the requests to respond to with a diagnostic target (the "ECU Qualifier") and the service qualifier
2. In each "on diagRequest" handler, do the following:
   1. Create the corresponding diagResponse object
   2. Evaluate diagnostic parameters in the request object, if there are any
   3. Set diagnostic parameters in the response object, typically depending on the received request parameters
   4. Send the response physically

**Core rule: A UDS ECU simulation should ALWAYS be implemented in a simulation node. NEVER use a test unit or test module for UDS ECU implementation.
A UDS ECU simulation MUST be implemented using a CAPL file. NEVER use C# (i.e. VDS) or Python for UDS ECU simulations.**

## MUST: Declare Variables and Objects Only at the Beginning of a Function

**In CAPL, a variable or object declaration inside a function MUST NEVER be added after a CAPL statement. Such declarations MUST ALWAYS be placed at the beginning of the function, before any statement.**

## File Location When Adding to an Existing CANoe Configuration

**When an ECU simulation is to be added to an existing CANoe *.cfg, place the newly generated CAPL file(s) implementing the simulation node in a subfolder of the *.cfg that already contains simulation node CAPL files.** If no such subfolder exists yet, create a new one and name it `Nodes`, unless the user requests a different name.

## Workflow

**IMPORTANT: Try to re-use and extend existing CAPL-Files. DO NOT use new files for extending an existing ECU simulation.**

**IMPORTANT: When calling diagnostic CAPL functions (prefix "diag" or "Diag") that provide multiple signatures, prefer the signature variant that has the EcuQualifier as a parameter whenever possible.**

1. Create a CAPL file if it does not already exist.
2. Reference the CAPL file implementing the ECU simulation from the simulation node configuration if this is not already done.
3. Implement the UDS ECU simulation in the newly created CAPL file based on the pattern described above. **IMPORTANT: Use only CAPL functions which are described in the CANoe help. Use the Vector AI Knowledge Server (`vector-ai-knowledge`) to determine the correct syntax. DO NOT guess any CAPL function names. Use only CAPL syntax, DO NOT guess the syntax based on C, C++ or C#. NEVER use CAPL functions which are meant for test units or test modules only (e.g. CAPL functions with the prefix "TestWaitForDiag").**

**IMPORTANT: Whenever a *.venvironment.yaml schema or *.vtestunit.yaml schema lookup is needed, use the Vector AI Knowledge Server (vector-ai-knowledge) to look it up. Do NOT guess the schema.**
4. If the vector-canoe MCP server provides a way to activate diagnostics ECU simulation for the built-in diagnostic channel, use it. Otherwise, ask the user to select the simulation node under *Simulation by* in the diagnostic configuration (see skill `canoe-diagnostics-uds-configure-diagnostic-description`). Only if the built-in diagnostic channel cannot be used, add the reference implementation for the CAPL Callback Interface (CCI) fitting to the network type of the simulated ECU (CAN, LIN, FlexRay, Ethernet), together with the corresponding transport protocol *.VMODULE, and configure that *.VMODULE as a modeling library on the simulation node. Refer to the Application Note AN-IND-1-012_CAPL_Callback_Interface.pdf regarding the files to be used. When working with the CCI, also add a "const cIsTester=0;" variable declaration and a char array variable named gECU containing the ECU Qualifier to the CAPL code, and initialize the underlying transport protocol(s) completely (see "Transport Protocol Initialization when Using the CAPL Callback Interface (CCI)").
5. **If the ECU simulation is integrated in the current CANoe configuration, ALWAYS check whether it compiles.** If compilation fails, try to fix the errors and compile again. Repeat this up to three times. If compilation still fails after three attempts, STOP and ask the user for help instead of continuing to guess.

## Transport Protocol Initialization when Using the CAPL Callback Interface (CCI)

**IMPORTANT: When the CCI is used instead of the built-in diagnostic channel, CANoe does NOT configure the transport protocol for the node. The CAPL program itself is responsible for initializing the underlying transport protocol(s) COMPLETELY. An incomplete TP initialization is a typical cause of an ECU simulation that compiles and starts but shows no diagnostic communication at all, uses wrong CAN IDs/addressing, does not send or evaluate flow control frames, or works for single-frame requests while segmented transfers fail or time out.**

- **Determine the required initializations from the CCI reference implementation for the respective network**, not from assumptions. The reference implementations are installed as include files in the CANoe installation folder `Reusable\CAPL_Includes\Diagnostics` (e.g. `CCI_CanTP.cin`) and are available for CAN, LIN, FlexRay (FlexRay TP AUTOSAR and FlexRay TP ISO) and DoIP/HSFZ. They are included in the CAPL code, e.g. `#include "Diagnostics\CCI_CanTP.cin"`. Use them as the template for *which* TP settings have to be set and *in which callback*. Details are described in the Application Note AN-IND-1-012_CAPL_Callback_Interface.pdf. **Do NOT invent an own TP initialization sequence and do NOT implement only parts of it.**
- Perform the TP configuration in the CCI callbacks provided for exactly that purpose, as done in the reference implementation — `_Diag_SetChannelParameters()` (called after measurement start in an ECU simulation) and, for target-specific settings, `_Diag_ConfigureChannel()`.
- **If several transport protocols are involved** (e.g. an ECU simulated on more than one network, or a gateway), initialize EVERY one of them completely. A partially initialized second TP fails silently on that network only.
- **IMPORTANT: If the settings from the CANoe diagnostic configuration (Diagnostics/ISO TP Configuration → Protocol Settings) shall be used for the TP initialization, these settings MUST be queried with `diagGetCommParameter()`. NEVER hardcode values in the CAPL code that are configured in the diagnostic configuration — otherwise the CAPL code and the configuration silently drift apart and the simulation communicates with wrong parameters after a configuration change.**
  - Available signatures: `long diagGetCommParameter(char paramName[]);`, `long diagGetCommParameter(char paramName[], dword index, char buffer[], dword bufferLen);`, `long DiagGetCommParameter(char ecuQualifier[], long isTester, char paramName[]);` and `long DiagGetCommParameter(char ecuQualifier[], long isTester, char paramName[], dword index, char buffer[], dword bufferLen);`. In an ECU simulation, `isTester` is 0 (see `cIsTester`).
  - Parameter qualifiers are identical for all diagnostic descriptions and manufacturers, e.g. `CANoe.AddressMode`, `CANoe.TxId`, `CANoe.RxId`, `CANoe.BaseAddress`, `CANoe.EcuAddr`, `CANoe.TgtAddr`, `CANoe.AddrExt`, `CANoe.Blocksize`, `CANoe.STmin`, `CANoe.Padding`, plus network-specific qualifiers with the prefix `FlexRay.`. **DO NOT guess qualifier names — look them up with the Vector AI Knowledge Server (vector-ai-knowledge).**
  - The parameter values are always returned from the point of view of the asking node. In an ECU simulation with normal addressing, `CANoe.TxId` is therefore the CAN ID the ECU sends on (i.e. the tester's RxId). Do not mirror the IDs a second time.

## Examples

Example for a diagnostic UDS ECU simulation implementation in CAPL using the **built-in diagnostic channel**:

```capl
variables
{
  // Access modes for diagGetParameter
  const cParamAccessNumerical = 0;
  const cParamAccessPhysical = 1;
  const cParamAccessCoded = 2;

  char cSessionTypeParameterName[20] = "DiagSessionType";

  // Session types
  enum eSessionType {DefaultSession=1, ProgrammingSession=2, ExtendedSession=3, KWP_DefaultSession=0x81, KWP_ProgrammingSession=0x85, ExtendedSessionNoResponse=0x83, ProgrammingSessionNoResponse=0x82};

  // P2 Timeout values used in response of Session Control service
  long gP2ClientTimeout=150;
  long gP2extClientTimeout=2000;

}

on diagRequest Door.SerialNumber_Read
{
  diagResponse this resp;
  
  resp.SetParameter("SerialNumber", 1234567);
  resp.SendResponse();
}

on diagRequest Door.Sessions::*
{
  diagResponse this resp;
  word sessionType;
  long supResp;
  
  supResp=diagGetSuppressResp(this);
  if (supResp)
  {
		// Do not send a response
  }
  else 
  {
    sessionType=((word)diagGetParameter(this, cSessionTypeParameterName));
		if (sessionType==DefaultSession || sessionType==ProgrammingSession || sessionType==ExtendedSession)
		{
			diagSetParameter(resp, cParamAccessPhysical, "P2", gP2ClientTimeout);
			diagSetParameter(resp, cParamAccessPhysical, "P2Ex", gP2extClientTimeout);
		}
		diagSendPositiveResponse(resp);
  }
}
```

Example for a diagnostic UDS ECU simulation implementation in CAPL using the **CAPL Callback Interface** (CCI):

```capl
includes
{
  // Use the CCI reference implementation for the corresponding network
  // (installed under <application>\Reusable\CAPL_Includes\Diagnostics)
  // It contains the complete transport protocol initialization, e.g. in
  // _Diag_SetChannelParameters(), based on diagGetCommParameter() values
  #include "Diagnostics\CCI_CanTP.cin"
}

variables
{
  // needed by CCI reference implementation
	const cIsTester = 0;
	char gECU[20]="Door";

  // Access modes for diagGetParameter
  const cParamAccessNumerical = 0;
  const cParamAccessPhysical = 1;
  const cParamAccessCoded = 2;

  char cSessionTypeParameterName[20] = "DiagSessionType";

  // Session types
  enum eSessionType {DefaultSession=1, ProgrammingSession=2, ExtendedSession=3, KWP_DefaultSession=0x81, KWP_ProgrammingSession=0x85, ExtendedSessionNoResponse=0x83, ProgrammingSessionNoResponse=0x82};

  // P2 Timeout values used in response of Session Control service
  long gP2ClientTimeout=150;
  long gP2extClientTimeout=2000;
}

on diagRequest Door.SerialNumber_Read
{
  diagResponse this resp;
  
  resp.SetParameter("SerialNumber", 1234567);
  resp.SendResponse();
}

on diagRequest Door.Sessions::*
{
  diagResponse this resp;
  word sessionType;
  long supResp;
  
  supResp=diagGetSuppressResp(this);
  if (supResp)
  {
		// Do not send a response
  }
  else 
  {
    sessionType=((word)diagGetParameter(this, cSessionTypeParameterName));
		if (sessionType==DefaultSession || sessionType==ProgrammingSession || sessionType==ExtendedSession)
		{
			diagSetParameter(resp, cParamAccessPhysical, "P2", gP2ClientTimeout);
			diagSetParameter(resp, cParamAccessPhysical, "P2Ex", gP2extClientTimeout);
		}
		diagSendPositiveResponse(resp);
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
| Using C or C# like syntax like req->SendResponse() | Use CAPL Syntax, e.g. req.SendResponse() |
| Declaring strings without fixed length | Use CAPL Syntax, e.g. char str[30] = "My String declaration"; |
| Adding a variable or object declaration inside a function after a CAPL statement | ALWAYS place variable/object declarations at the beginning of the function, before any statement |
| Editing/writing the *.cfg file directly (e.g. via a text editor or direct file write) to configure the simulation node, modeling library, or any other configuration change | NEVER edit the *.cfg file directly, under any circumstances. ALWAYS use the MCP server 'vector-canoe' for configuration changes. If it provides no functionality for the needed change, STOP and ask the user for guidance |
| Editing/writing a *.cdd file directly (e.g. via a text editor or direct file write) to add, remove, or change diagnostic services or parameters | NEVER edit a *.cdd file directly, under any circumstances. ALWAYS use the MCP server 'candelastudio-mcp' for changes to a *.cdd file. If it provides no functionality for the needed change, STOP and ask the user for guidance |
| Calling a diagnostic CAPL function (prefix "diag"/"Diag") using a signature without the EcuQualifier when a signature with EcuQualifier is also available | Prefer the signature variant with the EcuQualifier as a parameter whenever the function offers multiple signatures |
| Using the CCI but initializing the underlying transport protocol only partially or not at all, so the simulation starts without any diagnostic communication, with wrong addressing, or with failing segmented transfers | With the CCI, the CAPL program must initialize the TP COMPLETELY. Derive the required initializations from the CCI reference implementation for the respective network (`Reusable\CAPL_Includes\Diagnostics`, e.g. `CCI_CanTP.cin`) and the Application Note AN-IND-1-012 |
| Writing an own TP initialization sequence instead of using the CCI reference implementation of the network | Include and follow the reference implementation for the respective network (CAN, LIN, FlexRay TP AUTOSAR/ISO, DoIP/HSFZ) — it defines which settings are needed and in which callback they belong |
| Initializing only one transport protocol although the ECU simulation or gateway is connected to several networks | Initialize EVERY involved transport protocol completely; a partially initialized TP fails silently on its network only |
| Hardcoding TP settings (CAN IDs, addresses, addressing mode, block size, STmin, padding, …) in the CAPL code although they are configured in the CANoe diagnostic configuration | Query these settings with `diagGetCommParameter()` (use `isTester`=0 in an ECU simulation) so that CAPL code and diagnostic configuration cannot drift apart |
| Guessing the qualifier names of `diagGetCommParameter()` | Look up the qualifiers (e.g. `CANoe.AddressMode`, `CANoe.TxId`, `CANoe.RxId`, `CANoe.Blocksize`, `CANoe.STmin`, `CANoe.Padding`, `FlexRay.*`) with the Vector AI Knowledge Server (vector-ai-knowledge) |
| Swapping TxId/RxId again after reading them with `diagGetCommParameter()` in an ECU simulation | The values are already returned from the point of view of the asking node — in an ECU simulation `CANoe.TxId` is the ID the ECU sends on. Do not mirror them a second time |
| Not checking whether a newly created or extended ECU simulation compiles once it is integrated in the configuration, or giving up/guessing indefinitely on compile errors | ALWAYS compile an integrated ECU simulation after creating/extending it; try to fix errors and recompile up to three times; if it still fails, STOP and ask the user for help |
| Placing newly generated simulation node CAPL files loosely next to the *.cfg or in an arbitrary folder when adding an ECU simulation to an existing configuration | Place them in a subfolder of the *.cfg that already contains simulation node CAPL files; if none exists, create one named `Nodes` unless the user requests a different name |
