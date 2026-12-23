# Examples

Each example: the user's request, the calls, the real result. All ran against a copy of the shipped `Vector_SOVD_26.cddt` (`<cdd>`, from `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples`); `read_cdd` and `write_cdd` open the `.cddt` directly. Writes ran with `mode=prepare`; `<tN>` is the `tempPath` the Nth prepare returned, which the next call takes as `fileName`. Results are shortened with `...`, and several output lines are joined on one line. Every recipe starts with `use_candela`, left out here.

## E1 - "What does the Vector SOVD template give me?"

`read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]`, then `read_cdd fileName=<cdd> regex="" entityTypes=["SovdInstances"] depths=[]`

```
Document features: events yes, FIM no, SOVD yes, text ids yes
  DIDs: 1 ... Fault Memory Services: 1 ... Other Services: 0 ... Data Types: 159 ... State Groups: 1 ... Class Templates: 14 ... SovdInstances: 12 ...
  - Qualifier: Fault_Memory   Name: Fault Memory   Spec: sovdFaultMemory   SOVD Class Template: Fault Memory
  - Qualifier: Supply_Voltage   Name: Supply Voltage   Spec: currentData   SOVD Class Template: Current Data   SOVD Class: Current Data
  - Qualifier: Log   Name: Log   Spec: log   SOVD Class Template: Log
```

`Log` and `Fault_Memory` are singletons: instances without a class.

## E2 - "Which REST call is behind Supply Voltage, and what does it return?"

`read_cdd regex="Qualifier: Supply_Voltage" entityTypes=["SovdInstances"] depths=["Data"]`, then `read_cdd regex="Name: SOVD Float 32" entityTypes=["DataTypes"] depths=["Data","Usage"]`

```
    Methods:  - Qualifier: Read_Data   Name: Read Data
        Description: "GET /{entity-path}/data/{data-id}\r\n\r\ndata-id = SOVD Instance name\r\n\r\nThis method retrieves the value of a single data resource like VIN, battery voltage, etc."
    Structure [Data]:  - Type: SOVD Float 32   Name: Supply Voltage   Qualifier: Supply_Voltage
  - Type: Raw Value Data Type   Name: SOVD Float 32   Qualifier: SOVD_Float_32   Used: yes   Plane: SOVD   SOVD Kind: float32 ... Bit Length: 32   Encoding: Float
```

Answer: `Read_Data` is a GET on the data resource Supply Voltage (Qualifier `Supply_Voltage`) and returns a JSON number (float32); the HTTP line is template text.

## E3 - "Add a current-data resource Battery Voltage that returns a float."

Two chained prepares, the second with `strategy=Replace replaceScope="SovdInstances/Structure [Data]"`; then `compare_cdd fileNameA=<cdd> fileNameB=<t2>`

```yaml
Create: {SovdInstances: [{Name: Battery Voltage, SOVD Class: Current Data}]}      # call 1, fileName=<cdd>
SovdInstances:                                                                    # call 2, fileName=<t1>
  - Qualifier: Battery_Voltage
    Structure [Data]: [{Type: SOVD Float 32, Name: Battery Voltage}]
```
```
call 1: Created SovdInstances: Battery_Voltage.   read-back: Spec: currentData ... Methods: - Qualifier: Read_Data ... Structure [Data]:
call 2: Modified SovdInstances: Battery_Voltage.  read-back: Structure [Data]: - Type: SOVD Float 32   Name: Battery Voltage   Qualifier: Battery_Voltage
compare: 1 difference (0 only left, 1 only right, 0 changed) ... - Sovd Instance: Battery Voltage / 'Battery_Voltage'   (only right)
```

## E4 - "I need an enum for the door state and a structure with voltage and door state."

`write_cdd fileName=<cdd>`, then `read_cdd regex="Name: (Door State|Voltage|Door Status)$" entityTypes=["DataTypes"] depths=["Data"]`

