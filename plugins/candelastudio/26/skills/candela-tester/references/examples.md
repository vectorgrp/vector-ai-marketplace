# Executed examples

Every call below ran against the shipped example `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples\ABS_ESP-Example.cdd`, written `<ex>`. Output is quoted as returned; `...` marks omitted lines. Each call follows `use_candela`.

## E1 - "Which DIDs can I read from this ECU?"

`read_cdd {"fileName": "<ex>", "regex": "", "entityTypes": ["Dids"], "depths": [], "limitLines": 0}` returns 28 DIDs:

```
  - Id: 0xF190
    Name: VIN
    ...
      - Read (22 F1 90) -> (62 F1 90 [DataRecord])
        Qualifier: Read
        Shortcut Qualifier: Vehicle_Identification_Read
```

`Vehicle_Identification_Read` is the service name a script uses.

## E2 - "What do the bytes of DID 0x010A mean?"

`read_cdd {"fileName": "<ex>", "regex": "Id: 0x010A", "entityTypes": ["Dids"], "depths": ["Data"], "limitLines": 0}`

```
    Structure [DataRecord]: 
      - Type: RPM (1 Byte)
        Name: Wheel Speed FR
        Qualifier: Wheel_Speed_FR
      ...
          - Type: Direction of rotation (2 Bit)
            Name: Direction Of Rotation FR
```

The rows are four `RPM (1 Byte)`, four `Voltage (1 Byte)` and one byte with four 2-bit fields. With the bit lengths from E3, data bytes 0 to 3 are the wheel speeds FR, FL, RR, RL, bytes 4 to 7 the wheel voltages, byte 8 the directions; in the response they follow `62 01 0A`. These positions are derived from order and length; the output holds none.

## E3 - "How is the wheel voltage converted? I read 0xC8."

`read_cdd {"fileName": "<ex>", "regex": "Name: (Voltage|RPM) \\(1 Byte\\)|Name: Direction of rotation", "entityTypes": ["DataTypes"], "depths": ["Data"], "limitLines": 0}`

```
  - Type: Linear Data Type
    Name: Voltage (1 Byte)
    Qualifier: Voltage_1_Byte
    ...
    Bit Length: 8
    ...
    Unit: V
    Computation: 1 / 16 * x + 0
```

0xC8 = 200, and 200 / 16 = 12.5 V. The same call shows `RPM (1 Byte)` as `35 / 1 * x + 0` and the text table `Direction of rotation (2 Bit)` with 0, 1, 2 as forward, backward, unknowable; raw 3 has no text, so a test system reports an error.

## E4 - "What does DTC 0x402011 mean and which snapshot data comes with it?"

`read_cdd {"fileName": "<ex>", "regex": "DTC Hex: 0x402011", "entityTypes": ["Dtcs"], "depths": ["Data"], "limitLines": 150}`

```
  - DTC Hex: 0x402011
    ...
    Error Text: ABS Pump Motor Control - Circuit short to ground
    ...
    Individual UDS Snapshot Data:
      - Qualifier: Wheel_Speed
        Identifier: 0x010A
```

The full result adds `SAE: C0020` with `Failure Type: 0x11 (Circuit Short To Ground)`, the set condition "Value < 0,2V for 10 times in an interval of 4s.", snapshot DIDs 0x010D and 0x0107, snapshot records 0x10 "First Occurrence" and 0x20 "Last Occurrence" (`To Store: yes`; 0x01 and 0x02 are examples with `To Store: no`), and extended data records 0x01 "Occurrence Counter" and 0x02 "Aging Counter". With `depths []` the error text is missing.

## E5 - "Which session and security level does the routine ECU Check need?"

`read_cdd {"fileName": "<ex>", "regex": "", "entityTypes": ["Routines"], "depths": ["Data", "StateInfo", "NegativeResponseCodes"], "limitLines": 0}`

```
      - Start (31 01 01 00 [Control Options (Start)]) -> (71 01 01 00 [Status (Start)])
        ...
          - State Group: Session
            States: 
              - State: Default
                Executable: no
              ...
          - State Group: SecurityAccess
            States: 
              - State: Locked
                Executable: yes
              ...
```

Not in the default session; `Programming` and `Extended` show `Executable: yes`, so `10 03` is enough, and no unlock is needed. The service lists NRCs 0x12, 0x13, 0x22, 0x24, 0x31, 0x33 and 0x72; the Stop service shows `Supported: no`.

## E6 - "DID 0x0113 is in the spec, but my tester does not offer it."

The Base Variant listing of E1 has no 0x0113. `read_cdd {"fileName": "<ex>", "regex": "Id: 0x0113", "entityTypes": ["Dids"], "depths": ["Data"], "variantName": "C_Sample", "limitLines": 0}` finds it: `Name: Yaw Rate Sensor`, `Activated: yes`, `Read (22 01 13) -> (62 01 13 [DataRecord])`. Then:

`compare_cdd {"fileNameA": "<ex>", "entityTypeA": "Variants", "qualifierA": "A_Sample", "fileNameB": "<ex>", "entityTypeB": "Variants", "qualifierB": "C_Sample", "limitLines": 80}`

```
5 differences (1 only left, 1 only right, 3 changed)
...
  - Diag Class Measurements / 'Measurements'
    - Diag Instance: Yaw Rate Sensor / 'Yaw_Rate_Sensor'   (only right)
  - variant Identification
    - Identification: 10000   (only left)
```

