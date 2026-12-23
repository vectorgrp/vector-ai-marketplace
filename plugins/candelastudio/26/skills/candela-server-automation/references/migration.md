# Desktop command line, `v23compat` and plug-ins

## Desktop command line for local trials

`CANdelaStudio.exe` runs under the personal licence. The desktop line of each command is in [commands.md](commands.md).

- A call with `/e`, `/plugin`, `/newEcu`, `/newVariant`, `/check` or an upgrade switch runs without the user interface and without dialogs. A bare CDD path, `/pool` and `/c 1` open the user interface.
- `/q 1` suppresses the extra console window; `/k` defaults to 1 (no wait for ENTER). Give `/g <log>` and read the log for the result.
- Booleans are true only for `1`, `on`, `true`; case matters.
- Desktop and server differ for the ODX import (Legacy against New Generic), the DTC import (desktop default `/h 0`, server always overwrites) and the INI file (server uses defaults unless `--ini-file` is given). See [problems.md](problems.md).

## Migrating old scripts

Rewrite `CANdelaStudio.exe /e ...` and v23 Server Edition lines with the table in [commands.md](commands.md): `/g` becomes `--log-file`, `/ini` becomes `--ini-file`, `/i` and `/o` become `-i` and `-o`.

Where a flow has no new command, prefix the old options: `candelastudio-se v23compat <old options>`. Flows reachable only this way on a Windows server: `docprops`, `doverview`, `services`, `vsg`, `rtf`, `textdiff`/`xhtmldiff`/`xlsxdiff`, `diogenes`, `importAttributes`, CDI import, the requirements flows `/e importRequirementsAndUpdate` and `/e updateRequirementsAndExport`.

`v23compat` takes everything after it as old options, including `--dry-run`: such a call acquires a licence, writes the output and is charged. Do not dry-run a `v23compat` line. Validate it as a desktop line under the personal licence, or as a real run after stating the cost and getting the user's confirmation.

## Plug-ins

`candelastudio-se --list-plugins` lists the installed plug-ins, without a licence ([examples.md](examples.md), E7). Unmarked names run with `run-plugin <name>`; names marked `(v23compat)` run only with `v23compat -plugin`.

- On Data Export a plug-in runs but cannot save the document.
- Two command-line plug-ins ship for the requirements CSV round trip: `RequirementsExport` and `RequirementsImport`. Options: `candelastudio-se run-plugin RequirementsExport --help`.
- A checker plug-in or the consistency check can veto ODX and DEXT export.
