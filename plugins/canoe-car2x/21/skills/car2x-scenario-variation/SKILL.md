---
name: car2x-scenario-variation
description: |
  Describes how to variate existing Car2x V2X scenarios (.scn) readable and executable by the CANoe
  Scenario Editor. Variation is based on an existing .scn file (must be provided) and user input, e.g.
  changing station speeds, offsets, routes, or V2X message parameters (DENM trigger time, CauseCode,
  SREM request parameters) across a series of variants. Use when the user wants variants of an existing
  Car2x scenario rather than a new one from scratch.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# car2x-scenario-variation

Loaded via the skill `car2x-scenario-creation`. Load its shared references first:

- `../car2x-scenario-creation/references/scenario-guide.md` — geodetic + V2X modelling rules.
- `../car2x-scenario-creation/references/scenario.xsd` — authoritative schema.

## instructions

1. A valid `.scn` file is needed as the basis. If the user does not give a path reference, ask for it.
   Read it and understand its stations, routes and V2X events before changing anything.
2. Typical things a user can ask to vary (per variant):
   - **Speed variation:** a station shall have a different speed in every variant.
     Example: make "station x" 1 km/h slower or faster in each variant.
   - **Distance/offset variation:** a station shall have a different `offset` along its route in every
     variant. Example: move the offset of "station x" 1 m more or less in each variant.
   - **Route variation:** a route can have a different length, width or alignment. Example: make "Route 1"
     1 m shorter in each variant. (Geodetic coordinates — keep the comma decimal separator.)
   - **V2X event variation** (Car2x-specific):
     - **DENM trigger time:** shift the moment the DENM turns on. Example: trigger the EEBL DENM 0.5 s
       later in each variant.
     - **DENM cause:** change `CauseCode` / `SubCauseCode` to model a different event.
     - **SREM parameters:** vary request fields (e.g. `RequestType`, priority-related payloads, or a
       `TransitSchedule` value — note this may be negative, which the Car2x schema allows).
     - **CAM behaviour:** since CAM follows station motion, vary it indirectly via speed/offset.
   - **Combination** of any of the above.
   - Other variations are possible — try your best while staying schema-valid.
3. The user must give clear instructions on what to change and must provide **exact names** (Station names,
   Route names, event names) matching the given `.scn`. Tell the user you need that input; if it is not
   provided, tell the user you cannot proceed.
4. Produce the variants:
   - Create one `.scn` file per requested variant. Ask the user where to save them; the user **must**
     provide a path. **Do not** just save somewhere. Create the folder if it does not exist.
   - Naming: extend the input `.scn` name with `_varNN` (increasing number). Example:
     `Car2xScenario_EEBE.scn` → `Car2xScenario_EEBE_var01.scn`, `..._var02.scn`, and so on.
   - **Validate every generated variant against `scenario.xsd`** before delivering.
   - Inform the user once you are done.
