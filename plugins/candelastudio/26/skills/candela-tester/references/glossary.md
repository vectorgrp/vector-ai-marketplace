# Tester words to CANdela terms

Answer in the tester's word; use the CANdela term and the handle only for the call. The tester picks qualifiers from the tool's symbol list and never types a Diagnostic Class or Diagnostic Instance.

| Tester term | CANdela term | `read_cdd` handle |
|---|---|---|
| Diagnostic database, diagnostic description, CDD | CANdela document | `fileName` |
| ECU qualifier (the `Door` in `Door.SerialNumber_Read`) | Qualifier of the ECU | `entityTypes ["Metadata"]`, depth `Data`: `ECU:` / `Qualifier:` |
| Target group; language of the description | Target Group; Language | same call: `Target Groups:`, `Languages:` |
| Diagnostic variant, default variant | Variant (Base Variant plus variants) | `variantName`; listed by `overview=true` |
| Variant identification | Identifying Patterns, Identification Features | `entityTypes ["Variants"]` + `variantName` + depth `Data`; `["Metadata"]` |
| Use case (window: identification, fault memory, ...) | Diagnostic Class | `Diagnostic Class:` line |
| DID | DID, a Diagnostic Instance of a class that defines DIDs | `entityTypes ["Dids"]`, `regex "Id: 0xF190"` |
| RID, routine | Routine | `entityTypes ["Routines"]` |
| Actuator test, IO control | IO Control | `entityTypes ["Iocontrols"]` |
| Session control, reset, seed and key, tester present | Other Services | `entityTypes ["OtherServices"]` |
| Service qualifier (in a script); request and response PDU | Shortcut Qualifier of a Service; service primitives | `Shortcut Qualifier:` under `Services:`; line `Read (22 F1 90) -> (62 F1 90 [DataRecord])` |
| Parameter; sub-parameter, bit | Data Object; Data Object inside a bitfield or packet | rows under `Structure [<title>]:`; `Rows:` |
| Conversion, scaling | Data Type (Linear, Text Table, ...) | `entityTypes ["DataTypes"]`, depth `Data`, `regex "Name: ..."` |
| Raw value, hex | Coded value; a Raw Value Data Type has no conversion | `Type: Raw Value Data Type` |
| Physical value, symbolic value | Physical value; `Assigned Text` of a Text Table | `Computation:`, `Text Mappings:` |
| DTC, DTC text; set and reset conditions | DTC, Error Text; DTC Properties | `entityTypes ["Dtcs"]`, `regex "DTC Hex: 0x402011"`, depth `Data`; `Record Items:` |
| Environment data, freeze frame | Snapshot Record, Snapshot Data | `Snapshot Records:`, `Individual UDS Snapshot Data:` |
| Status mask, status bits | Status of DTC | `entityTypes ["FaultMemoryServices"]`, depth `Data` |
| Session, security level, unlocked | State of a State Group (Session, SecurityAccess) | `entityTypes ["States"]`; depth `StateInfo` on a service |
| NRC | Negative Response Code | `entityTypes ["ProtocolServices"]`, depth `Data`, `regex "Code: 0x33"` |
| ComParams, logical link, CAN IDs, P2/S3 | Communication Parameters of an Interface | `entityTypes ["CommunicationParameters"]` |

## Words that mean something else in CANdela

- **Variant** is a diagnostic variant of the ECU, not a product variant.
- **Sessions and security levels** are states of state groups.
