# Author examples

Each example is a user prompt, the call, and the real result. All ran against a copy of `ABS_ESP-Example.cdd` from `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples` (`<cdd>`), writes in `mode=prepare`. `<t1>`, `<t2>` are the `tempPath` of the preceding prepare. Results are shortened with `...`, and several output lines are joined on one line.

## E1 - "What is in this CDD?"

`read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]`
```
Other variants (select with variantName): A Sample (qualifier: A_Sample), B Sample (qualifier: B_Sample), C Sample (qualifier: C_Sample)
Entity counts of Base Variant:   Routines: 1 ... IO Controls: 2 ... DIDs: 28 ... Data Types: 138 ... DTCs: 35 ... Libraries: 0 ...
```
The variant list comes from this header line.

## E2 - "How is Supply Voltage ECU converted?"

`read_cdd fileName=<cdd> regex="Qualifier: Supply_Voltage_ECU" entityTypes=["Dids"] depths=["Data"]`, then `read_cdd fileName=<cdd> regex="Name: Voltage \\(1 Byte\\)" entityTypes=["DataTypes"] depths=["Data"]`
```
  - Id: 0x0107   Name: Supply Voltage ECU   Qualifier: Supply_Voltage_ECU   Activated: yes ... Services:  - Read (22 01 07) -> (62 01 07 [DataRecord])
    Structure [DataRecord]:  - Type: Voltage (1 Byte)   Name: Voltage ECU   Qualifier: Voltage_ECU
  - Type: Linear Data Type   Name: Voltage (1 Byte)   Qualifier: Voltage_1_Byte ... Bit Length: 8   Encoding: Unsigned   Decimal Places: 1   Unit: V   Computation: 1 / 16 * x + 0
```
The read shows no `Shared with:` line: in this document the DID belongs to the Base Variant, and A, B and C Sample keep their own copies (E7).

## E3 - "Add DID 0x0120 Battery Voltage, 2 bytes, 1 mV per bit, also in the A sample."

Three chained `write_cdd` prepares: `fileName=<cdd>`, then `<t1>`, then `<t2>`
```yaml
Create:                                  # call 1
  Data Types:
    - Name: Battery Voltage (2 Byte)
      Type: Linear Data Type
      Bit Length: 16
      Factor: 1
      Divisor: 1000
      Offset: 0
      Unit: V
Create:                                  # call 2
  DIDs:
    - Id: 0x0120
      Name: Battery Voltage
      Diagnostic Class Template: Measurements
      Structure [Data]:
        - Type: Battery Voltage (2 Byte)
          Name: Battery Voltage
Variants:                                # call 3
  - Qualifier: A_Sample
    DIDs:
      - Qualifier: Battery_Voltage
        Supported: yes
        Referenced From: Base_Variant
```
```
call 1: Created Data Types: Battery_Voltage_2_Byte.   read-back: Decimal Places: 3 ... Computation: 1 / 1000 * x + 0 ... Byte Order: HighLow
call 2: Created DIDs: Battery_Voltage.   read-back: Read (22 01 20) -> (62 01 20 [DataRecord]) ... Structure [DataRecord]: - Type: Battery Voltage (2 Byte)
        read in A_Sample: No matches in: DIDs (scope: Variant 'A Sample'; 1 match outside scope: Base_Variant)
        compare_cdd <cdd> / <t2>: 2 differences (0 only left, 2 only right, 0 changed)
call 3: Modified Variants: A_Sample.   read in A_Sample: - Id: 0x0120 ... Shared with: Base_Variant
```
After call 2 the DID exists in the Base Variant only; call 3 shares it into the A sample. The class template names come from the document (`read_cdd regex="" entityTypes=["ClassTemplates"] depths=[]`): this one has `Measurements`, not `Dynamic Data`, and a missing one answers `UNRESOLVED_REFERENCE` `no Diagnostic Class Template 'Dynamic Data' in variant 'Base Variant'`. `Referenced From:` takes the layer's Qualifier `Base_Variant`; `BaseVariant` answers `no diag layer 'BaseVariant' in this document`.

## E4 - "Direction of rotation 0x03 now means standstill."

`write_cdd fileName=<cdd>`, then `compare_cdd` with `entityTypeA/B=DataTypes qualifierA/B=Direction_of_rotation_2_Bit`
```yaml
Data Types:
  - Qualifier: Direction_of_rotation_2_Bit
    Text Mappings:
      - {Start: 0x00, End: 0x00, Assigned Text: forward}
      - {Start: 0x01, End: 0x01, Assigned Text: backward}
      - {Start: 0x02, End: 0x02, Assigned Text: unknowable}
      - {Start: 0x03, End: 0x03, Assigned Text: standstill}
```
```
1 difference (0 only left, 1 only right, 0 changed)
  - Textual Mapping: 0x03 standstill   (only right)
```
A patch with the single row `Start: 0x03 / End: 0x03 / Assigned Text: standstill` also answered "Modified Data Types: Direction_of_rotation_2_Bit."; its read-back held that one row only. Send the whole block.

## E5 - "Add DTC 0x402111, wheel speed sensor rear left, short to ground."

