# codeBeamer — `CodeBeamerConnectionUtility.CLI.exe`

Vector Intland codeBeamer ALM Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## The five subcommands

All except `getReports` also accept `-auth USER:PASSWORD`; all accept
`-ini PATH` (see SKILL.md). Those two are omitted from the lists below.

### 1. Extract trace items

Pulls all items from one codeBeamer tracker into a trace item file.

```
CodeBeamerConnectionUtility.CLI.exe extractTraceItems -p ID_or_NAME -t ID -e PATH
```

- `-p` — codeBeamer project, by ID or name (name must be unique in the
  codeBeamer environment). Mandatory.
- `-t` — ID of the tracker to extract. Mandatory.
- `-e` — export path for the generated trace item file. Mandatory.

### 2. Upload test cases

Uploads a traceability matrix into a codeBeamer tracker as test cases.

```
CodeBeamerConnectionUtility.CLI.exe uploadTestCases -tm PATH -p ID_or_NAME [-t ID] [-h ID_or_"<new>"]
```

- `-tm` — path to the traceability matrix file to upload. Mandatory.
- `-p` — codeBeamer project, by ID or unique name. Mandatory.
- `-t` — ID of an existing tracker to upload into. Optional.
- `-h` — ID of an existing chapter/folder inside that tracker, or the
  literal `"<new>"` to create one. Optional.

### 3. Activate and run test cases in CANoe

Kicks off a CANoe test configuration, optionally planned against a
codeBeamer test set or test run.

```
CodeBeamerConnectionUtility.CLI.exe activateAndRun -c PATH [-e PATH] [-x PATH] [-o ID]
```

- `-c` — path to the CANoe configuration to use. Mandatory.
- `-e` — path to the execution plan to use. Optional.
- `-x` — path to an XSLT stylesheet to preprocess the execution plan.
  Optional.
- `-o` — ID of the codeBeamer test set or test run to plan against.
  Optional.

### 4. Get test reports of the last execution

Retrieves the report from the most recent CANoe test run. Notably, this one
doesn't take `-p`, `-t`, or any project/tracker identifier — it just reads
whatever CANoe last produced.

```
CodeBeamerConnectionUtility.CLI.exe getReports [-x PATH]
```

- `-x` — path to an XSLT stylesheet to postprocess the test report.
  Optional.

### 5. Upload test report

Pushes a CANoe test report into codeBeamer.

```
CodeBeamerConnectionUtility.CLI.exe uploadTestReport -r PATH -p ID_or_NAME [-o ID]
```

- `-r` — path to the CANoe report to upload. Mandatory.
- `-p` — codeBeamer project, by ID or unique name. Mandatory.
- `-o` — ID of the codeBeamer test set or test run the report belongs to.
  Optional.

## Example

User: "Extract the trace items for project ACME_ECU, tracker 1023, and
save them to C:\exports\trace.csv"

Confirm the exe path and ini/auth setup, then run:

```
CodeBeamerConnectionUtility.CLI.exe extractTraceItems -p ACME_ECU -t 1023 -e C:\exports\trace.csv
```
