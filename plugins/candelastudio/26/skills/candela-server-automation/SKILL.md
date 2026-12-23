---
name: candela-server-automation
description: Scripts CANdelaStudio data flows for build servers with the Server Edition command line `candelastudio-se`. Use for pipelines, CI, Jenkins, nightly or batch jobs, headless runs, Docker or Linux agents, the same step for many ECUs or CDDs, migrating `CANdelaStudio.exe /e` or v23 scripts, Agent or Volume licences, operations and licence cost. Command lines only. A one-off edit, import or check of a single document at a desk belongs to candela-author (DEXT/ARXML content to candela-autosar, ODX or tester questions to candela-tester, SOVD content to candela-sovd).
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANdelaStudio Server Edition automation

You write and check pipeline steps for `candelastudio-se`. Think in data flows: each arrow (PVCDI in, ODX out) is one command that reads `-i` and writes `-o`, never in place. Everything is decided by the **target licence**, the Server Edition licence of the machine the script will run on, which is usually not the machine the user writes it on. The desktop installation has no `candelastudio-se`.

## Licence care

Every successful command is one **operation**; on a CI Volume License each one is paid. So:

- Before you run anything on a machine with the Server Edition, ask for the go-ahead. With it you may run `--version`, `--help`, `<command> --help`, `--list-plugins` and `--dry-run` calls.
- Before a real command, state what it costs on that licence (operations, which licence variant it draws) and wait for the user's confirmation.
- Put `--dry-run` before the command. `v23compat` takes everything after it as old options and ignores `--dry-run`: the run is real and charged. Never dry-run a `v23compat` line; test it only as a confirmed real run.

The licence variants, the licence order and the cost model are in [licensing.md](references/licensing.md).

## Recipes

**Before you answer**, go through the recipe's "The answer contains" list item by item, and write every command line out in full.

### R1 Write the pipeline from a data flow

Trigger: "nightly: import X, export Y", "convert our CDDs to PDX on Jenkins".

1. Ask for the target licence (Agent License Data Export, Agent License Data Exchange, Volume License, or a mix) and the operating system of the agent.
2. Map each arrow to a row of [commands.md](references/commands.md). Reject a step the licence or the operating system lacks and say why (imports and document changes need Data Exchange; `export-mdx` needs a Windows agent, `report-html` too before version 26).
3. Write every call out in full, each output option included, with absolute paths or paths relative to the job's working directory:
   - `-L en-US` pinned (allowed: `de-DE`, `en-US`, `ja`, `zh-Hans`; `-L en` is rejected). `-L` is a command option and goes after the command name, like `-i` and `-o`; before it, the call fails: `The following arguments were not expected: en-US -L`, exit 1.
   - General options such as `--dry-run` and `--verbose` go before the command name: `candelastudio-se --dry-run --verbose export-odx -i in.cdd -o out.pdx --odx-version 220 --format pdx -L en-US --log-file job.log`, exit 0 as a dry run.
   - One `--log-file` per job, and the exit-code check of R4.
   - DEXT path storing is one call with two outputs: `candelastudio-se export-dext -i in.cdd -o out.arxml --store-exported-dext-paths --modified-file out-with-dextrefs.cdd`. Without `--modified-file` it fails with `--store-exported-dext-paths requires --modified-file`, exit code 1; the input CDD is never the target.
4. State the operations per run.

The answer contains:
- each step as one complete command line, every output option included (`-o`, and `--modified-file` where a step writes a second file);
- per step: the licence it needs and whether the target licence has it;
- what the worker can deliver today, and what needs another licence or agent;
- the operations per run.

### R2 Try it locally

Trigger: the user has no server at hand. Give the desktop `CANdelaStudio.exe` line for each step from [commands.md](references/commands.md), or say "no desktop equivalent". The user runs a desktop line in a Windows command prompt (`cmd.exe`); a POSIX shell such as Git Bash rewrites the `/` switches to paths, and the editor opens with its window. Name what the personal licence cannot run and where desktop and server differ (ODX import, DTC overwrite, INI file); see [migration.md](references/migration.md).

The answer contains:
- per step, a desktop `CANdelaStudio.exe` line or "no desktop equivalent";
- what the personal licence cannot run.

### R3 Preflight on the server

Trigger: a server machine is reachable (ask; for example over ssh) and the user agreed.

1. `candelastudio-se --version`.
2. For each step: `candelastudio-se --dry-run --verbose <command> -i <in> <command options> -o <out> --log-file <job>.log`. Read the exit code and the echoed options. A dry run costs no operation (CLI-R390). Every command has `-o`, imports too:
   `candelastudio-se --dry-run --verbose import-pvcdi -i examples/ABS_ESP-Example.cdd --import-file examples/SampleRequirements.csv -o out/ABS_ESP-imported.cdd --log-file out/ex.log` (E3).
   If the help you read shows no `-o` for a command, the option table was cut off: `-o --output-file` is its last row. Plan every import with `-o` to a new file.
   An import then export chain: the export reads the import's `-o`. That file does not exist before the real import, and a dry run fails on a missing `-i` (E4), so dry-run the export on a CDD that exists, such as the import's own `-i`.
