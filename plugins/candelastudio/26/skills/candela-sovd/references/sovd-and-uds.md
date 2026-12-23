# SOVD and UDS in one document

## Two parallel trees

| UDS | SOVD |
|---|---|
| Diagnostic Class Template | SOVD Class Template |
| Diagnostic Class | SOVD Class |
| Diagnostic Instance | SOVD Instance |
| Service | Method |

Both kinds of class template sit in one `read_cdd` section: an SOVD one has `Method Templates:`, a diagnostic one `Service Templates:`. The tokens `currentData` and `storedData` occur in both, so tell them apart by that line. In the editor, SOVD classes sit in the tree node "Supported Diagnostic Classes" beside the UDS classes.

**Shared by both trees**: variants and libraries, state groups, target groups, environmental conditions, attributes, Vehicle System Groups, authorization, revision history. In the Vector SOVD template the state group `SOVD Lock` (`Semantic: sovdLock`) gates both UDS services and SOVD methods.

**Not shared: data types.** Only SOVD data types (`Plane: SOVD`) fit SOVD instances, only UDS data types fit DIDs. A file older than 25 turns each UDS data type used in an SOVD instance into a new SOVD data type on load; formula, procedure and multiplexer types become Any Value.

**No stored link** from an SOVD instance to a DID, routine or service: `SovdInstances` has no such field. The relation is computed in four places:

1. With "Supports SOVD", the editor's diagnostic class and instance views show a column "SOVD Method" that maps UDS services to SOVD methods. `read_cdd` does not print it.
2. SOVD OpenAPI Export 1.0 describes a UDS-only document for an ECU behind a Classic Diagnostic Adapter.
3. Export 2.0, for a document with "Supports SOVD", also maps UDS content: a routine becomes an operation with the diagnostic instance qualifier as `operation-identifier`; UDS data types become JSON types.
4. The DEXT export adds SOVD data to DIDs (data category from the class type), routines and UDS DTCs. Hand DEXT questions to `candela-autosar`.

## Native SOVD or UDS behind an adapter

The user asks "add SOVD to my UDS document". Two ways, decide with the user:

- **UDS behind a Classic Diagnostic Adapter**: the ECU stays UDS; an adapter in the SOVD server maps HTTP to UDS. The document needs no SOVD content; Export 1.0 writes the OpenAPI file. A DID, routine or DTC stays with `candela-author`.
- **Native SOVD**: the document needs "Supports SOVD". `write_cdd` cannot set it; on a document without it every SOVD write answers `SOVD_NOT_SUPPORTED` "this document does not support SOVD, so it holds no SOVD data types; enable SOVD support in the document first". The user sets the property in the editor (Expert View, document properties), or starts from the Vector SOVD template. Unchecking it later deletes all SOVD data.

Check first: `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` prints `Document features: ... SOVD yes|no`. `ABS_ESP-Example.cdd` reads `SOVD no`.

## How the standard maps UDS (ASAM SOVD V1.0.0, chapter 7)

Use this to explain what an adapter or Export 2.0 makes of UDS content:

- $22 becomes a data resource, one per DID; $2E a PUT on it or a configuration (7.4).
- $19 and $14 become the `faults` collection, each DTC one fault (7.5). Snapshot and extended data are both one free-form `environment_data`.
- $2F and $31 become an operation; all services on one identifier collapse into one (7.6.1). $11 becomes the operation `ecureset` (7.6.2).
- $10, $27, $28, $85 become the modes `session`, `security`, `comm-ctrl`, `dtcsetting` (7.3). $3E stays inside the adapter.
- $23, $24, $2A, $2C, $34 to $38, $84, $86 have no SOVD form.

The standard gives no rule for deriving ids or names from DIDs, routines or DTCs; the export's ids are CANdelaStudio's choice. AUTOSAR_AP_EXP_SOVD R24-11 (3.1, 3.2.5) maps the same way: DID to data or configuration, routine to operation, DTC to fault.

## The Vector SOVD template looks like UDS

`Vector_SOVD_26.cddt` reads `Protocol Standard: UDS` and carries 123 protocol services, one UDS fault memory service and one DID (`0x0400`). It has 14 class templates, among them the SOVD fault memory (`Spec: sovdFaultMemory`); 40 of its 159 data types have `Plane: SOVD`. Its UDS fault memory service `PrimaryFaultMemory` ships with `Activated: no`; activating it conflicts with the SOVD fault memory: [fault-memory.md](fault-memory.md).
