# AUTOSAR glossary

AUTOSAR and ECUC terms mapped to CANdela objects and the handle that reads them. ECUC names marked * come from the AUTOSAR Dcm specification.

| AUTOSAR term | CANdela term | MCP or CLI handle |
|---|---|---|
| SHORT-NAME | Qualifier | every `Qualifier:` line |
| DiagnosticContributionSet, ECU extract | one Variant of one CDD | `--variant-qualifier`, `variantName` |
| EcuInstance | ECU; `ASR_ECU_Instance_Ref` points to an external one | `read_cdd` `Metadata`, depths `Data`, `Attributes` |
| AUTOSAR release, platform | ECU Attributes "AUTOSAR Version", "AUTOSAR Type" | same; `write_cdd` `Document Metadata` |
| DiagnosticDataIdentifier, DcmDspDid*, DcmDspDidIdentifier | DID Diagnostic Instance | `read_cdd` `Dids` |
| DiagnosticParameter, DiagnosticDataElement, DcmDspData* | Data Object, a row of `Structure [...]` | `Dids` with depth `Data` |
| DiagnosticRoutine with start, stop, requestResult | Routine Diagnostic Instance with three Services | `read_cdd` `Routines` |
| DiagnosticIOControl, control enable mask | IO Control Diagnostic Instance, `Structure [Control Enable Mask]` | `read_cdd` `Iocontrols` |
| DiagnosticServiceInstance, DiagnosticServiceTable | Service of an instance; the table is named after the ECU Qualifier; Attribute `ServiceRelevantForAutosar` | `Services:` rows; `Attributes:` entry "Service Relevant for Autosar" |
| DiagnosticServiceDataMapping (S/R, NvData) | Attribute `ASR_SWC_DataElement_Ref` at the Data Object | `Attributes:` entry "ASR SWC DataElement Ref" |
| DiagnosticServiceSwMapping, SwcServiceDependency (C/S) | Attribute `ASR_SWC_ServiceDependency_Ref` | `Attributes:` entry "ASR SWC ServiceDependency Ref" |
| DiagnosticSession, DcmDspSessionP2ServerMax*, DcmDspSessionP2StarServerMax*, DcmDspSessionForBoot* | State of the State Group with semantic `session`; `P2Time`, `P2ExTime`, `JumpToBoot` | `read_cdd` `States`, depth `Attributes` |
| DiagnosticSecurityLevel, delay time, attempts | State Group for security access; instance Attributes `DelayTimeMs`, `MaxAttemptsToDelay`, read at 0x27 only | `States`; `OtherServices` with `Attributes` |
| DiagnosticProtocol, DiagnosticConnection, DcmDslProtocolPriority* | Interface parameters `DiagnosticConnectionRef`, `DiagnosticProtocolPriority` | `read_cdd` `CommunicationParameters` |
| DiagnosticEvent, DemEventParameter | Event if the document supports Events, otherwise derived from the DTC | `read_cdd` `Events`, depths `Data`, `Attributes` |
| DiagnosticTroubleCodeUds, DemDTCClass, DemUdsDTC | DTC; its Attribute bucket is `Record` | `read_cdd` `Dtcs` |
| Operation cycle, indicator, enable condition, debounce algorithm, FiM function identifier | Event setup rows of a fault memory; a Function (Function Inhibition) reads as `Event Functions` | `read_cdd` `Events` |
| DiagnosticMemoryDestination primary, mirror, user defined | Fault memory services 0x19 02, 0x19 0F, 0x19 17 | `read_cdd` `FaultMemoryServices` |
| Freeze frame, extended data record | Snapshot Record, Extended Data Record | `read_cdd` `Dtcs`, depth `Data` |
| Mode rule, environmental condition | Mode or Data Condition Group; `ASR_SWC_ModeDeclaration_Ref` | `read_cdd` `EnvironmentalConditions` |
| CompuMethod, DataConstr, SwBaseType | Data Type; `ASR_Encoding`, `ASR_CompuMethod_Ref` | `read_cdd` `DataTypes`, depths `Data`, `Attributes` |
| SDG in ADMIN-DATA | any Attribute of category `DEXT_SDG` | `read_cdd` `DefaultAttributeDefinitions` |
| "Not set, decide in the Configurator" | Enum symbol `N/A` or `NULL` | `Value: N/A` |
| SYS-EX, ECU extract of the system description, SWC types | Input of "Sync from SWCs" | `import-from-swcs --import-file` |
| SyncID: instance ref, DEXT ref, UUID, requirement id | `ASR_SWC_*_Ref`, `DEXT_Ref`, `ASR_UUID`, `RequirementsId` | `sync-id:` keys of the YAML mapping file |
| DEXT, Diagnostic Extract, DIAG-EX | AUTOSAR Diagnostic Extract export and import | `export-dext`, `import-dext` |
| Software cluster (Adaptive) | "ECU" in the dialogs; several clusters as Vehicle System Groups with semantics "SubSWCluster" | `read_cdd` `Metadata` |

An Attribute is a definition per object type ("Default Attribute", with a default value) plus an optional override per object. Boolean and enum AUTOSAR properties are Enum Attributes; the export reads the enum symbol, not the numeric id.
