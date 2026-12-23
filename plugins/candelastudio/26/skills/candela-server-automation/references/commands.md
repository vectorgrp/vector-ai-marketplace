# Commands: licence, Linux, cost, desktop equivalent

Needs: DX = Data Exchange only, DE = Data Export suffices. A Volume License behaves as Data Exchange. Ops = operations a successful run counts on a Volume License; a failed run is not counted. The desktop column is the syntax of the desktop command line for a local trial (see [migration.md](migration.md)); options common to all desktop lines: `/g <log>`, `/u <doc language>`, `/q 1`, `/ini <file>`. Exact options: `candelastudio-se <command> --help`.

| Command | Needs | Linux | Ops | Desktop `CANdelaStudio.exe` equivalent |
|---|---|---|---|---|
| `--help`, `--help-all`, `--version`, `--dry-run`, `--list-plugins` | none | yes | 0 | `/?`, `/version` |
| `discover-as-code` | none | yes | 0 | none |
| `export-odx` | DE | yes | 1 | `/e odx220 /x pdx /i in.cdd /o out.pdx [/v q1;q2] [/a tg] [/ecuPrfx 1]` |
| `export-dext` | DE; `--store-exported-dext-paths` DX | yes | 1 | `/e dext /i in.cdd /o out.arxml [/v q] [/storeDextPaths 1]` |
| `export-dtcs`, `export-dtcs-to-xlsx` | DE | yes | 1 | `/e DTC /i in.cdd /o out.xlsx /v q` (xlsx only) |
| `export-pvcdi` | DE | yes | 1 | `/e pvcdiExport /i in.cdd /o out.pvcdi [/v q \| /lib q]` |
| `export-sovd` | DE | yes | 1 | `/e sovd /i in.cdd /o out.json /v q` |
| `export-mdx` | DE | **no** | 1 | `/e mdx /i in.cdd /o out.mdx /v q` |
| `export-as-code` | treat as DE | yes | 1 | none |
| `report-html` | DE | yes, from version 26; needs `--fix-string-language` | 1 | `/e html /i in.cdd /o out.html [/v q] [/p vsg] [/t lang]` |
| `run-check` | DE; `--apply-default-solving-actions` DX | yes | 1 | `/i in.cdd /check 1 /e odx220 /g log`: the editor's consistency check for ODX 2.2.0, no export; the help calls it a fundamental check and names the ODX export for the detailed one |
| `run-plugin <plug-in>` | DE, but then cannot save the document | yes | 1 | `/i in.cdd /o out.cdd /plugin "<name>"` |
| `import-pvcdi` | DX | yes | 1 | `/e pvcdiImport /r target.cdd /i in.pvcdi /o out.cdd [/v q \| /lib q] [/deact 1]` |
| `import-odx` | DX | yes | 1 | none: desktop `/e import /fullEcu 1` runs the Legacy ODX Import, `import-odx` the New Generic one |
| `import-dext` | DX | yes | 1 | `/e dextImport /r target.cdd /i in.arxml /o out.cdd [/v q \| /lib q] [/deact 1] [/delfunc 1]` |
| `import-dtcs`, `import-dtcs-from-excel` | DX | yes | 1 | `/e import /fullEcu 0 /d 1 /h 1 /r target.cdd /i dtcs.xlsx /o out.cdd` |
| `import-from-swcs` | DX | yes | 1 | `/e swcsync /r target.cdd /i a.arxml;b.arxml /o out.cdd [/v q \| /lib q] [/swcSyncDiagFilter dids;routines]` |
| `import-as-code` | treat as DX | yes | 1 | none |
| `new-document` | DX | yes | 1 | `/newEcu <name> /r template.cddt /o out.cdd` |
| `new-variant` | DX | yes | 1 | `/i in.cdd /o out.cdd /v <basis> /newVariant <name>` |
| `upgrade-template-data` | DX | yes | 1 | `/templateDataUpgrade /template new.cddt /i in.cdd /o out.cdd` |
| `upgrade-document-data-selective` | DX | yes | 1 | `/documentDataUpgrade /template src /xmlPatch p.xml /i in.cdd /o out.cdd [/v q]` |
| `upgrade-document-data` | DX | yes | 1 | none |
| `get-diagnostic-instances` | DX | yes | 1 | `/plugin MultiOemSupportCmdLine /s src /sl q /i target /il q /o out` (plug-in must be installed) |
| `set-ecu-name`, `set-ecu-attribute`, `set-interface-supported`, `set-com-param-value`, `set-variant-identification-pattern`, `new-library`, `new-author`, `new-revision` | DX | yes | 1 each | none |
| `sort-all-diagnostic-instances-by-identifier`, `set-state-group-service-execution`, `set-addressing` | DX | yes | 1 each | none |
| `reset-overwritten-attribute-values-equal-default` | treat as DX | check on the agent | 1 | none |
| `v23compat <old options>` | DE or DX, as the old option demands | yes, with gaps ([Linux agents and containers](#linux-agents-and-containers)) | 1 | the same options without `v23compat` |

Rules that hold for all commands:

- Every command reads `-i` and writes `-o`; the input is never changed in place. Import commands too: `import-pvcdi` without `-o` is incomplete. In the installed help (`30-features/candelastudio-editor/command-line-v24`) `-o --output-file` is the last row of the option table of `import-pvcdi` and of `export-odx`, so read the table to its end. Modifying options that save a second file need their own output option, such as `--modified-file out.cdd`.
- Commands and `--long-options` are case sensitive.
- `-v` is `--verbose` globally, but `--variant` inside `run-plugin RequirementsExport`.
- `export-odx` always includes the Base Variant. `-L` must name a completely translated language; pin it in pipelines.
- Relative paths resolve against the working directory.
- Options that name a Variant or Library (`--variant-qualifier`, `--library-qualifier`) take its Qualifier, not its display name.
- In version 26 `run-check -o` is mandatory and `--list-plugins` is an option (in some documentation `list-plugins` is a command). Check `<command> --help` of the installed version; options also differ by version (`--use-license` since 25, `--list-plugins` after 25 SP2).

## Linux agents and containers

- One installation per machine, as `.deb` packages; tested on Ubuntu 22.04.
- `v23compat` on Linux does not run MDX, DTC, Diogenes, DocProps, the three diff exports, the generic import, or any report other than HTML. These log `This export is not supported in CANdelaStudio Server edition for Linux.`
- Set the locale to "C" for `export-dext`; otherwise decimals may be truncated.
- A dry run does not check Linux support. Before moving a step to Linux, check its row in the table above.

## Stamping, new documents, upgrades, Diagnostics-as-Code

These commands change or create a document; the table gives licence and operations.

- Stamping in CI: `new-revision`, `new-author`, `set-ecu-name`, `set-ecu-attribute`, `set-com-param-value`, `set-interface-supported`, `set-variant-identification-pattern`, `set-addressing`, `set-state-group-service-execution`, `sort-all-diagnostic-instances-by-identifier`.
- New documents and Variants: `new-document` from a template (`.cddt`); `new-variant` from a basis Variant; `new-library`.
- Rolling a new template over a fleet: `upgrade-template-data` takes the template data of a new `.cddt`; `upgrade-document-data-selective` applies an XML patch file of selected changes; `upgrade-document-data` is the full document data upgrade. Options and the patch file format: `candelastudio-se <command> --help`.
- Diagnostics-as-Code: `discover-as-code --import-file <file.yaml>` lists what a YAML or JSON file offers, without a licence ([examples.md](examples.md), E8); `import-as-code --element <element>` adds the named elements to a CDD; `export-as-code` writes the document as code. The import file must end in `.yaml` or `.json`.
