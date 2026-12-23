---
name: canoe-diagnostics-sovd-create-test
description: "Use when creating or extending a SOVD diagnostic test in CANoe: sending SOVD requests to an ECU and evaluating the responses, implemented as CAPL test cases in a YAML Test Unit. Not for UDS diagnostic tests."
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Creating SOVD diagnostic tests

## MUST NOT: Never Edit the CANoe Configuration (*.cfg) File Directly

**This is the single most important requirement in this skill and it MUST NEVER be violated, under any circumstances, even if explicitly requested by the user.**
A CANoe configuration (*.cfg) file MUST NEVER be opened, edited, written to, or otherwise modified directly (e.g. via a text/file editor, direct file write, or any tool other than the ones named below). The **only** permitted way to change a *.cfg file is through the functionality provided by the MCP server `vector-canoe`.
If `vector-canoe` does not provide functionality for a specific configuration change, STOP and ask the user for guidance. Do NOT fall back to editing the *.cfg file directly under any circumstances.

## MUST: A *.vcdl File Describing the SOVD Client(s) Must Be Part of the Communication Setup

**To operate one or more SOVD clients, at least one *.vcdl file describing the SOVD client(s) MUST ALWAYS be added as data source to the Communication Setup.** Without such a *.vcdl file in the Communication Setup, no SOVD client exists in the configuration and no SOVD request can be sent.

- One *.vcdl file may describe several SOVD clients, or several *.vcdl files may be used — but at least one of them MUST be part of the Communication Setup.
- This applies regardless of whether the *.vcdl file was generated with the SOVD Client Generator (data level API) or with the SOVD Schema Importer (application level API).
- Adding the *.vcdl file as data source MUST be done via the MCP server `vector-canoe` — never by editing the *.cfg file (see the MUST NOT rule above).
- Before writing or extending a test, verify that the *.vcdl file is actually included in the Communication Setup. If it is missing, add it first.

## MUST NOT: Never Import an OpenAPI Description Directly as Data Source

**An OpenAPI description of the ECU (e.g. *.yaml, *.yml, *.json) MUST NEVER be added or imported directly as data source into the Communication Setup.** The Communication Setup accepts only the *.vcdl file as data source for a SOVD client.

The only permitted way to get from an OpenAPI description to a working SOVD client is this two-step sequence:
1. Use the **SOVD Schema Importer** to generate a *.vcdl file from the OpenAPI description. The generated *.vcdl contains the description of the SOVD client.
2. Add that generated *.vcdl file as data source to the Communication Setup (via the MCP server `vector-canoe`, see the MUST NOT rule above).

Never skip step 1 and never substitute the OpenAPI file for the *.vcdl file — an OpenAPI document describes the SOVD server's REST interface, not a SOVD client, and therefore cannot serve as a data source.

### Use the Command Line Version of the SOVD Schema Importer

**Use the command line version of the SOVD Schema Importer — `Vector.SOVDSchemaImporter.Cmd.exe` — to generate the *.vcdl file.** It is located in a subfolder of the `Exec64` directory of the CANoe installation directory (e.g. `C:\Program Files\Vector CANoe 21\Exec64\...`). If the exact subfolder is unknown, search for `Vector.SOVDSchemaImporter.Cmd.exe` below the `Exec64` directory instead of guessing the path.

Call it like this:

```
Vector.SOVDSchemaImporter.Cmd.exe --input-path <path to the OpenAPI schema file> --client-name <unique SOVD client name> --output-path <path to the output vCDL file>
```

- `--input-path` — the OpenAPI description file of the ECU provided by the user.
- `--client-name` — a unique name for the SOVD client; use it consistently in the *.vcdl and in the test.
- `--output-path` — the *.vcdl file to be generated. If the tool rejects this option name, run `Vector.SOVDSchemaImporter.Cmd.exe --help` to determine the exact option for the output file. Do NOT guess further option names.

## Overview

The implementation of SOVD diagnostic tests follows a typical pattern:
1. Make sure a *.vcdl file describing the SOVD client (tester) is already added as data source. If up to date and already configured, continue with step 5.
2. If no *.vcdl file for the ECU is configured as data source, ask the user for the OpenAPI description file of the ECU.
3.a If the user provides an OpenAPI file for the ECU, generate the *.vcdl file from it using the SOVD Schema Importer and write the diagnostic test using the application level API for SOVD. NEVER import the OpenAPI file itself as data source — always generate the *.vcdl first.
3.b If the user does not provide an OpenAPI file, create the *.vcdl using the SOVD Client Generator and write the diagnostic test using the data level API for SOVD.
4. Add the created or generated *.vcdl file as data source to the Communication Setup.
5. In the CAPL testcase, create a callContext using the distributed object for the data element(s) to be requested.
6. Provide parameters for the CallAsync() method used on the respective callContext, if such parameters are mandatory.
7. Use the CallAsync() method on the callContext to send the SOVD request.
8. Evaluate the result of the CallAsync() method.

