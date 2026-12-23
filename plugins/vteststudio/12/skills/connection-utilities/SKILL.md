---
name: connection-utilities
description: Use this skill to run Vector's ALM connection utility CLIs, which link CANoe to codeBeamer (CodeBeamerConnectionUtility.CLI.exe), IBM ELM / DOORS Next / ETM (ELMConnectionUtility.CLI.exe), Jama Connect (JamaConnectionUtility.CLI.exe), Jira (JiraConnectionUtility.CLI.exe), Polarion (PolarionConnectionUtility.CLI.exe) or Windchill RV&S / Integrity (WindchillConnectionUtility.CLI.exe). Use it whenever trace items, test cases, CANoe test runs and reports, or Jira execution plans move between CANoe and one of these systems, even if the user doesn't name the utility (e.g. "push this CANoe report to Jama"). Not for general work in these tools through their web UI, REST API or MCP, such as queries, ticket edits or reading comments.
argument-hint: 'Which ALM system (codeBeamer, ELM, Jama, Jira, Polarion, Windchill) and which operation?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Vector ALM Connection Utilities (CLI)

Six sibling command-line tools connect CANoe to an ALM system. They look alike
but differ in important details (project by ID or name, which flags are
mandatory, which subcommands exist), so never transfer flags from one tool to
another from memory — read the tool's reference file first.

Each tool is a Windows executable that talks to the user's ALM server and to
their local CANoe installation, so it has to run on the user's Windows machine
(see "Where this runs").

## Identifying the tool

Pick the reference file by the system the user names. If they name none and
the request could fit several, ask which system and exe they mean.

| User's system | Exe | Reference |
|---|---|---|
| codeBeamer | `CodeBeamerConnectionUtility.CLI.exe` | `references/codebeamer.md` |
| IBM ELM (DOORS Next, ETM/QM) | `ELMConnectionUtility.CLI.exe` | `references/elm.md` |
| Jama Connect | `JamaConnectionUtility.CLI.exe` | `references/jama.md` |
| Jira | `JiraConnectionUtility.CLI.exe` | `references/jira.md` |
| Polarion | `PolarionConnectionUtility.CLI.exe` | `references/polarion.md` |
| Windchill RV&S / Integrity | `WindchillConnectionUtility.CLI.exe` | `references/windchill.md` |

Read only the one reference you need; it holds that tool's exact subcommands,
flags, and quirks.

## What is common, and what is not

Most tools offer the same five operations, which is why users describe them
in plain language:

- `extractTraceItems` — export trace items to a file
- `uploadTestCases` — upload a traceability matrix as test cases
- `activateAndRun` — activate and run test cases in CANoe
- `getReports` — get the reports of the last CANoe test execution
- `uploadTestReport` — upload a CANoe report

Differences that cause the most mistakes:

| Tool | Project is given by | Notable differences |
|---|---|---|
| codeBeamer | ID or name | `-t` tracker, `-h` chapter or `"<new>"`, `-o` test set/run; `activateAndRun` has no `-p` |
| ELM | name | many optional config/stream/plan/suite flags; two extraction modes |
| Jama | ID or name | `-plan` mandatory for `uploadTestReport`; `activateAndRun` has no `-p` |
| Jira | ID | only four subcommands: no `activateAndRun`/`getReports`, plus `exportExecutionPlan` |
| Polarion | ID | `uploadTestReport` takes only `-r` and `-p` |
| Windchill | name | `-o` mandatory for `uploadTestReport`; `activateAndRun` has no `-p` |

`getReports` never takes a project, `-auth`, or any target flag in any tool —
only `-ini` and `-x`.

If the user asks for a subcommand the chosen tool lacks, say so instead of
inventing one.

## Before building any command

Three things vary between installations and releases, so confirm them rather
than assuming — and don't reuse an answer from earlier in the conversation or a
previous session without checking it still holds:

1. **The exe's path.** The version folder changes with every release (e.g.
   `Vector_Jama_ConnectionUtility_26.4.1.0`), so ask for or confirm the current
   full path before running anything.
2. **Which ini file to use.** Each tool reads its default ini file next to the
   exe. Only add `-ini PATH` when the user wants a different config file —
   don't add it reflexively.
3. **Credentials.** If the ini file already holds the credentials, `-auth` is
   unnecessary. Ask whether it does. If not, ask for `USER:PASSWORD` for
   `-auth` at the moment you are about to run the command.

   Treat credentials as live, not something to remember: pass them straight
   into that one invocation and never write them into a file, script, or log.
   Don't suggest saving a password in a script for convenience — the ini file
   is the tool's own place for that, and putting it there is the user's call.

## Quoting

Quote any path, name, or other value that contains spaces (e.g.
`-p "Brake Controller"`), otherwise the shell splits it into separate
arguments.

Always write the literal new-object value as `"<new>"`, with the double
quotes, in every command you run or hand to the user. Unquoted, `<` and `>`
are redirection operators in cmd, PowerShell, and bash, so `-h <new>` either
fails to parse or redirects input and output instead of reaching the tool.
The reference files show it quoted for this reason.

## Where this runs

The exe must run on the user's Windows machine. Which of these applies
depends on the shell tool you have:

- **A shell on the user's Windows machine** (for example a PowerShell or Bash
  tool in a session running locally on Windows): you can run the exe directly.
  In PowerShell, start a quoted exe path with the call operator:
  `& "C:\path with spaces\Tool.CLI.exe" extractTraceItems ...`.
- **A shell somewhere else** (a Linux sandbox, a container, a remote session),
  or **no shell at all**: you cannot run the exe. Build the exact command line
  and hand it to the user to run, rather than guessing or declining outright.

If you can't tell which machine your shell is on, check before running
anything (for example whether the exe path the user gave exists there).

## Working through a request

1. Identify the tool and read its reference file.
2. Work out which operation the user wants.
3. Collect the mandatory parameters and ask for anything missing rather than
   inventing a project, ID, key, URL, or path. Include optional flags only when
   the request implies them. Where a tool's usage line and parameter text
   disagree (the reference files flag these), ask rather than guess.
4. Confirm exe path, ini usage, and auth as described above.
5. For commands that change the ALM system (`uploadTestCases`,
   `uploadTestReport`, anything with `"<new>"`) or start a test run
   (`activateAndRun`), show the full command and then stop and wait for the
   user to approve it. Do not run it in the same turn you show it, and do not
   treat approval of an earlier command as approval of this one — a wrong
   project or ID is cheap to catch before it runs and annoying to clean up
   afterwards. Read-only commands (`extractTraceItems`, `getReports`,
   `exportExecutionPlan`) need no separate approval.
6. Run it or hand it to the user. Report stdout/stderr as-is rather than
   paraphrasing; the tools' error messages are usually specific enough to act
   on.
