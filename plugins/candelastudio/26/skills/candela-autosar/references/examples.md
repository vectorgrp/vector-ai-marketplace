# Executed examples

Every call below ran against the shipped examples in `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples`; the output is the real one, shortened only where `...` stands. `<door>` is `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples\SWC_Sync\3 CddBeforeSync\Door.cdd`. Each MCP session started with `use_candela`; `write_cdd` ran in prepare mode, its default, so the file stayed untouched. The command lines ran with `candelastudio-se` 26 from a folder that holds a copy of the Examples folder as `examples`.

## 1. "Which AUTOSAR platform and version is this CDD set to?"

`read_cdd {"fileName":"<door>","regex":"AUTOSAR (Type|Version)","entityTypes":["Metadata"],"depths":["Data","Attributes"],"filterStrategy":"SlimHierarchy","limitLines":40}`
```
    Attributes: 
      - Name: AUTOSAR Type
        Value: Classic
      - Name: AUTOSAR Version
        Value: 21-11
```
With depths `["Attributes"]` alone the answer is `Not read because a depth was not requested: Document Metadata (needs depths: Data), ...`.

## 2. "Show me what DID Odometer carries for code generation."

`read_cdd {"fileName":"<door>","regex":"ASR|Autosar|Instance Type|RequirementsId","entityTypes":["Dids"],"depths":["Data","Attributes"],"filterStrategy":"SlimHierarchy","limitLines":80}`
```
DIDs:
  - Id: 0x0100
    Name: Odometer
    ...
      - Read (22 01 00) -> (62 01 00 [Data])
        ...
          - Name: Service Relevant for Autosar
            Value: 1
    Structure [Data]: 
      - Type: Odometer
        ...
          - Name: ASR SWC DataElement Ref
            Value: "CRCR:/System/System/DoorEcuComp\r\nCCR:/SoftwareTypes/ComponentTypes/DoorEcuComp/DoorFunctions\r\n...\r\nCPR:/SoftwareTypes/ComponentTypes/VehicleOperatingInformation/Odometer\r\nTDPR:/SoftwareTypes/Interfaces/Odometer/Odometer"
    ...
      - Name: ASR3 Legacy Combine DID
        Value: 0
```

## 3. "List the Attribute definitions of category DEXT."

`read_cdd {"fileName":"<door>","regex":"Category Qualifier: DEXT$","entityTypes":["DefaultAttributeDefinitions"],"depths":[],"limitLines":60}`
```
Default Attribute Definitions:
  Diag Instance:
    - Qualifier: ASR3_Legacy_Combine_DID
      Name: ASR3 Legacy Combine DID
      Description: If non-zero, DEXT export creates one element for the entire DID described in the Diagnostic Instance. ...
      ...
    - Qualifier: ASR3_Legacy_Combine_Routine
      ...
```
The same call with `Category Qualifier: Autosar$` matches 39 definitions and is cut at `limitLines`.

## 4. "Export DID Odometer as one byte array."

`write_cdd {"fileName":"<door>","yamlPatch":"DIDs:\n  - Qualifier: Odometer\n    Attributes:\n      - Name: ASR3 Legacy Combine DID\n        Value: 1\n"}`
```
affectedQualifiers: Odometer
sectionCounts: DIDs=1
tempPath: C:\Users\...\Temp\CANdelaStudioMcp\55288-1\Door.cdd
message: Applied to Base Variant.
Modified DIDs: Odometer.
Prepared modified temp for mode=prepare; inspect it with read_cdd(tempPath). The target file was not modified. ...
```
`read_cdd` of the `tempPath` shows `Value: 1` at Odometer and `0` at TimeStamp. The entry is also accepted with the Qualifier in place of the name, `Name: ASR3_Legacy_Combine_DID`. `Inherit: yes` in place of `Value:` removes an override.

## 5. "Set the export to R23-11 and big endian by default."

