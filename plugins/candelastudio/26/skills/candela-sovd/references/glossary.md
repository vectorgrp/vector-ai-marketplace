# SOVD glossary

Left: what the user says (SOVD, REST, ASAM SOVD V1.0.0 chapters 4 to 6). Middle: the CANdela term. Right: the MCP or command-line handle.

| SOVD / REST term | CANdela term | MCP handle |
|---|---|---|
| Entity (Component, App, nested by `subcomponents`), entity path | ECU with attributes "SOVD Entity Type", "SOVD Parent Entity Path" | ECU `Qualifier` in `Document Metadata`; attributes `SOVD_Entity_Type`, `SOVD_Parent_Entity_Path` |
| Resource collection (data, configurations, operations, faults, bulk-data, updates) and the single resource logs; data category | SOVD Class Template with a Class Type; SOVD Class in a variant | `entityTypes=["ClassTemplates"]`, `Spec:` token; `Variants:` / `SOVD Classes:` / `Supported` |
| Resource; data-id, operation-id, configuration-id, category | SOVD Instance (Name, Qualifier) | `entityTypes=["SovdInstances"]`; section `SovdInstances:`, key `Qualifier`; `SOVD Class` on a create |
| REST method on a resource | Used SOVD Method (template), Method (instance) | `Method Templates:` rows, create-only `HTTP Method`; `Methods:` rows, `Supported`, `Activated` |
| Request body, response body | Proxy component, Combined Proxy Component, telegram table | `Request Components:`, `Response Components:`, `Shared Proxy Comps:`; `Structure [<component Name>]:` |
| JSON property | Data Object | rows with `Type`, `Name`, `Qualifier`; `replaceScope="SovdInstances/Structure [<component Name>]"` |
| JSON type: string, integer, number, boolean, enum, any | SOVD Data Type kind | section `Data Types:`, `Plane: SOVD`, `SOVD Kind:` string, integer32_signed, integer32_unsigned, integer64_signed, integer64_unsigned, float32, float64, boolean, enum_text, enum_int, any |
| object, array | SOVD Packet, SOVD Array | `SOVD Kind: packet` with `Type: Packet Data Type`; `array` with `End Of Service Iteration Data Type`; members in `Telegram Table:` |
| Operation capability (execute, stop, freeze, reset); proximity proof | Capability of a PUT Used SOVD Method; "Proximity Proof Required" at an Operation instance | `Capability:` on the method template row; `Proximity Proof Required: true` |
| Lock | State Group with the semantic SOVD lock | section `State Groups:`, `Semantic: sovdLock`; a method's `State Groups:` / `States:` / `Executable` |
| Fault, fault code; environment data | DTC of an SOVD Fault Memory, mapped to an Event; snapshot record with SOVD snapshot data | `Spec: sovdFaultMemory`; DTC block headed by the instance Name; `DTC Hex`, `DTC Spec: SovdDtc`, `Mapped Events`; `Events:` with `DTC:`; `Snapshot Records:` with `Protocol: sovd`; `Common SOVD Snapshot Data:`, `Individual SOVD Snapshot Data:` with `Path: qpath:/...` |
| Offline capability description, OpenAPI file | SOVD OpenAPI Export 2.0 (native SOVD) or 1.0 (UDS ECU behind a Classic Diagnostic Adapter) | no MCP tool; editor, desktop command line, `candelastudio-se export-sovd` |
| SOVD support of the ECU | Document property "Supports SOVD" | overview `Document features: ... SOVD yes`; error `SOVD_NOT_SUPPORTED` |

## Class types and `Spec` tokens

| Resource collection (ASAM SOVD V1.0.0, 4.2 and 6.7.1) | Class Type | `Spec:` |
|---|---|---|
| data, category identData | Identification Data | `identData` |
| data, category currentData | Current Data | `currentData` |
| data, category storedData | Stored Data | `storedData` |
| data, category sysInfo | System Info | `sysInfo` |
| operations | Operation | `operation` |
| configurations, type parameter | Config Parameter | `configParameter` |
| configurations, type bulk | Config BulkData | `configBulkData` |
| updates | Update | `update` |
| bulk-data | Bulk Data | `bulkData` |
| logs | Log (singleton) | `log` |
| faults | Fault Memory | `sovdFaultMemory` |

Standard terms without a CANdela object: mode, data-list, data group, execution of an operation, the online capability description `docs`.
