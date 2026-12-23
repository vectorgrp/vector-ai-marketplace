# Glossary: pipeline terms to CANdela

| Persona term | CANdela term | Command-line handle |
|---|---|---|
| headless run, batch job | batch mode | `candelastudio-se <command>`; desktop `CANdelaStudio.exe /e ... /q 1` |
| floating or runner licence | CI Agent License | `--use-license`, `--total-retry-timeout`, `--retry-time` |
| pay per use, credits | CI Volume License, operation | one operation per successful command |
| read-only server, read-write server | Data Export variant, Data Exchange variant | column "Needs" in [commands.md](commands.md) |
| smoke test, preflight | preview | `--dry-run` (before the command), `--version` |
| convert the CDD to ODX | ODX Export, PDX | `export-odx --odx-version 220 --format pdx`; desktop `/e odx220 /x pdx` |
| ARXML, diag extract | AUTOSAR Diagnostic Extract (DEXT) | `export-dext`, `import-dext`; desktop `/e dext`, `/e dextImport` |
| PREEvision file | PVCDI | `import-pvcdi`, `export-pvcdi` |
| sync with the software components | SWC Sync | `import-from-swcs`; desktop `/e swcsync` |
| lint, validation stage | Consistency Check | `run-check` |
| extension, hook | Plug-in | `run-plugin`, `--list-plugins`, `v23compat -plugin` |
| old CLI, legacy flags | v23compat command line | `v23compat`; `CANdelaStudio.exe`; `/g` is now `--log-file`, `/ini` is `--ini-file` |
| ECU variant, ID, name | (diagnostic) Variant, Qualifier | `--variant-qualifier`, `--library-qualifier` |
| YAML model, as code | Diagnostics-as-Code | `export-as-code`, `discover-as-code`, `import-as-code` |

"Variant" has two meanings: the product variant of the licence (Data Export, Data Exchange) and the diagnostic Variant of an ECU (`--variant-qualifier`).
