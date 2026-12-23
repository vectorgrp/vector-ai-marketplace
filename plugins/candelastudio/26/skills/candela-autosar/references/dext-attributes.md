# Attributes that drive the DEXT export

The export and the SWC sync find each Attribute by its Qualifier, case sensitive, and ignore its Name and category. The Qualifiers below are those of the shipped example CDDs; read the actual Qualifier from the document with `DefaultAttributeDefinitions` before relying on one. The full register is the help page `30-features/autosar/attributes-for-autosar-diagnostic-extract-export`.

## Document switches (ECU)

- `AUTOSAR_Type` (None, Classic, Adaptive) and `AUTOSAR_Version`. File | Properties | Document Info, "Supports AUTOSAR", sets them and creates most of the missing definitions below; a few must be added by hand, for example copied from the Vector UDS template. Switching the platform resets the version.

## SWC links

Written by the SWC sync, not meant for manual editing. They become the service data and service SW mappings of the DEXT.

- `ASR_SWC_DataElement_Ref` at a Data Object (S/R or NvData port), syntax `CRCR: CCR: CPR: TDPR:`.
- `ASR_SWC_ServiceDependency_Ref` at a routine instance, DTC or Event, operation cycle, indicator, condition, function and C/S DID data object, syntax `RCR: CSCPR: TSSDR:`. With "Supports Events" the export reads it at the Event, otherwise at the DTC; read both.
- `ASR_SWC_ModeDeclaration_Ref` at a mode condition or state.

## Sync identity

`DEXT_Ref`, `ASR_UUID`, `Instance_Type`, `MultiInstantiationOf`, and `RequirementsId` (the ECU Attribute `SynchronizationAttribute` names its Qualifier).

## Dcm

| Attribute | Object | Effect |
|---|---|---|
| `ServiceRelevantForAutosar` | Service | 0 or false: the export skips the service |
| `P2Time`, `P2ExTime` | session State | win over the constants of the session response |
| `JumpToBoot` | session State | DcmDspSessionForBoot |
| `DelayTimeMs`, `DelayTimeOnPowerOnMs`, `MaxAttemptsToDelay` | 0x27 instance | security level timing |
| `ASR3_Legacy_Combine_DID`, `ASR3_Legacy_Combine_Routine` | instance | non-zero: one element for the entire DID or routine |
| `DefaultEndianness`, response-behaviour enums | ECU | defaults for the whole extract |
| `DiagnosticConnectionRef`, `DiagnosticProtocolPriority` | interface | communication parameters of category "Autosar " (with trailing blank); written through `Communication Parameters`, not `Attributes:` |

## Dem

- Fault memory instance: `EventDisplacementStrategy`, `MemoryEntryStorageTrigger`, `OccurrenceCounterProcessing`, `MaxNumberOfEventEntries`.
- ECU: `ClearDtcLimitation`, `ObdSupport`.
- Event: the IUMPR enums.
- Any Attribute in category `DEXT_SDG` is exported as an SDG.

## Data Types

`ASR_Encoding`, `ASR_BaseType_Ref`, `ASR_CompuMethod_Ref`, `ASR_DataConstr_Ref`.

## Adaptive only

`SOVD_Component_Qualifier`; `RespMaxNumRespPend` must be set for the Vector Adaptive diagnostic manager. Classic only: `ASR_ECU_Instance_Ref`.

## What the shipped `3 CddBeforeSync\Door.cdd` lacks

`MultiInstantiationOf`, the IUMPR enums, `ASR_BaseType_Ref`, `ASR_CompuMethod_Ref`, `ASR_DataConstr_Ref`, a `DEXT_SDG` category and the Adaptive Attributes. `DEXT_Ref` exists only in the `2 SyncIdFound` CDDs.