`write_cdd fileName=<cdd>`, no `variantName`; then `read_cdd fileName=<t1> regex="DTC Hex: 0x402111" entityTypes=["Dtcs"] depths=["Data"]` in Base Variant and with `variantName=B_Sample`
```yaml
Create:
  Fault Memory:
    - DTC Hex: 0x402111
      Error Text: Wheel speed sensor rear left - circuit short to ground
```
```
message: Applied to Base Variant.
Created Fault Memory: 0x402111.
  - DTC Hex: 0x402111 ... SAE: C0021 Failure Type: 0x11 (Circuit Short To Ground) Requirement: notRequired
    Extended Data Record: 0x01 Occurrence Counter, 0x02 Aging Counter ... Snapshot Records: 0x01 Example First Occurrence, 0x02 Example Last Occurrence, 0x10 First Occurrence, 0x20 Last Occurrence
B_Sample: No matches in: DTCs (scope: Variant 'B Sample'; 1 match outside scope: Base_Variant)
```
The `Primary Fault Memory` of this document has no `Shared with:` line: each variant has its own, so the DTC is in the Base Variant only. `User Defined Fault Memory 1` is shared with A, B and C Sample; a create there with `variantName=C_Sample` answered "Applied to Variant 'C Sample'", and Base, A, B and C Sample all showed the DTC.

## E6 - "Change the Spare Part Number description, but only in the A sample."

`write_cdd fileName=<cdd>`: first without further parameters, then with `variantName=A_Sample sharedInstanceMode=TargetVariantOnly`
```yaml
DIDs:
  - Qualifier: Spare_Part_Number
    Description: Spare part number of the ECU, as ordered
```
```
errorCode: INVALID_REQUEST
message: 'Spare_Part_Number' is shared with A_Sample, B_Sample, C_Sample, so this edit has no default: pass sharedInstanceMode=writeThrough to change the shared instance for all of them, or sharedInstanceMode=targetVariantOnly ...
Modified DIDs: Spare_Part_Number (unshared from: Base_Variant, B_Sample, C_Sample).
read-back A_Sample: Description: Spare part number of the ECU, as ordered      Base Variant: Description: ... Shared with: B_Sample, C_Sample
```

## E7 - "Rename the data type Pressure (1 Byte) to Hydraulic Pressure (1 Byte)."

`read_cdd referencedBy=Pressure_1_Byte regex="" entityTypes=[] depths=[]`, then prepare the display-name change on the original:
```yaml
Keep Qualifiers: [Pressure_1_Byte]
Data Types:
  - Qualifier: Pressure_1_Byte
    Name: Hydraulic Pressure (1 Byte)
```

Only if the user requests the new Qualifier too, prepare this patch on `<t1>` with `matchBy=Name`:
```yaml
Data Types:
  - Name: Hydraulic Pressure (1 Byte)
    Qualifier: Hydraulic_Pressure_1_Byte
```
```
Referenced by 'Pressure_1_Byte': - [Base_Variant] DID Braking / Structure [DataRecord] / Brake_Pressure ... - [Base_Variant] DID Inflation_Pressure / Structure [DataRecord] / Inflation_Pressure_RL
```
The list holds 6 referrers in 3 DIDs. After call 1 the read-back shows `Name: Hydraulic Pressure (1 Byte)   Qualifier: Pressure_1_Byte`; after call 2, `Referenced by 'Hydraulic_Pressure_1_Byte':` lists the same 6 referrers.
For a display-only rename of the Base Variant DID Supply Voltage ECU, the first prepare on CANdelaStudio 26 P1 used:

```yaml
Keep Qualifiers: [Supply_Voltage_ECU]
DIDs:
  - Qualifier: Supply_Voltage_ECU
    Name: Vehicle Supply Voltage
```

The prepared DID read back as `0x0107`, `Vehicle Supply Voltage`, `Supply_Voltage_ECU`. Its Read request was `22 01 07`, its Shortcut Qualifier was `Supply_Voltage_ECU_Read` and its Shortcut Name was `Supply Voltage ECU Read`. The two Base Variant snapshot references still targeted this DID from DTCs `0x402011` and `0x402012`. The whole-document diff showed four changed rows, all under Base Variant, for the DID display name and its text in the two snapshots. A, B and C Sample retained the original DID name; a read of the prepared file per variant shows it:
```text
Scope: Variant 'Base Variant' (qualifier: Base_Variant)
    Name: Vehicle Supply Voltage
Scope: Variant 'A Sample' (qualifier: A_Sample)
    Name: Supply Voltage ECU
Scope: Variant 'C Sample' (qualifier: C_Sample)
    Name: Supply Voltage ECU
```
Say this in the answer: the other variants keep "Supply Voltage ECU" unless the user asks to rename them too.

## E8 - "Can I remove the one-byte voltage data type? Make no edits."

On CANdelaStudio 26 P1, ABS_ESP-Example.cdd:
```
read_cdd referencedBy=Voltage_1_Byte regex="" entityTypes=[] depths=[]
```
```
Referenced by 'Voltage_1_Byte':
- [Base_Variant] DID Supply_Voltage_ECU / Structure [DataRecord] / Voltage_ECU
- [Base_Variant] DID Wheel_Speed / Structure [DataRecord] / Wheel_Voltage_FR
...
- [Base_Variant] DID Hydraulic_Pump / Structure [DataRecord] / Hydraulic_Pump_Voltage
- [C_Sample] DID Yaw_Rate_Sensor / Structure [DataRecord] / Voltage
```
16 rows in 7 DIDs: Supply_Voltage_ECU, Wheel_Speed (4 rows), Acceleration_Sensor, Hydro_Unit (4), Brake_Pedal (4) and Hydraulic_Pump in Base Variant, Yaw_Rate_Sensor in C Sample. Reads of A, B and C Sample also print the 15 Base Variant rows; adding them up gives 61, not 16. The same call without `regex`, `entityTypes` and `depths` returned `An error occurred invoking 'read_cdd'.` The answer: not safe to remove now; migrate the 16 rows to another data type or remove them, then delete.

## Search

`grep_cdds` for `Id: 0xF190` and for `Qualifier: VIN` found nothing; for `Vehicle Identification Number` it found the DID. Search for names and texts, then read the hit with `read_cdd`.
