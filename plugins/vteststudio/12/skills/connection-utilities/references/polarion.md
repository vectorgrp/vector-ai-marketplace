# Polarion — `PolarionConnectionUtility.CLI.exe`

Vector Polarion Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## The five subcommands

The Polarion project is identified by **ID** (`-p ID`), not by name.

All except `getReports` also accept `-auth USER:PASSWORD`; all accept
`-ini PATH` (see SKILL.md). Those two are omitted from the lists below.

### 1. Extract trace items

```
PolarionConnectionUtility.CLI.exe extractTraceItems -p ID -d ID -e PATH
```

- `-p` — ID of the Polarion project. Mandatory.
- `-d` — ID of the Polarion document to extract. Mandatory.
- `-e` — export path of the generated trace item file. Mandatory.

### 2. Upload test cases

```
PolarionConnectionUtility.CLI.exe uploadTestCases -tm PATH -p ID [-d ID] [-h ID]
```

- `-tm` — path to the traceability matrix. Mandatory.
- `-p` — ID of the Polarion project. Mandatory.
- `-d` — ID of an existing Polarion document to upload into. Optional.
- `-h` — ID of an existing chapter in that document. Optional; only makes
  sense together with `-d`, so ask for the document if the user names only a
  chapter.

### 3. Activate and run test cases in CANoe

```
PolarionConnectionUtility.CLI.exe activateAndRun -c PATH [-e PATH] [-x PATH] [-p ID] [-plan ID]
```

- `-c` — path to the CANoe configuration. Mandatory. Everything else is
  optional.
- `-e` — path to an execution plan; `-x` — XSLT stylesheet to preprocess it.
- `-p` — project ID; `-plan` — ID of the Polarion test plan used as the
  planning source.

### 4. Get test reports of the last execution

```
PolarionConnectionUtility.CLI.exe getReports [-ini PATH] [-x PATH]
```

Reads the report of the most recent CANoe test run. It takes no project,
plan, or `-auth` — only `-ini` and an optional `-x` XSLT stylesheet to
postprocess the report. Don't invent other flags for it.

### 5. Upload test report

```
PolarionConnectionUtility.CLI.exe uploadTestReport -r PATH -p ID
```

- `-r` — path to the CANoe report. Mandatory.
- `-p` — ID of the Polarion project. Mandatory.

This subcommand takes no plan, execution, or other target options. Don't add
any.

## Example

User: "Export Polarion document REQ_SPEC from project 12 to
C:\exports\spec.csv"

After confirming exe path and credentials setup:

```
PolarionConnectionUtility.CLI.exe extractTraceItems -p 12 -d REQ_SPEC -e C:\exports\spec.csv
```
