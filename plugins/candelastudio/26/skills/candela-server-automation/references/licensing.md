# Licences and what an operation costs

## Server Edition licences

- **Data Export** runs the exports, `run-check` and plug-ins that do not save. **Data Exchange** also runs imports and every command that changes or creates a document. The column "Needs" in [commands.md](commands.md) says which.
- **CI Agent License**: a licence the agent holds; it counts no operations. Parallel jobs beyond the number of Agent Licenses fail with `No valid CANdelaStudio Server Edition license found. Stop running.` unless they retry.
- **CI Volume License**: a package of operations. Every successful command is one operation, also `run-check` and each `set-*`; a failed run is not counted. It behaves as Data Exchange. Not counted (CLI-R390 in the installed help): an incorrect command line, `--help`, `--help-all`, `-n/--dry-run`, `--version`, `--list-plugins` (from 26) and `discover-as-code`. A preflight of dry runs therefore costs 0 operations; say so with the count. A Volume License run logs `Remaining quota: n`.
- A CANoe CI licence does not license the Server Edition. In Docker and cloud setups the licence lives on a separate licence server.

## Licence order

The Server Edition takes the first that is free: Agent License Data Exchange, then Agent License Data Export, then retry, then the Volume License.

- Retry needs `--total-retry-timeout` above 0 (minutes); `--retry-time` (seconds) defaults to 60. Ctrl+C ends the wait.
- Without retry options a busy Agent License falls through to the Volume License, and the operation is paid. Give retry options so the Agent License is preferred.
- `--use-license force-data-exchange` forces Data Exchange, for example a Volume License beside a Data Export Agent License.
- Each log block starts with the licence seen, also for a dry run, for example `D: CANdelaStudio Data Exchange Server Edit. ... LicenseType: CI Agent`.

## Stating the cost before a real run

Before a confirmed real run say, per step: the command, the licence variant it needs, and the operations it counts on the target licence.

Concretely: "nightly: import PVCDI, then export ODX" is `import-pvcdi` (Data Exchange; fails on Data Export) plus `export-odx` on the saved CDD (Data Export suffices): 2 operations a run on a Volume License, none on an Agent License, and 0 for the two dry runs before it. At 250 runs a year that is 500 operations.

Budget figures: one ECU with PVCDI import, ODX export and DEXT export is 3 operations a run, about 750 a year at 250 runs. A `run-check` gate and a `new-revision` stamp make it 5. 40 ECUs daily at 3 steps are about 30 000 a year. Above about 25 000 a year a CI Agent License is the better choice.

## What a personal licence can try

- `candelastudio-se` is a separate product; the desktop installation has only `CANdelaStudio.exe`, which runs under the personal licence.
- Imports and document changes need Standard or higher, data exports need ViewX or higher, HTML and RTF reports run in every variant. Without any licence the desktop runs as View, also in batch mode.