3. Read the first `D:` line of the log block: it names the licence the Server Edition sees. Compare it with the plan.

The answer contains:
- the dry-run line of every step with its exit code;
- that the dry runs cost 0 operations (CLI-R390);
- the licence the log names, against the plan;
- what a dry run did not prove: Variant Qualifiers, output folder, import file format, consistency check ([problems.md](references/problems.md)).

A real run on the server follows only under the licence-care rules above.

```
candelastudio-se --dry-run --verbose export-odx -i examples/ABS_ESP-Example.cdd -o out/ABS_ESP.pdx --odx-version 220 --format pdx --log-file out/ex.log
Dry run mode. Command export-odx would run with options:
Input: examples/ABS_ESP-Example.cdd
...
OdxVersion: 220
UsePdx: 1
...
Output: out/ABS_ESP.pdx
```

Exit 0. Without `--verbose` a dry run prints nothing; the exit code is the only signal.

### R4 Make it robust

Trigger: flaky or silent failures, "exit code 1 and nothing else".

1. Check the exit code after every call and stop the job on the first non-zero. Only 0 and 1 exist.
2. Give each job its own `--log-file` and archive it; the log is appended to and holds all levels. Add `--verbose` for detail on the console.
3. Add `--total-retry-timeout <minutes> --retry-time <seconds>` so a job waits for a busy Agent License instead of failing.

The answer contains:
- the exit-code check after every call;
- one `--log-file` per job, archived;
- the retry options for a busy Agent License.

### R5 Many ECUs and the operation budget

Trigger: "for all 40 ECUs", "our operation package drains too fast".

1. Loop or matrix over the CDDs; dry-run the whole matrix first ([examples.md](references/examples.md), E9).
2. Count: operations = steps x ECUs x runs. One ECU with PVCDI import, ODX export and DEXT export is 3 operations a run, about 750 a year at 250 runs; a `run-check` gate and a `new-revision` stamp make it 5. 40 ECUs daily at 3 steps are about 30 000 a year.
3. Compare with the package. Above about 25 000 operations a year recommend a CI Agent License, which counts no operations.

The answer contains:
- operations = steps x ECUs x runs, and the yearly count;
- the recommended licence type.

### R6 Keep an old desktop line

Trigger: "our job still runs `CANdelaStudio.exe /e ...`", "through v23compat", "test the old line without cost".

1. Translate the line to the new syntax with [commands.md](references/commands.md). `CANdelaStudio.exe /e odx220 /x pdx /i ABS_ESP-Example.cdd /o ABS_ESP.pdx` becomes `candelastudio-se export-odx -i ABS_ESP-Example.cdd -o ABS_ESP.pdx --odx-version 220 --format pdx -L en-US --log-file job.log`. `export-odx` has `-o`, like every command.
2. Recommend the new line: only it has a free test, `candelastudio-se --dry-run --verbose export-odx -i ABS_ESP-Example.cdd -o ABS_ESP.pdx --odx-version 220 --format pdx -L en-US --log-file job.log`, exit 0, 0 operations (CLI-R390).
3. The `v23compat` line has no free test: `--dry-run` behind it is ignored, and the run is real and charged (one operation on a Volume License). Proving that exact line takes one confirmed real run.
4. Run nothing yourself, the desktop line included: a desktop export also writes the output file and draws the personal licence. Give the commands and let the user decide.

The answer contains:
- the new-syntax line, recommended, and its dry-run line written out in full (no `...`), with exit 0 and 0 operations;
- that no free test proves the `v23compat` line: one real run, one operation, after the user's go-ahead;
- that nothing was run without the go-ahead.

## More

- [glossary.md](references/glossary.md): open it when the user uses a pipeline word no recipe names (floating licence, credits, lint stage, diag extract); it maps pipeline terms to CANdela terms and command-line handles.
- [commands.md](references/commands.md): every command with licence, Linux support, cost and desktop equivalent; its sections "Linux agents and containers" (packages, locale, `v23compat` gaps) and "Stamping, new documents, upgrades, Diagnostics-as-Code".
- [licensing.md](references/licensing.md): licence variants, licence order, retry, Volume License, what a personal licence can try.
- [problems.md](references/problems.md): everyday failures and their fixes; what `--dry-run` proves and what not; logs.
- [migration.md](references/migration.md): desktop command line, `v23compat`, old scripts, plug-ins.
- [examples.md](references/examples.md): executed calls with their real output.
- Options of a command: `candelastudio-se <command> --help`; all commands: `candelastudio-se --help` or `--help-all` (on the server, with the go-ahead).

## Handovers

- A failing step caused by the document content ("DID X is inconsistent"): name the step and the log line, hand the CDD change to candela-author.
- Content of an exported file (missing `DcmDspData`, a wrong conversion in the ODX): candela-autosar or candela-tester. You only confirm that the export step ran.