`write_cdd {"fileName":"<door>","yamlPatch":"Document Metadata:\n  - Qualifier: Door\n    Attributes:\n      - Name: AUTOSAR Version\n        Value: 23-11\n      - Name: Default Endianess\n        Value: Motorola\n"}`
```
affectedQualifiers: Door
sectionCounts: Document Metadata=1
tempPath: C:\Users\...\Temp\CANdelaStudioMcp\38000-2\Door.cdd
message: Applied to Base Variant.
Modified Document Metadata: Door.
```
The entry is addressed by the ECU Qualifier: `Qualifier: ECU` gives `errorCode: UNRESOLVED_QUALIFIER`. `Value: BigEndian` gives `errorCode: INVALID_VALUE`, `message: 'BigEndian' is not a valid value for attribute 'Default Endianess'`. An Attribute without a definition gives `errorCode: NOT_WRITABLE_FIELD`, `message: no such attribute 'DEXT_Ref' on 'Odometer'`.

## 6. "Which objects are already linked to SWC ports?"

`read_cdd {"fileName":"<door>","regex":"(CRCR|RCR):","entityTypes":["Dids","Routines","Iocontrols","Events","Dtcs"],"depths":["Data","Attributes"],"filterStrategy":"SlimHierarchy","limitLines":60}`

The answer lists the two DIDs, each linked data object reduced to its `ASR SWC DataElement Ref` line, then `DTCs in Primary Fault Memory:`, the cut `... (capped at 60 lines by limitLines; 55 lines omitted - tighten regex/entityTypes/depths, or SlimHierarchy)` and the trailer `No matches in: Routines, IO Controls, DTC Record Templates, DtcPool`.

## 7. "Sync the door system extract into my CDD: check the call first."

`candelastudio-se import-from-swcs -i "examples/SWC_Sync/1 SystemExtract/BeforeSyncCdd/1 NoSyncIdFound/Door.cdd" --import-file "examples/SWC_Sync/1 SystemExtract/Arxml/1 NoSyncIdFound/DoorSystem.arxml" --variant-qualifier Base_Variant -o out/Door-synced.cdd --dry-run --verbose`
```
Dry run mode. Command import-from-swcs would run with options:
Input: examples/SWC_Sync/1 SystemExtract/BeforeSyncCdd/1 NoSyncIdFound/Door.cdd
Output: out/Door-synced.cdd
ImportFilePath: examples/SWC_Sync/1 SystemExtract/Arxml/1 NoSyncIdFound/DoorSystem.arxml
VariantQualifier: Base_Variant
...
```
Exit code 0, no output file. Without `--variant-qualifier`: `--variant-qualifier or --library-qualifier is required!`, exit code 1. `--variant-qualifier NoSuchVariant` and the filter `Routines,Bogus` both pass the dry run, so read the qualifier with `read_cdd` first: an unknown `variantName` answers `Available Variants: - Base Variant (qualifier: Base_Variant)`.

"What did the sync change", shown on two shipped states before and after a sync:
`compare_cdd {"fileNameA":"<ex>\SWC_Sync\1 SystemExtract\BeforeSyncCdd\1 NoSyncIdFound\Door.cdd","fileNameB":"<ex>\SWC_Sync\1 SystemExtract\BeforeSyncCdd\2 SyncIdFound\1 InstanceRef\Door.cdd","limitLines":30}`, with `<ex>` = `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples`, answers `15 differences (2 only left, 12 only right, 1 changed)` and lists them, for example `- Diag Class: Routines / 'Routines'   (only right)`.

## 8. "Export the DEXT and keep the DEXT paths for the round trip."

`candelastudio-se export-dext -i "examples/SWC_Sync/3 CddBeforeSync/Door.cdd" -o out/Door.arxml --store-exported-dext-paths --dry-run -v` answers `--store-exported-dext-paths requires --modified-file`, exit code 1. With `--modified-file out/Door-with-dextrefs.cdd` added:
```
Dry run mode. Command export-dext would run with options:
Input: examples/SWC_Sync/3 CddBeforeSync/Door.cdd
...
StoreExportedDextPaths: 1
IncludeSovdData: 0
Output: out/Door.arxml
Modified File: out/Door-with-dextrefs.cdd
```