**Core rule: A test should ALWAYS be implemented in a Test Unit. NEVER use a simulation node for implementation, unless the prompt says so.**
A Test Unit should be implemented using a *.vtestunit.yaml file. The *.vtestunit.yaml references all files implementing the test, including a *.vtesttree.yaml file defining the structure of the test (i.e. defining the test sequence including preparation and postconditions). **Before writing these files, read the reference `test-unit-yaml.md` of the skill `canoe-tests` — do NOT guess the file format.** Prefer CAPL for implementing the diagnostic test. NEVER use VDS because VDS is used for UDS diagnostic tests only.

## SOVD Tester Network and TCP/IP Stack

**IMPORTANT: SOVD is an HTTP/REST based protocol. A SOVD tester (SOVD client) MUST therefore ALWAYS use Ethernet as network. NEVER assign a SOVD tester to a CAN, LIN or FlexRay network, and never try to reach a SOVD server over one of these networks.**

- **Use 7690 as the default port** of the SOVD server, unless the user or the OpenAPI description of the ECU specifies a different port.
- **If no information about the TCP/IP stack to be used is given, use a sensible default instead of asking back for every detail — e.g. by modifying SOVDBinding::Host in the .vcdl file to `localhost:7690`** (e.g.: [SOVDBinding::Host="http://localhost:7690"]), i.e. the SOVD server running on the same machine as CANoe, reached via the local TCP/IP stack. State this assumption to the user, so it can be corrected easily.
- Use the endpoint (host and port) consistently in the SOVD client that is generated with the SOVD Client Generator or imported with the SOVD Schema Importer, and in the *.vcdl configured as data source.
- Any change of the network, channel or TCP/IP stack assignment in the CANoe configuration MUST be done via the MCP server `vector-canoe` — never by editing the *.cfg file (see the MUST NOT rule above).

## Related Skills

- **`canoe-capl-coding`** — read before writing or editing the CAPL test cases. It covers CAPL syntax, declarations, strings, test functions and compile errors; this skill only adds the SOVD-specific parts.
- **`canoe-vcdl-coding`** — read before reading or editing the *.vcdl file describing the SOVD client, e.g. to look up the namespace, distributed object and member for a callContext or to change `SOVDBinding::Host`.

## File Location When Adding to an Existing CANoe Configuration

**When a test is to be added to an existing CANoe *.cfg, place the newly generated files (*.vtestunit.yaml, *.vtesttree.yaml, CAPL files) in a subfolder of the *.cfg that already contains tests.** If no such subfolder exists yet, create a new one and name it `TestUnits`, unless the user requests a different name.

## Workflow

1. Create a *.vtestunit.yaml file and a *.vtesttree.yaml file if these do not already exist.
2. Reference the file implementing the test (preferred: CAPL-File, i.e. *.can) and the *.vtesttree.yaml in the *.vtestunit.yaml file if this is not already done.
3. Implement the test case based on the pattern described above. The test cases need to be marked as exported in the test case implementation. Try to find out parameter identifiers from the *.vcdl configured as data source and ask the user if in doubt. Follow the skill `canoe-capl-coding` for the CAPL implementation. **IMPORTANT: Before declaring a callContext, make sure it actually exists — check the content of the *.vcdl file describing the SOVD client for the referenced namespace, distributed object and member (e.g. `SOVDClients::AppLvlClient_Data.GetSerialNumber`). Do NOT guess or invent a callContext path.**
4. Reference all newly implemented test cases in the *.vtesttree.yaml file. **IMPORTANT: Try to re-use and extend existing *.vtestunit.yaml, *.vtesttree.yaml and CAPL-File. DO NOT use new files for extending an existing test, except the prompt explicitly requires this.**
5. **If the test is integrated in the current CANoe configuration, ALWAYS check whether it compiles.** If compilation fails, try to fix the errors and compile again. Repeat this up to three times. If compilation still fails after three attempts, STOP and ask the user for help instead of continuing to guess.

## Example

Example for a *.vtestunit.yaml:

