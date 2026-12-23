# Car2x Scenario Creation from a Text Prompt

Creates a Car2x V2X scenario (.scn) from a natural-language prompt: ITS stations on geodetic (WGS-84)
routes broadcasting V2X messages (CAM, DENM, SREM in Europe; BSM in the US and China).

Part of the skill `car2x-scenario-creation`. Paths below are relative to that skill folder. Before writing
any `.scn`, load:

- `references/scenario-guide.md` — geodetic + V2X modelling rules.
- `references/scenario.xsd` — authoritative schema (all V2X event enums).
- `examples/EEBL-DENM-EXAMPLE.scn` and `examples/SREM-PRIORITY-EXAMPLE.scn` — templates.

## instructions

1. Collect the information needed to build a Car2x scenario from the prompt:
   - **Location / route geometry**: real-world coordinates or a described road. Car2x uses **geodetic**
     (WGS-84, longitude/latitude, comma decimals). If the user gives no coordinates, pick a plausible
     straight route and **state the assumption** (or ask).
   - **Number of routes** (1–n) and their length/shape.
   - **ITS stations**: how many, their role/`stationtype`, which one is the DuT, and on which route.
   - **Station positions** (`offset` along the route) and whether each is moving or stationary (RSU).
   - **Speed profile** per moving station (km/h) and its change over time (keypoints).
   - **V2X messages** each station sends and when:
     - **DENM** — event notification (e.g. EEBL, road works). Needs `CauseCode` + `SubCauseCode`
       (see `scenario.xsd` for the enum tables) and the trigger time.
     - **SREM** — signal priority request at an intersection (requestor + request payload).
     - **CAM** — cooperative awareness; normally implicit from station motion, no explicit event needed.
   - **Region/scope**: **no default — never assume EU.** If the prompt does not explicitly state
     or imply the region (country/city, "SAE J2735", "BSM", coordinates clearly in a region),
     **ask the user whether the scenario targets EU (`scope="EU"`, CAM/DENM/SREM), US
     (`scope="US"`, BSM) or CN (`scope="CN"`, BSM)** before generating any V2X event. For BSM,
     also mind the small US/CN sub-attribute differences (see `scenario-guide.md`).
   - **Duration** (`simtimemax`): derive it from the last keypoint time across all stations; ask only if it
     cannot be inferred.

2. If information that is necessary is missing from the prompt, ask for it. Make reasonable, clearly stated
   assumptions for non-critical details instead of blocking.

3. When the information is available, build the `.scn`:
   - Follow `scenario-guide.md` and mirror the closest example.
   - **Keep the root element exactly `<scenario name="my scenario" ...>`** — the `name` is a
     fixed schema value and must not be renamed to the scenario topic (renaming fails XSD
     validation; the file name carries the scenario identity).
   - **Any non-moving station (RSU or a stationary/broken-down vehicle) goes into the
     `<stationaryStations>` container** with `posX`/`posY`/`heading` — not onto a route with an
     `offset` and no `Speed`.
   - Model each V2X event as an attribute with an `<eventKey>` and its required nested sub-attributes; the
     first keypoint of every event/sub-attribute must be at `time="0"`.
   - **Validate against `scenario.xsd` before delivering.**
   - Ask the user where to save the file; the user **must** provide a path. Do not save it arbitrarily.
   - **Write the `.scn` directly into the target file** (edit/file tools). **Do not** print the
     full XML into the chat — a large inline XML block can abort the response. Report only a
     short summary plus the saved path.
## Worked example (EEBL / Emergency Electronic Brake Light)

Prompt: *"A vehicle drives at 80 km/h on a straight road, sends CAMs, and after a few seconds performs an
emergency brake to standstill while broadcasting an EEBL warning."*

Modelling (see `examples/EEBL-DENM-EXAMPLE.scn`):
- One route with two stations: the `DuT` (receiver) and a `Sender` vehicle.
- Sender `Speed`: `80` at `time=0`, `80` at `time=4`, `0` at `time=9` (brakes from 80 to 0 km/h).
- Sender DENM event `Events_..._DENM1` (`eventKey name="DENM" protocol="DENM" scope="EU"`): off at
  `time=0`, on at `time=4` (moment braking starts), with sub-attributes:
  - `CauseCode = 99` (DangerousSituation)
  - `SubCauseCode = 1` (EmergencyElectronicBrakeEngaged)
  - `ActionIdSequenceNumber = 1`
- CAMs are emitted implicitly from the moving station; no explicit CAM event is required.
- `simtimemax = 9` (or ceil of the last keypoint).
