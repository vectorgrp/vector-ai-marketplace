# Create data types, DIDs, routines, IO controls, DTCs and events

Every block below ran in `mode=prepare` on a copy of `ABS_ESP-Example.cdd` (26 P1, server 26.0.61); each call passed the previous `tempPath` as `fileName`. Send each block as `yamlPatch` of `write_cdd fileName=<cdd>`, with the `variantName` named beside it. Read `write_cdd fileName=<cdd> guidanceFor=<section>` first for the keys you add.

## Data types

Data types are document-wide: create them without `variantName`. Reuse before you create: `read_cdd fileName=<cdd> regex="Unit: %" entityTypes=["DataTypes"] depths=["Data"]` finds `Percent (1 Byte)` (0 to 100 %, 0x65 to 0xFF invalid) for a percentage. A string is a Raw Value (Identity) type with quantity "field"; there is no Boolean type.

```yaml
Create:
  Data Types:
    - Type: Linear Data Type
      Name: Brake Fluid Temperature
      Bit Length: 8
      Encoding: Unsigned
      Factor: 1
      Divisor: 1
      Offset: -40
      Unit: °C
    - Type: Text Table Data Type
      Name: Brake Fluid Level State
      Bit Length: 8
      Encoding: Unsigned
      Text Mappings:
        - {Start: 0, End: 0, Assigned Text: OK}
        - {Start: 1, End: 1, Assigned Text: Low}
        - {Start: 2, End: 2, Assigned Text: Sensor fault}
```

`Created Data Types: Brake_Fluid_Temperature, Brake_Fluid_Level_State.` The read-back shows `Computation: 1 / 1 * x + -40`, so raw 0 to 255 reads as −40 to 215 °C.

## DID

```yaml
Create:
  DIDs:
    - Name: Brake Fluid Status
      Id: 0x2F10
      Diagnostic Class: Measurements
      Structure [Data]:
        - Type: Brake Fluid Temperature
          Name: Temperature
        - Type: Brake Fluid Level State
          Name: Level State
```

`Created DIDs: Brake_Fluid_Status.` The read-back shows `Read (22 2F 10) -> (62 2F 10 [DataRecord])`; the Measurements class has no write service. The DID is now in the Base Variant only: a read with `variantName=A_Sample` answers `No matches in: DIDs (scope: Variant 'A Sample'; 1 match outside scope: Base_Variant)`. Share it next.

## Share into other variants

Two forms do the same. Per variant, with `variantName=<variant>`:

```yaml
Share:
  IO Controls:
    - Qualifier: Pump_Motor
```

`Shared IO Controls: Pump_Motor (shared from: Base_Variant).` Or all variants in one call, without `variantName`:

```yaml
Variants:
  - Qualifier: A_Sample
    DIDs:
      - {Qualifier: Brake_Fluid_Status, Supported: yes, Referenced From: Base_Variant}
  - Qualifier: B_Sample
    DIDs:
      - {Qualifier: Brake_Fluid_Status, Supported: yes, Referenced From: Base_Variant}
  - Qualifier: C_Sample
    DIDs:
      - {Qualifier: Brake_Fluid_Status, Supported: yes, Referenced From: Base_Variant}
```

`Modified Variants: A_Sample, B_Sample, C_Sample.` Each variant then reads `Shared with:` and the others. To share an instance that lives in a variant, name that variant: `Referenced From: A_Sample`.

## Routine

A routine create makes only the services the class template requires: Start. Add Request Results in a second call, then fill its table in a third.

1. `variantName=A_Sample`:
   ```yaml
   Create:
     Routines:
       - Name: Bleed Brake Circuit
         Id: 0x0301
         Diagnostic Class: Routine Control
         Structure [Control Options (Start)]:
           - Type: Brake Circuit
             Name: Circuit
   ```
   `Created Routines: Bleed_Brake_Circuit.`, with `31 01 03 01 [Control Options (Start)] -> 71 01 03 01 [Status (Start)]`. Naming `Structure [Routine Info]` in this create fails with `INVALID_REQUEST` `the telegram table would take 16 bits, exceeding its maximum length of 8 bits`: the table exists only after step 2.
