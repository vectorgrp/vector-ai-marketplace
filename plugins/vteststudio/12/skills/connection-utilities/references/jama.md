# Jama Connect — `JamaConnectionUtility.CLI.exe`

Vector Jama Connect Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## The five subcommands

All except `getReports` also accept `-auth USER:PASSWORD`; all accept
`-ini PATH` (see SKILL.md). Those two are omitted from the lists below.

A Jama project can be given by **ID or name** (`-p`); a name must be unique in
the Jama environment.

### 1. Extract trace items

```
JamaConnectionUtility.CLI.exe extractTraceItems -p ID_or_NAME -d ID -e PATH [-f ID]
```

- `-p` — Jama project. Mandatory.
- `-d` — ID of the Jama document to extract. Mandatory.
- `-e` — export path of the generated trace item file. Mandatory.
- `-f` — ID of a Jama filter to apply. Optional.

### 2. Upload test cases

```
JamaConnectionUtility.CLI.exe uploadTestCases -tm PATH -p ID_or_NAME [-d ID_or_"<new>"]
```

- `-tm` — path to the traceability matrix to upload. Mandatory.
- `-p` — Jama project. Mandatory.
- `-d` — ID of an existing Jama document to upload into, or the literal
  `"<new>"` to create one. Optional.

### 3. Activate and run test cases in CANoe

```
JamaConnectionUtility.CLI.exe activateAndRun -c PATH [-e PATH] [-x PATH] [-plan ID] [-cycle ID]
```

- `-c` — path to the CANoe configuration. Mandatory. Everything else is
  optional.
- `-e` — path to an execution plan; `-x` — XSLT stylesheet to preprocess it.
- `-plan` / `-cycle` — Jama test plan / test cycle to use for planning.

Note that this subcommand takes no `-p`.

### 4. Get test reports of the last execution

```
JamaConnectionUtility.CLI.exe getReports [-ini PATH] [-x PATH]
```

Reads the report of the most recent CANoe test run. It takes no project,
plan, or `-auth` — only `-ini` and an optional `-x` XSLT stylesheet to
postprocess the report. Don't invent other flags for it.

### 5. Upload test report

```
JamaConnectionUtility.CLI.exe uploadTestReport -r PATH -p ID_or_NAME -plan ID [-cycle ID]
```

- `-r` — path to the CANoe report. Mandatory.
- `-p` — Jama project. Mandatory.
- `-plan` — ID of the Jama test plan. **Mandatory** here (unlike in
  `activateAndRun`), so ask for it if the user doesn't give one.
- `-cycle` — ID of the Jama test cycle. Optional.

## Example

User: "Export Jama document 5120 from project Brake Controller to
C:\exports\doc.csv, using filter 77"

After confirming exe path and credentials setup:

```
JamaConnectionUtility.CLI.exe extractTraceItems -p "Brake Controller" -d 5120 -f 77 -e C:\exports\doc.csv
```
