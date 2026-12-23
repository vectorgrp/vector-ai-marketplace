# What is supported and what not

## Supported

- **Standards**: ASAM SOVD V1.0.0, ISO 17978 (draft); AUTOSAR Adaptive R22-11 and R23-11; DEXT export from AUTOSAR 28.1.0. OpenAPI Export 1.0 writes SOVD 1.1 since CANdelaStudio 24 P10 and 25 SP1.
- **Versions**: SOVD authoring since 23; SOVD data types, Operations, PUT capabilities and optional data objects since 25; SOVD Fault Memory, SOVD data in Template and Document Data Upgrade, identifying patterns and the requirements plug-ins since 26.
- **Class types**: Identification Data, Current Data, Stored Data, System Info, Operation, Config Parameter, Config BulkData, Update, Bulk Data, Log, Fault Memory. `Spec` tokens in [glossary.md](glossary.md).
- **HTTP methods**: GET, PUT, POST, DELETE. `PATCH` is refused: "'PATCH' is not an HTTP method ...; one of GET | PUT | POST | DELETE". ASAM SOVD V1.0.0 (4.1) uses the same four.
- **Data type kinds**: string, integer32_signed, integer32_unsigned, integer64_signed, integer64_unsigned, float32, float64, boolean, enum_text, enum_int, any, packet, array.
- **MCP read**: SOVD instances, class templates, data types, fault memory DTCs.
- **MCP write**: `SovdInstances`; `Data Types` with `Plane: SOVD`; `Class Templates` (Expert View); `Variants` / `SOVD Classes`; the DTC block of an SOVD fault memory with snapshot records and SOVD snapshot data; events mapped to its DTCs.
- **Exports** (editor and command line, no MCP tool): SOVD OpenAPI (JSON) per variant from the editor, the desktop command line and `candelastudio-se export-sovd`, also in the Data Export variant and on Linux. DEXT with SOVD data for AUTOSAR Adaptive; SOVD Operations in it since AUTOSAR 25-11, as special data groups for 24-11.

## Not supported

- UDS data types in SOVD instances, and SOVD data types in UDS rows.
- Conversions (linear, formula, table) on SOVD data types: values travel as JSON, interpreted.
- SOVD content without the document property "Supports SOVD"; setting that property through `write_cdd`.
- Components other than proxy components, and primitives other than Request and Positive Response: no error response is modelled. Error bodies are generic types of the API (ASAM SOVD V1.0.0, 4.6.2), nothing an author models.
- Free-text class types through `write_cdd` (`INVALID_VALUE` for `Spec: modes`); the editor allows them since 24.
- In the OpenAPI export of UDS content: multiplexers, BCD and UTF-16, integer lengths other than 8, 16, 32, 64 bit, fields of integers and computed conversions all become `AnyValue`. The export takes a variant, not a library.
- Fault memory: active UDS and active SOVD fault memories in one variant (SOVD-FMT-001); a DTC pool for an SOVD fault memory; "Standard DTC Properties".
- Through `write_cdd`: Unit, display format and value range of an SOVD type; the "Is optional" flag of a data object (the read prints no such line either); a class template's Description; a method's Name and Semantics.
- In headless mode: consistency check, exports, upgrades.

## Compared with ASAM SOVD V1.0.0

- No class type exists for `modes` (`session`, `security`, `comm-ctrl`, `dtcsetting`; ASAM 6.10.1, 7.3) or for data groups (6.7.2.2).
- Locks: in the standard a client creates a lock at run time; a path only declares that it needs one (ASAM 6.11.1, 5.2.3). In CANdela that is the state group with `Semantic: sovdLock`.
- Data-lists, executions and locks are temporary and appear in no capability description (ASAM 4.3.2), so nothing is missing for them.
- The standard expresses a multiplexer as `oneOf` with a discriminator and a unit as `x-sovd-unit` (ASAM 4.8, 4.5.2); the export of UDS content writes `AnyValue` for a multiplexer.
- The standard puts all variants into one capability description (`x-sovd-applicability`, ASAM 5.4); CANdelaStudio exports one variant per file.