```yaml
Create:
  Data Types:
    - {Name: Door State, Type: Text Table Data Type, Plane: SOVD, SOVD Kind: enum_text,
       Text Mappings: [{Start: 0, End: 0, Assigned Text: closed}, {Start: 1, End: 1, Assigned Text: open}]}
    - {Name: Voltage, Type: Raw Value Data Type, Plane: SOVD, SOVD Kind: float32}
    - {Name: Door Status, Type: Packet Data Type, Plane: SOVD, SOVD Kind: packet,
       Telegram Table: [{Type: Voltage, Name: Supply}, {Type: Door State, Name: Front Left}]}
```
```
Created Data Types: Door_State, Voltage, Door_Status.   read-back: Name: Door Status ... Plane: SOVD   SOVD Kind: packet   Visible as structure: yes   Telegram Table: - Type: Voltage   Name: Supply ... - Type: Door State   Name: Front Left
A create of Voltage with "Unit: V": errorCode: NOT_WRITABLE_FIELD   message: 'Unit' is not writable on a SOVD data type: its coded side is fixed by its SOVD kind. ...
A create with "SOVD Kind: integer": errorCode: UNSUPPORTED_DATA_TYPE   message: 'integer' is not a creatable SOVD kind; the creatable kinds are 'string', 'integer32_unsigned', ...
```

## E5 - "The VIN must be read-only over SOVD."

`write_cdd fileName=<cdd>`, then `read_cdd regex="Qualifier: Vehicle_Identification_Number" entityTypes=["SovdInstances"] depths=["All"]`

```yaml
SovdInstances: [{Qualifier: Vehicle_Identification_Number, Methods: [{Qualifier: Write_Data, Supported: no}]}]
```
```
Modified SovdInstances: Vehicle_Identification_Number.   read-back: - Qualifier: Read_Data ... Supported: yes   Activated: yes   Required: no ... - Qualifier: Write_Data   Name: Write Data   Supported: no ... Structure [Data]: - Type: SOVD String   Name: Vehicle Identification Data
The same patch for Read_Data: errorCode: INVALID_REQUEST   message: 'Read_Data' is a required method of 'Vehicle_Identification_Number' and cannot be unsupported
```

The rows stayed because `Read_Data` shares the `Data` component.

## E6 - "Our ECU also reports system info; the template has no class for it."

Four chained prepares, calls 1 and 2 with `expertView=true` after the user agreed; then `read_cdd regex="Qualifier: System_Info" entityTypes=["ClassTemplates"] depths=["Data","ClassTemplateDetails"]`

```yaml
Create: {Class Templates: [{Qualifier: System_Info, Name: System Info, Spec: sysInfo}, {Qualifier: System_Info, Method Templates: [{Qualifier: Read_System_Info, HTTP Method: GET}]}]}   # call 1
Class Templates: [{Qualifier: System_Info, Method Templates: [{Qualifier: Read_System_Info, Convention: required, Response Components: [{Name: Data}]}]}]   # call 2
Variants: [{Qualifier: Base_Variant, SOVD Classes: [{Qualifier: System_Info, Supported: yes}]}]   # call 3
Create:                                                                                           # call 4
  SovdInstances:
    - Name: CPU Load
      SOVD Class: System Info
      Structure [Data]: [{Type: SOVD Float 32, Name: Load}]
```
```
call 1 without expertView: errorCode: LOCKED_BY_RIGHTS   message: creating a class template is a template-layer edit, which is an Expert-view edit; this call has Standard-view rights; ...
call 1: Created Class Templates: System_Info, Read_System_Info.   call 2: Modified Class Templates: System_Info.   call 3: Modified Variants: Base_Variant.   call 4: Created SovdInstances: CPU_Load.
class template: Convention: required   Response Components: - Default_Name_Comp ... Shared Proxy Comps: - Qualifier: Default_Name_Comp   Name: Data ... Components: - Read_System_Info/Positive Response
instance: Spec: sysInfo ... Methods: - Qualifier: Read_System_Info   Name: Read_System_Info   Structure [Data]: - Type: SOVD Float 32   Name: Load   Qualifier: Load
```

## E7 - "Add an SOVD fault memory with two faults, their events and a snapshot record."

