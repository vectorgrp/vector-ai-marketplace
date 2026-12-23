# Executed examples

Each call ran on Server Edition 26 against copies of the shipped examples (`C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples`) in a folder `examples/`; outputs go to `out/`. Lines cut from the output are shown as `...`, among them the "Plug-in '...' successfully loaded" lines and the first line `Log level is set to "info"` that `--verbose` prints. None of these calls counts an operation.

## E1 "Which Server Edition is on the agent?"

```
candelastudio-se --version
26 Beta42 (Build 26.0.42)
```

Exit 0. The first preflight step.

## E2 "Convert the ABS CDD to PDX each night."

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

Exit 0; without `--verbose` no output at all. A real run adds the licence check (Data Export suffices), loading and checking the document, the PDX file: 1 operation.

## E3 "Nightly: import PVCDI, then export ODX."

```
candelastudio-se --dry-run --verbose import-pvcdi -i examples/ABS_ESP-Example.cdd --import-file examples/SampleRequirements.csv -o out/ABS_ESP-imported.cdd --log-file out/ex.log
Dry run mode. Command import-pvcdi would run with options:
...
ImportFilePath: examples/SampleRequirements.csv
...
InstanceAndServiceUpdate: <not given, taken from the ECU attributes>
...
```

Exit 0, although the import file is a CSV (`Import\SampleRequirements.csv` of the shipped examples): the dry run does not read it. A real run needs Data Exchange or fails, imports, saves the CDD: 1 operation. E2 on the saved CDD is the second.

## E4 "Why did the stage fail?"

```
candelastudio-se --dry-run export-odx -i examples/Missing.cdd -o out/x.pdx --log-file out/ex.log
--input-file: File does not exist: examples/Missing.cdd
Run with --help or --help-all for more information.
```

Printed on stderr, exit 1, no error line in the log. A real run fails the same way and is not counted.

## E5 "The dry run was green."

```
candelastudio-se --dry-run --verbose export-dext -i examples/ABS_ESP-Example.cdd -o Z:/no/such/dir/out.arxml --variant-qualifier NoSuchVariant
Dry run mode. Command export-dext would run with options:
...
Variant: NoSuchVariant
...
Output: Z:/no/such/dir/out.arxml
...
```

Exit 0. A real run would fail on the Variant or the folder.

## E6 "Sync the routines of the Door ECU on every build."

```
candelastudio-se --dry-run --verbose import-from-swcs -i "examples/SWC_Sync/2 SwcTypes/CddBeforeSync/1 NoSyncIdFound/Door.cdd" --import-file "examples/SWC_Sync/2 SwcTypes/Arxml/1 NoSyncIdFound/5 Routines/WindowControl.arxml" -o out/Door-synced.cdd --log-file out/ex.log
--variant-qualifier or --library-qualifier is required!
```

Exit 1. With `--variant-qualifier BaseVariant --swc-sync-diag-filter Routines` added: exit 0, and the echo shows `VariantQualifier: BaseVariant` and `SwcSyncDiagFilter: Routines`. A real run needs Data Exchange, syncs and saves the CDD: 1 operation.

## E7 "Which plug-ins can the server run?"

```
candelastudio-se --list-plugins
CleanupForVFlash (v23compat)
...
RequirementsExport
RequirementsImport
...
TemplateVerification (v23compat)
```

Exit 0, no licence needed. The list depends on the installation. Unmarked names run with `run-plugin <name>`; `(v23compat)` ones only with `v23compat -plugin`.

## E8 "What can I import from this YAML?"

A hand-written 21-line YAML file with one DID:

```
candelastudio-se discover-as-code --import-file examples/dac-simple.yaml --log-file out/ex.log
...
How to specify:              Type/Element (in ECU Context):
...
dids                         (1 DID)
did:Braking                  DID 0x1234 "Braking" (example)
```

Exit 0, no licence needed. A real `import-as-code --element did:Braking` adds the DID to a CDD: 1 operation.

## E9 "Preflight ODX and DEXT for all ECUs."

A PowerShell loop over `ABS_ESP-Example.cdd`, `Door.cdd` and `Light.cdd` and the steps `export-odx` and `export-dext`, with the body `& $se --dry-run $step[0] -i $cdd -o $step[1] --log-file "out\$ecu.log"` and a check of `$LASTEXITCODE`:

```
export-odx   ABS_ESP-Example  exit=0
export-dext  ABS_ESP-Example  exit=0
...
dry-run failures: 0; a real run is 6 operations
```

A real run adds 6 licence checks and 6 output files: 6 operations on a Volume License, none counted on an Agent License.
