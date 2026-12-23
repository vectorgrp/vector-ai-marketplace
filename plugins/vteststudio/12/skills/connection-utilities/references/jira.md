# Jira — `JiraConnectionUtility.CLI.exe`

Vector Jira Connection Utility. Notes that apply to every tool (exe path, ini file, credentials, quoting) are in SKILL.md; this file only covers what is specific to this tool.

## What this tool does not do

Unlike the codeBeamer, ELM, and Jama utilities, the Jira utility has **no**
`activateAndRun` and **no** `getReports` subcommand. It has four:
`extractTraceItems`, `uploadTestCases`, `uploadTestReport`, and
`exportExecutionPlan`. If the user asks to start a CANoe run or fetch reports
through this tool, say it isn't supported here rather than inventing a
subcommand. The Jira equivalent of preparing a run is `exportExecutionPlan`,
which exports a test execution as an execution plan file that CANoe can use.

The Jira project is identified by **ID** (`-p ID`), not by name.

All subcommands also accept `-auth USER:PASSWORD` and `-ini PATH` (see SKILL.md);
they are omitted from the lists below.

## The four subcommands

### 1. Extract trace items

```
JiraConnectionUtility.CLI.exe extractTraceItems -p ID -f ID -e PATH
```

- `-p` — ID of the Jira project. Mandatory.
- `-f` — ID of the filter that selects the issues to export. Mandatory.
- `-e` — export path of the generated trace item file. Mandatory.

### 2. Upload test cases

```
JiraConnectionUtility.CLI.exe uploadTestCases -tm PATH -p ID [-folder Path] -execution ID_or_"<new>"
```

- `-tm` — path to the traceability matrix. Mandatory.
- `-p` — ID of the Jira project. Mandatory.
- `-folder` — path of the repository folder the test cases are uploaded to.
  Optional.
- `-execution` — ID of an existing Jira test execution, or the literal `"<new>"`
  to create a new execution for the uploaded test cases.

The usage line shows `-execution` in brackets, but its description says
mandatory. Treat it as required: ask the user for an execution ID or `"<new>"`
rather than leaving it out.

### 3. Upload test report

```
JiraConnectionUtility.CLI.exe uploadTestReport -r PATH -p ID -execution ID_or_"<new>"
```

- `-r` — path to the CANoe report. Mandatory.
- `-p` — ID of the Jira project. Mandatory.
- `-execution` — ID of an existing test execution, or `"<new>"` to create a new
  one. The same bracket-versus-mandatory inconsistency as above applies; ask
  for it.

### 4. Export execution plan

```
JiraConnectionUtility.CLI.exe exportExecutionPlan -execution KEY_or_ID -e PATH [-p ID]
```

- `-execution` — key (e.g. `PROJ-123`) or ID of the test execution. Mandatory.
- `-e` — export path of the generated execution plan file. Mandatory.
- `-p` — project ID, used to resolve `-execution` when it is a key instead of
  an internal ID. Add it when the user gives a key.

## Example

User: "Export test execution PROJ-123 from project 10010 as an execution plan
to C:\plans\plan.xml"

After confirming exe path and credentials setup:

```
JiraConnectionUtility.CLI.exe exportExecutionPlan -execution PROJ-123 -p 10010 -e C:\plans\plan.xml
```