The 26 template already holds the SOVD fault memory: class template `Fault_Memory` (`Spec: sovdFaultMemory`, singleton) and its instance `Fault Memory`, with snapshot records 0x01 and 0x02. Six chained prepares on `<cdd>`; then `read_cdd regex="DTC Hex: 0xA10101" entityTypes=["DTCs"] depths=["Data"]` and `read_cdd regex="Fault Memory Instance: SOVD Fault Memory" entityTypes=["DTCs"] depths=["Data"]` on `<t6>`. `Failed Threshold` is in milliseconds.

```yaml
SovdInstances: [{Qualifier: Fault_Memory, Name: SOVD Fault Memory}]                                                             # call 1
Create: {SOVD Fault Memory: [{DTC Hex: 0xA10101, Error Text: Board overtemperature}, {DTC Hex: 0xA10102, Error Text: Supply voltage low}]}   # call 2
Create: {SovdInstances: [{Name: BoardTemperature, SOVD Class: Current Data, Structure [Data]: [{Type: SOVD Float 32, Name: Temperature}]}]}  # call 3
Create: {Events: [{Name: SOVD Fault Memory, Debounce Algorithms: [{Name: Board overtemperature debounce, Algorithm: TimeBased, Failed Threshold: 5000, Passed Threshold: 0}, {Name: Supply voltage low debounce, Algorithm: TimeBased, Failed Threshold: 1000, Passed Threshold: 0}], Events: [{Name: BoardOvertemperature, DTC: 0xA10101, Debounce Algorithm: Board_overtemperature_debounce}, {Name: SupplyVoltageLow, DTC: 0xA10102, Debounce Algorithm: Supply_voltage_low_debounce}]}]}   # call 4
SOVD Fault Memory: [{Fault Memory Instance: SOVD Fault Memory, Common SOVD Snapshot Data: [{Path: qpath:/Base_Variant/Current_Data/Supply_Voltage}]}, {DTC Hex: 0xA10101, Snapshot Records: [{Number: 1, To Store: yes}], Individual SOVD Snapshot Data Source: specific, Individual SOVD Snapshot Data: [{Path: qpath:/Base_Variant/Current_Data/BoardTemperature}]}, {DTC Hex: 0xA10102, Snapshot Records: [{Number: 1, To Store: yes}]}]   # call 5
```
```
call 1: Modified SovdInstances: SOVD_Fault_Memory.   call 2: Created Fault Memory: 0xA10101, 0xA10102.   call 3: Created SovdInstances: BoardTemperature.   call 4: Created Events: Board_overtemperature_debounce, Supply_voltage_low_debounce, BoardOvertemperature, SupplyVoltageLow.   call 5: Modified Fault Memory: SOVD_Fault_Memory, SOVD_Fault_Memory, SOVD_Fault_Memory.
- DTC Hex: 0xA10101   DTC Spec: SovdDtc ... Error Text: Board overtemperature   Mapped Events: - BoardOvertemperature ... Individual SOVD Snapshot Data Source: specific   Individual SOVD Snapshot Data: - Path: qpath:/Base_Variant/Current_Data/BoardTemperature ... Snapshot Records: - Number: 0x01   Name: Example First Occurrence   Protocol: sovd   To Store: yes
- Fault Memory Instance: SOVD Fault Memory ... Common SOVD Snapshot Data: - Path: qpath:/Base_Variant/Current_Data/Supply_Voltage   Qualifier: Supply_Voltage ... Snapshot Records: - Number: 0x01   Name: Example First Occurrence   Protocol: sovd   Trigger: testFailed
```

Call 1 is needed because a block headed `Fault Memory:` addresses the UDS `Primary Fault Memory`, even while it is deactivated: without the rename, call 2 created `0xA10101` there, with `DTC Spec: 24bit`. A create of snapshot record 1 on the SOVD fault memory answers `QUALIFIER_COLLISION` "Number '1' already exists in 'Snapshot Records' of this Fault Memory": the template brings records 0x01 and 0x02. The template's UDS `PrimaryFaultMemory` ships with `Activated: no`, so this document does not trip SOVD-FMT-001: [fault-memory.md](fault-memory.md).