2. `variantName=A_Sample`:
   ```yaml
   Routines:
     - Qualifier: Bleed_Brake_Circuit
       Services:
         - Qualifier: RequestResults
           Supported: yes
   ```
   adds `Request Results (31 03 03 01 [Control Options (Request Results)]) -> (71 03 03 01 [Routine Info] [Results])`, with a placeholder row `HexDump (1 Byte) RoutineInfo`.
3. `variantName=A_Sample strategy=Replace replaceScope="Routines/Structure [Routine Info]"`:
   ```yaml
   Routines:
     - Qualifier: Bleed_Brake_Circuit
       Structure [Routine Info]:
         - Type: Percent (1 Byte)
           Name: Progress
   ```
   Routine Info now holds Progress only.
4. Share into B: `Referenced From: A_Sample` in a `Variants:` entry for `B_Sample`. Base and C then answer `2 matches outside scope: A_Sample, B_Sample`.

## IO control

The create makes Read, ReturnControl (`2F .. 00`), Reset (`01`), Freeze (`02`) and Control (`03`, Short Term Adjustment), and it keeps a placeholder row in front of yours.

1. Base Variant:
   ```yaml
   Create:
     IO Controls:
       - Name: Pump Motor
         Id: 0x0402
         Diagnostic Class: IO Control
         Structure [Control States]:
           - Type: Percent (1 Byte)
             Name: Duty Cycle
   ```
   `Created IO Controls: Pump_Motor.` The read-back shows `Structure [Control States]` as `HexDump (1 Byte) DataRecord` and `Percent (1 Byte) Duty Cycle`: two bytes.
2. Remove the placeholder, `strategy=Replace replaceScope="IO Controls/Structure [Control States]"`:
   ```yaml
   IO Controls:
     - Qualifier: Pump_Motor
       Structure [Control States]:
         - Qualifier: Duty_Cycle
   ```
3. Services the user did not ask for: `Services: [{Qualifier: Reset, Supported: no}, {Qualifier: Freeze, Supported: no}]` under the instance, or keep them and say so.
4. Share (above). With one control state the `ControlEnableMaskRecord` is empty: the requests are `2F 04 02 03 <duty>` and `2F 04 02 00`.

## DTC with its event

The Primary Fault Memory is separate in every variant, and so are its events: create the DTC and the event once per `variantName`. Read the variant's event master data first: `read_cdd fileName=<cdd> variantName=<variant> regex="" entityTypes=["Events"] depths=["Data"]` lists Indicators, Operation Cycles, Debounce Algorithms, Event Functions. In the ABS example only the Base Variant has the Event Function ABS.

1. Only where the function is missing, and in its own call before the event, `variantName=<variant>`:
   ```yaml
   Create:
     Events:
       - Name: Fault Memory
         Event Functions:
           - Name: ABS
             Qualifier: ABS
   ```
   `Created Events: ABS.` When the user asked for this function in this variant ("inhibits the function ABS, in every variant"), that request is the go-ahead: create it, and name every function you created in the answer. When the user named no function ("a suitable inhibition"), prepare the event without `Function Inhibitions`, create no function, and ask in the answer which function it shall inhibit. In the same patch as the event it fails: `UNRESOLVED_REFERENCE` `no event function 'ABS' in 'Fault Memory'`.
2. The DTC and the event in one call, `variantName=<variant>`:
   ```yaml
   Create:
     Fault Memory:
       - DTC Hex: 0x405113
         Error Text: Brake Fluid Level Sensor - circuit open
     Events:
       - Name: Fault Memory
         Events:
           - Name: Brake Fluid Level Sensor - circuit open
             Kind: swc
             DTC: 0x405113
             Operation Cycle: Ignition_on_off
             Debounce Algorithm: Middle
             Indicator Connectors:
               - Indicator: ABS_Inactive_Lamp
                 Healing Cycle: Ignition_on_off
             Function Inhibitions:
               - Function: ABS
                 Inhibition Mask: notTested, testedAndFailed, pending
   ```
   `Created Fault Memory: 0x405113; Events: Brake_Fluid_Level_Sensor_circuit_open.` A connector needs a `Healing Cycle`; the mask above is the one the existing ABS events carry. Name both choices in the answer when the user did not. A new event outside `Create:` answers `INTERNAL` `invalid node; first invalid key: "Qualifier"`.
