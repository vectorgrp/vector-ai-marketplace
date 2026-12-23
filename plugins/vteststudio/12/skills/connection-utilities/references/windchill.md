# Windchill (RV&S / Integrity) — `WindchillConnectionUtility.CLI.exe`

Vector Windchill Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## The five subcommands

The Integrity project is identified by **name** (`-p NAME`), not by ID.

All except `getReports` also accept `-auth USER:PASSWORD`; all accept
`-ini PATH` (see SKILL.md). Those two are omitted from the lists below.

### 1. Extract trace items

```
WindchillConnectionUtility.CLI.exe extractTraceItems -p NAME -d ID -e PATH
```

- `-p` — name of the Integrity project. Mandatory.
- `-d` — ID of the Integrity document to extract. Mandatory.
- `-e` — export path of the generated trace item file. Mandatory.

### 2. Upload test cases

```
WindchillConnectionUtility.CLI.exe uploadTestCases -tm PATH -p NAME [-d ID_or_"<new>"] [-h ID]
```

- `-tm` — path to the traceability matrix. Mandatory.
- `-p` — name of the Integrity project. Mandatory.
- `-d` — ID of an existing Integrity document, or the literal `"<new>"` to
  create one. Optional.
- `-h` — ID of an existing chapter in that document. Optional; only makes
  sense together with `-d`, so ask for the document if the user names only a
  chapter.

### 3. Activate and run test cases in CANoe

```
WindchillConnectionUtility.CLI.exe activateAndRun -c PATH [-e PATH] [-x PATH] [-o ID]
```

- `-c` — path to the CANoe configuration. Mandatory. Everything else is
  optional.
- `-e` — path to an execution plan; `-x` — XSLT stylesheet to preprocess it.
- `-o` — ID of the Integrity test objective used for planning.

This subcommand takes no `-p`.

### 4. Get test reports of the last execution

```
WindchillConnectionUtility.CLI.exe getReports [-ini PATH] [-x PATH]
```

Reads the report of the most recent CANoe test run. It takes no project,
objective, or `-auth` — only `-ini` and an optional `-x` XSLT stylesheet to
postprocess the report. Don't invent other flags for it.

### 5. Upload test report

```
WindchillConnectionUtility.CLI.exe uploadTestReport -r PATH -p NAME -o ID [-details Text]
```

- `-r` — path to the CANoe report. Mandatory.
- `-p` — name of the Integrity project. Mandatory.
- `-o` — ID of the Integrity test objective. **Mandatory** here (unlike in
  `activateAndRun`), so ask for it if the user doesn't give one.
- `-details` — details text attached to the result. Optional; quote it if it
  contains spaces.

## Example

User: "Export Integrity document 4711 from project /Brake Controller to
C:\exports\doc.csv"

After confirming exe path and credentials setup:

```
WindchillConnectionUtility.CLI.exe extractTraceItems -p "/Brake Controller" -d 4711 -e C:\exports\doc.csv
```
