# Further recipes

Each MCP recipe starts with `use_candela`. Command-line options change between versions: read `--help` of the command before building a call. A real export, import or sync consumes a licence and changes or creates files: state what it does and run it only after the user confirms.

## Export one DEXT

Trigger: "export the DEXT", "generate the diagnostic extract".

1. Recipe 1 of the skill: platform and version set, definitions present.
2. Ask which Variant to export: a DEXT holds one Variant. Read its qualifier with `read_cdd`.
3. Set "AUTOSAR Version" explicitly if it is empty (Recipe 3).
4. For the round trip with SWC types, the user may want "Store exported DEXT paths": it writes `DEXT_Ref` into a modified copy of the CDD and needs `--modified-file` ([examples.md](examples.md) 8).
5. Adaptive with SOVD data: `--include-sovd-data true`.
6. Check the call with `--dry-run`, then run it after the user confirms.

Done when the user has the call, the dry run passed, and the Variant and version of the DEXT are named.

## Import one DEXT

Trigger: "import this DEXT from PREEvision / another tool".

1. Check that the file holds exactly one contribution set of ECU or software-cluster scope and that its references resolve; the import creates missing Attributes itself.
2. Import into a new output file and `compare_cdd` it against the input. What the import changes (deactivated services, deleted functions) is on the help page `30-features/import/import-from-autosar-dext`.
3. Read `import-dext --help` for the options; run the real import only after the user confirms.

Done when the user has the list of differences.

## A missing Attribute definition

Trigger: `no such attribute` on a write, or Recipe 1 names a missing definition.

1. Prefer the document switch: File | Properties | Document Info, "Supports AUTOSAR", creates most definitions. The user sets it in the editor.
2. For a definition the switch does not create, the source is the Vector UDS template. Creating it through `write_cdd` needs `expertView` and changes the document's definitions: describe the definition (Qualifier, object type, type, default) and ask the user before writing it. The grammar comes from `write_cdd guidanceFor "Default Attribute Definitions"`.
3. Set the value as in Recipe 3.

Done when the re-read shows the definition and the value, or the user chose to add it in the editor.

## Round trip with DaVinci Developer over SWC types

1. Export the DEXT with "Store exported DEXT paths", so `DEXT_Ref` lands in the CDD.
2. The SWC types come back from DaVinci Developer. The sync matches each element by a SyncID: the instance ref for a System Extract, `DEXT_Ref` in the first round with SWC types, `ASR_UUID` as fallback, `RequirementsId` in requirement-based documents.
3. Sync as in Recipe 5. Unmatched elements are mapped in wizard step 4, or on the command line by a YAML file passed with `--sync-information-file`; its format is on the help page `30-features/import/swc-sync-mapping-via-command-line`.

## Reading an instance reference

`ASR_SWC_DataElement_Ref` holds the parts `CRCR:`, `CCR:`, `CPR:` and `TDPR:`; `ASR_SWC_ServiceDependency_Ref` holds `RCR:`, `CSCPR:` and `TSSDR:`. Split the value at the separators and read each part as an AUTOSAR path. The value of [examples.md](examples.md) 2, split at `\r\n`:

```
CRCR:/System/System/DoorEcuComp
CCR:/SoftwareTypes/ComponentTypes/DoorEcuComp/DoorFunctions
...
CPR:/SoftwareTypes/ComponentTypes/VehicleOperatingInformation/Odometer
TDPR:/SoftwareTypes/Interfaces/Odometer/Odometer
```

The meaning of each part is on the help page `30-features/autosar/attributes-for-autosar-diagnostic-extract-export`.

## Where a Dem property comes from

Trigger: "where does this debounce / operation cycle / aging / indicator come from".

1. Read `Events` (if the document supports Events) or `Dtcs` with depths `Data` and `Attributes`; the fault memory instance Attributes with `FaultMemoryServices`.
   - What the variant defines (debounce algorithms, operation cycles, indicators, event functions): `read_cdd fileName=<cdd> variantName=<exported variant> regex="" entityTypes=["Events"] depths=["Data"] limitLines=3000`.
   - An `Events` read whose `regex` matches nothing prints every heading empty (`Debounce Algorithms:` with no rows) instead of `No matches in:`. Empty headings under a `regex` mean "no match", not "none defined": `regex="Debounce"` matches nothing, `regex="Qualifier: Middle"` shows the algorithm Middle.
   - An event that references no algorithm: report "defined in the variant, not referenced by this event", and the way to DEM debouncing: assign one of the variant's algorithms to the event (candela-author).
2. Without "Supports Events" the AUTOSAR events are derived from DTC properties by a convention that depends on the document's "Diagnostics based on" setting; undefined values are filled by heuristics.
3. The table of DTC properties against Dem parameters is on the help page `15-procedures/autosar/how-to-configure-fault-memory-using-candelastudio`.

## AUTOSAR Adaptive

- One ECU Attribute, "AUTOSAR Type", switches the platform; switching resets the version.
- The dialogs keep Classic terms: "ECU" stands for the software cluster.
- Adaptive only: diagnostic addresses from the DoIP communication parameters, SOVD data in the export, `SOVD_Component_Qualifier`, `RespMaxNumRespPend`. The mapping information and SOVD elements live in the manifest.
- The help records no SWC sync for Adaptive; it names the PREEvision data interchange as the path. Writing the SOVD content itself belongs to `candela-sovd`.