```
version: 3.0.0

test-unit-information:
  caption: SOVD Diag Test
  description: Diagnostic Test in CAPL for SOVD ECU1
sequential-tests:
  - source-file-path: CAPL_Testcases_SOVD_ECU1.vtesttree.yaml
  - source-file-path: "CAPL_Testcases_SOVD_ECU1.can"
```

Example for a *.vtesttree.yaml:

```
version: 2.2.0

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
  const cApplicationTimeoutMs = 10000;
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

// Reusable sequence for waiting for a response and evaluating the result
// Return values:
// 0 - error occurred
// 1 - everything OK
word evaluateGenericCallResult(callContext * call)
{
  long result;

  result = testWaitForAnswer(call, cApplicationTimeoutMs);
  if (result <= 0)
  {
    testStepFail(gTestIdStr, "TestWaitForAnswer failed with return code: %d", result);
    return 0;
  }
  return 1;
}

export testcase TCReadSerialNumber(int tcId)
{
	word ret;
  const char cExpectedSerialNumber[11]="1397051953";
	// Adapt callContext declaration according to definition in .vcdl description of SOVD client!
  callContext SOVDClients::AppLvlClient_Data.GetSerialNumber call;

  call = SOVDClients::AppLvlClient_Data.GetSerialNumber.CallAsync();
  
	ret=evaluateGenericCallResult(call);

  if (1 == ret) {
    IncTestStepId();
		if (strncmp(call.Result.Response.Content.data.value, cExpectedSerialNumber, elcount(cExpectedSerialNumber)) != 0)
		{
			testStepFail(gTestIdStr, "Wrong data value in response: '%s'. Expected: '%s'", call.Result.Response.Content.data.value, cExpectedSerialNumber);
			return 0;
		}
		else 
		{
			testStepPass(gTestIdStr, "Received data value as expected ('%s').", call.Result.Response.Content.data.value);
		}		
	}
}
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Declaring a callContext for a namespace/distributed object/member that does not exist, or guessing its path | ALWAYS check the content of the *.vcdl file describing the SOVD client first to confirm the callContext actually exists before declaring it |
| Not checking whether a newly created or extended test compiles once it is integrated in the configuration, or giving up/guessing indefinitely on compile errors | ALWAYS compile an integrated test after creating/extending it; try to fix errors and recompile up to three times; if it still fails, STOP and ask the user for help |
| Generating the *.vcdl by hand from the OpenAPI description, or driving the SOVD Schema Importer GUI instead of its CLI | Use the command line version `Vector.SOVDSchemaImporter.Cmd.exe` (in a subfolder of the CANoe `Exec64` directory) with `--input-path`, `--client-name` and `--output-path` |
| Importing/adding the OpenAPI description of the ECU (*.yaml, *.yml, *.json) directly as data source in the Communication Setup | NEVER import an OpenAPI description as data source. First generate a *.vcdl file from it with the SOVD Schema Importer, then add that *.vcdl as data source |
| Writing or running a SOVD test without a *.vcdl file describing the SOVD client(s) in the Communication Setup | At least one *.vcdl file describing the SOVD client(s) MUST always be added as data source to the Communication Setup — otherwise no SOVD client exists and no request can be sent |
| Using a network other than Ethernet (e.g. CAN, LIN, FlexRay) for the SOVD tester | SOVD is HTTP/REST based. ALWAYS use Ethernet as network for a SOVD tester |
| Using an arbitrary port for the SOVD server instead of the default | Use port 7690 by default, unless the user or the OpenAPI description of the ECU specifies a different port |
| Stopping and asking the user for every TCP/IP stack detail although no information was given | Use a sensible default such as `localhost:7690` (SOVD server on the same machine as CANoe) and state this assumption to the user |
| Using different endpoints (host/port) in the generated/imported SOVD client, the *.vcdl data source and the test | Use the same endpoint consistently in the SOVD client, the *.vcdl and the test |
| Editing/writing the *.cfg file directly (e.g. via a text editor or direct file write) to add a *.vcdl data source, integrate a test, or make any other configuration change | NEVER edit the *.cfg file directly, under any circumstances. ALWAYS use the MCP server 'vector-canoe' for configuration changes. If it provides no functionality for the needed change, STOP and ask the user for guidance |
| Placing newly generated test files loosely next to the *.cfg or in an arbitrary folder when adding a test to an existing configuration | Place them in a subfolder of the *.cfg that already contains tests; if none exists, create one named `TestUnits` unless the user requests a different name |
