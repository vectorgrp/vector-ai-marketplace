# Everyday problems and edge cases

## Problems as the developer phrases them

| Problem | Cause | Solution | Tool |
|---|---|---|---|
| "DcmDspData for DID 0x0101 is missing in my DEXT" | The service carries "Service Relevant for Autosar" = 0 or false; another Variant was exported; a Reserved data object at the end of a DID has no DEXT form | Read the DID with its Attributes, compare with the Variant that was exported | `read_cdd` `Dids`, depths `Data`, `Attributes` |
| "The DEXT has no service data mapping, I map every port by hand" | The reference Attributes are empty: the sync was not run, or found no SyncID | List what is linked (Recipe 4), then sync | `read_cdd` regex `(CRCR\|RCR):`; SWC sync |
| "Which AUTOSAR release does the export write?" | ECU Attribute "AUTOSAR Version"; empty means the newest version the installed export knows | Read it, set it explicitly | `read_cdd` `Metadata`; `write_cdd` `Document Metadata` ([examples.md](examples.md) 5) |
| "The write says: no such attribute" | The definition does not exist at that object type in this document | See "A missing Attribute definition" in [recipes.md](recipes.md) | `read_cdd` `DefaultAttributeDefinitions` |
| "Sync ran, but my new routine did not arrive" | No SyncID matched and nothing told the sync what to create; a YAML item without a usable `sync-id` is skipped with a warning. In requirement-based documents no routine instance carries the matching `Instance_Type` | Map it in wizard step 4, or pass `--sync-information-file` | `import-from-swcs` |
| "Sync overwrote what I changed in the CDD" | By design: synced objects are overwritten, also in a locked Variant, and there is no undo | Sync into a new file, compare before accepting | `-o` to a new file; `compare_cdd` |
| "P2 and P2* in the generated Dcm are not what the CDD shows" | The State Attributes `P2Time`, `P2ExTime` win over the constants in the session response; with neither, a default applies that depends on the manufacturer setting | Set the State Attributes | `read_cdd` `States`; `write_cdd` `State Groups` |
| "SHORT-NAME starts with INVALID_SHORTNAME" | The Qualifier starts with an underscore | Rename the Qualifier: hand over to `candela-author` | `read_cdd` |
| "My uint32 DID arrives as a byte array" | The export turns integers above 2 bytes into `uint8` arrays | Expected; routines keep their type | none |
| "No DiagnosticProtocol in the DEXT" | `DiagnosticConnectionRef` of the interface is empty; the export writes a DiagnosticProtocol only for an interface where it is set | Set `Value:` of the communication parameter `DiagnosticConnectionRef` at each interface that shall become a protocol, to the AUTOSAR path of the TP connection in the ECU extract. Ask the user for the path: the CDD does not hold it. A value edit needs no Expert View | `read_cdd` `CommunicationParameters`; `write_cdd` `Communication Parameters` |
| "The dry run passed, the real run failed" | `--dry-run` checks options and that input files exist, nothing in them | Check the variant qualifier with `read_cdd` first | command line |

## Write errors

From `write_cdd` in prepare mode:

- `errorCode: UNRESOLVED_QUALIFIER`: `Document Metadata` is addressed by the ECU Qualifier (for example `Door`), not by `ECU`.
- `errorCode: INVALID_VALUE`, `message: 'BigEndian' is not a valid value for attribute 'Default Endianess'`: use an enum symbol of the definition (`Motorola`).
- `errorCode: NOT_WRITABLE_FIELD`, `message: no such attribute 'DEXT_Ref' on 'Odometer'`: the definition is missing.
- `errorCode: LOCKED_BY_RIGHTS`: creating a definition needs `expertView`.

## Edge cases

- **Qualifier spelling.** Documents and help pages spell the platform Attributes differently (`AUTOSAR_Type`, `Autosar_Type`, `AutosarVersion`). The export is case sensitive: read the Qualifier from the document, never assume it.
- **"Autosar " category.** The category with a trailing blank holds interface parameters; they are communication parameters, written through `Communication Parameters`.
- **`ServiceRelevantForAutosar` type.** In the shipped CDDs it is an Unsigned with default 1 and the description "Set 0 to make DEXT Export skip the Service"; the help recommends an Enum with false and true. Read the definition before writing.
- **Reference format.** The parts of an `ASR_SWC_*_Ref` are separated by single blanks. The shipped `3 CddBeforeSync\Door.cdd` stores CR LF between them (`\r\n` in `read_cdd`), the `2 SyncIdFound` CDDs store blanks.
- **Event or DTC.** The service dependency of an event sits at the Event or at the DTC, depending on "Supports Events"; DTC Attributes sit in the bucket `Record`. Read both before concluding a link is missing.
- **Shared instances.** A sync can change instances that several Variants share. Multi-instantiated SWCs become separate CANdela objects that may drift apart; `MultiInstantiationOf` and the AUTOSAR consistency check guard this.
- **Store exported DEXT paths** writes `DEXT_Ref` into the CDD, so the export modifies the document: `--store-exported-dext-paths` requires `--modified-file` and is not available with a Data Export licence.
- **`--include-sovd-data`** takes a value: `--include-sovd-data true`.
- **Partial export** of one class or instance leaves out access permissions and deactivated instances, and an older export module silently exports the whole Variant.
- **DEXT import** needs exactly one contribution set of ECU or software-cluster scope with all references resolvable, and creates missing Attributes itself. "Import from an AUTOSAR file" under "DTCs and Data" reads a network description, not SWCs.
- **Empty values.** `read_cdd` cannot search for an empty Attribute value: list the linked objects and subtract (Recipe 4).
- **No MCP tool** exports a DEXT, imports one or runs a sync. These are command-line calls and need a licence.
