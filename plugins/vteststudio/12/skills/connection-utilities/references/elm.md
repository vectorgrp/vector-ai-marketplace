# IBM ELM — `ELMConnectionUtility.CLI.exe`

Vector IBM ELM Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## Common ELM parameters

Several subcommands share these ELM-specific options (all optional). Only add
them when the user's request implies them:

- `-gc ID` — ID of the global configuration to use.
- `-rmStream URL` — URL of a specific RM (requirements) stream within that
  configuration.
- `-etmStream URL` — URL of a specific ETM/QM (test management) stream within
  that configuration.
- `-plan ID` / `-suite ID` — ETM test plan / test suite.
- `-iteration ID` / `-env NAME` — iteration and test environment assigned to
  the test case execution records (tcers).
- `-auth USER:PASSWORD` and `-ini PATH` — see SKILL.md.

The project is identified by **name** (`-p NAME`) here, not by ID.

## The five subcommands

### 1. Extract trace items

Exports trace items to a file. There are two modes, and the right one depends
on what the user wants to extract:

```
ELMConnectionUtility.CLI.exe extractTraceItems -p NAME -e PATH [-gc ID] [-rmStream URL] [-etmStream URL] <mode options>
```

- `-p` — project name. Mandatory.
- `-e` — export path of the generated trace item file. Mandatory.
- **Requirement-based** (from RM): `-module ID` — the module or collection to
  extract (mandatory in this mode); `-view NAME` — a module view (optional).
- **Test-case-based** (from ETM/QM): `-plan ID` and/or `-suite ID` (both
  optional).

Work out which mode the user means (requirements from a module/collection vs.
test cases from a plan/suite). If it's unclear, ask — don't mix options from
both modes.

### 2. Upload test cases

Uploads a traceability matrix as test cases.

```
ELMConnectionUtility.CLI.exe uploadTestCases -tm PATH -p NAME [-gc ID] [-rmStream URL] [-etmStream URL] [-plan ID] [-suite ID]
```

- `-tm` — path to the traceability matrix. Mandatory.
- `-p` — project name. Mandatory.
- `-plan` / `-suite` — add the uploaded test cases to this test plan / suite.

### 3. Activate and run test cases in CANoe

```
ELMConnectionUtility.CLI.exe activateAndRun -c PATH [-e PATH] [-x PATH] [-p NAME] [-gc ID] [-rmStream URL] [-etmStream URL] [-plan ID] [-suite ID] [-iteration ID] [-env NAME]
```

- `-c` — path to the CANoe configuration. Mandatory. Everything else is
  optional.
- `-e` — path to an execution plan; `-x` — XSLT stylesheet to preprocess it.
- `-p`, `-plan`, `-suite`, `-iteration`, `-env` — select the ELM test cases to
  execute and the tcers they are assigned to.

### 4. Get test reports of the last execution

```
ELMConnectionUtility.CLI.exe getReports [-ini PATH] [-x PATH]
```

Reads the report of the most recent CANoe test run. It takes no project,
plan, or `-auth` — only `-ini` and an optional `-x` XSLT stylesheet to
postprocess the report. Don't invent other flags for it.

### 5. Upload test report

```
ELMConnectionUtility.CLI.exe uploadTestReport -r PATH -p NAME [-gc ID] [-rmStream URL] [-etmStream URL] [-plan ID] [-suite ID] [-iteration ID] [-env NAME] [-build NAME] [-details text]
```

- `-r` — path to the CANoe report. Mandatory. `-p` — project name. Mandatory.
- `-plan` / `-suite` — the plan/suite containing the executed test cases.
- `-iteration` / `-env` — iteration and test environment for the tcers.
- `-build NAME` — build record to assign to the test results.
- `-details text` — extra comment added to the result details (quote it if it
  has spaces).

## Example

User: "Export the requirements of module 4711, view 'Test View', from project
Brake Controller to C:\exports\req.csv"

After confirming exe path and credentials setup:

```
ELMConnectionUtility.CLI.exe extractTraceItems -p "Brake Controller" -module 4711 -view "Test View" -e C:\exports\req.csv
```