The DID exists only in the C sample: the tester offers it only when the C Sample variant is selected.

## E7 - "The voltage conversion changed. Which values does that move?"

When `compare_cdd` between two deliveries shows one data type under many DIDs, compare that data type alone (`"entityTypeA": "DataTypes", "qualifierA": "Voltage_1_Byte"`, same on side B), then list who uses it. `referencedBy` takes `regex ""`, `entityTypes []`, `depths []` and no `variantName`:

`read_cdd {"fileName": "<ex>", "regex": "", "entityTypes": [], "depths": [], "referencedBy": "Voltage_1_Byte", "limitLines": 60}`

```
Referenced by 'Voltage_1_Byte':
- [Base_Variant] DID Supply_Voltage_ECU / Structure [DataRecord] / Voltage_ECU
- [Base_Variant] DID Wheel_Speed / Structure [DataRecord] / Wheel_Voltage_FR
- [Base_Variant] DID Wheel_Speed / Structure [DataRecord] / Wheel_Voltage_FL
- [Base_Variant] DID Wheel_Speed / Structure [DataRecord] / Wheel_Voltage_RR
- [Base_Variant] DID Wheel_Speed / Structure [DataRecord] / Wheel_Voltage_RL
- [Base_Variant] DID Acceleration_Sensor / Structure [DataRecord] / Voltage
- [Base_Variant] DID Hydro_Unit / Structure [DataRecord] / Valve_Voltage_FR
...
- [Base_Variant] DID Hydraulic_Pump / Structure [DataRecord] / Hydraulic_Pump_Voltage
- [C_Sample] DID Yaw_Rate_Sensor / Structure [DataRecord] / Voltage
```

16 parameters in 7 DIDs change their physical value with this one data type: 15 in the Base Variant, 1 in the C sample.

## E8 - "What is DID 0x0110?"

`read_cdd {"fileName": "<ex>", "regex": "Id: 0x0110", "entityTypes": ["Dids"], "depths": [], "limitLines": 40}` returns `No matches in: DIDs`. Across all three sections, `read_cdd {"fileName": "<ex>", "regex": "Id: 0x01(00|10)\\b", "entityTypes": ["Dids", "Iocontrols", "Routines"], "depths": [], "filterStrategy": "SlimHierarchy", "limitLines": 40}`:

```
IO Controls:
  - Id: 0x0110
    Name: Switches
```

0x0110 is an IO control (`22 01 10` to read, `2F 01 10 03` to set). The same result shows `Id: 0x0100` twice: under `Routines:` as "ECU Check" and under `DIDs:` as "Braking".

## E9 - "What do I write in CAPL to read the VIN?"

`read_cdd {"fileName": "<ex>", "regex": "", "entityTypes": ["Metadata"], "depths": ["Data"], "limitLines": 80}` returns under `ECU:` the lines `Name: ABS/ESP` and `Qualifier: ABS_ESP`, plus the four target groups (Development, Manufacturing, Service, Legislated). With `Vehicle_Identification_Read` from E1 and the parameter `Qualifier: VIN` of type `ASCII [17]` (same DID at depth `Data`), the names for the script are ECU `ABS_ESP`, service `Vehicle_Identification_Read`, parameter `VIN`. See [scripts-and-setup.md](scripts-and-setup.md) for how they go into CAPL.

## E10 - "Which CAN IDs and timings should CANoe use for the C Sample?"

`read_cdd {"fileName":"<cdd>","variantName":"C_Sample","regex":"Qualifier: (ReqCanId|ResCanId|ReqCanIdFunc|P2Client|P2ExClient|S3Client|P2Server|P2ExServer|S3Server)$","entityTypes":["CommunicationParameters"],"depths":["Data"]}`

```
Scope: Variant 'C Sample' (qualifier: C_Sample)
...
Communication Parameters:
  - Qualifier: CAN
    Name: CAN
    Description: 
    Supported: true
    Parameters:
      - Qualifier: ReqCanId
        Name: Request CAN-ID
        Value: 0x0700
      - Qualifier: ResCanId
        Name: Response CAN-ID
        Value: 0x0600
      - Qualifier: ReqCanIdFunc
        Name: Functional Request CAN-ID
        Value: 0x0750
      - Qualifier: P2Client
        Name: P2Client
        Value: 150
      - Qualifier: P2Server
        Name: P2Server
        Value: 100
      - Qualifier: P2ExClient
        Name: P2*Client
        Value: 2000
      - Qualifier: P2ExServer
        Name: P2*Server
        Value: 1950
      - Qualifier: S3Client
        Name: S3Client
        Value: 2000
      - Qualifier: S3Server
        Name: S3Server
        Value: 5000
```

`read_cdd {"fileName":"<cdd>","variantName":"C_Sample","regex":"Interface: ","entityTypes":["Dids","Routines","IOControls","FaultMemoryServices","OtherServices"],"depths":["ComParamOverrides"]}`

```
Scope: Variant 'C Sample' (qualifier: C_Sample)
...
No matches in: Routines, IO Controls, DIDs, Fault Memory Services, Other Services
```

The values are the same in every variant of this document. The tester uses 0x0700 for physical requests, 0x0750 for functional ones and listens on 0x0600, with P2Client 150 ms, P2*Client 2000 ms and S3Client 2000 ms.
