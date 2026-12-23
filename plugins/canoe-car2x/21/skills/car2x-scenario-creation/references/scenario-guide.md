# Car2x scenario guide

This guide describes how to generate valid **Car2x** `.scn` scenario files for the CANoe
Scenario Editor.

- **Car2x scenarios** — geodetic (WGS-84) coordinate system, ITS stations broadcasting
  V2X messages (CAM, DENM, SREM). **No perception sensors** (those belong to ADAS).

It is intended for use by colleagues and AI tools alike.

## Reference Files

- **`scenario.xsd`** — the formal XML schema for `.scn` files, shared with ADAS. All field
  definitions, enum values, V2X event compositions (DENM / BSM / SREM) and structural
  constraints are documented inline as `xs:documentation` annotations. **Always treat this
  as the authoritative source of truth**, especially for the full enum tables (SREM roles,
  request types, BSM flags). It has no table of DENM cause codes; those are defined in
  ETSI EN 302 637-3. If you cannot name a cause code reliably, write the number only.
- **This file** — operational guide: rules summary, XML examples, workflow, V2X event
  reference.
- **`examples/EEBL-DENM-EXAMPLE.scn`** and **`examples/SREM-PRIORITY-EXAMPLE.scn`** — real,
  validated Car2x scenarios to use as templates.

---

## Key Rules for Valid Car2x `.scn` Files

### Root element

Fixed attributes (must not be changed except `simtimemax`):

```xml
<scenario name="my scenario" simtime="0" simtimemax="10" coordinatesystem="geodetic" version="1.1" timelinezoom="1" hscrolloffset="0">
```

- `name` = **always the literal string `"my scenario"`** — the schema fixes this value
  (`fixed="my scenario"`). **Do not** rename it to the scenario topic; a changed value fails
  XSD validation. The scenario's real identity comes from the **file name**, not this attribute.
- `coordinatesystem` = **`"geodetic"`** for all Car2x scenarios (WGS-84 longitude/latitude).
- `simtimemax` = ceil of the last keypoint time across all stations (whole seconds).

### Coordinates (geodetic mode)

- `x` = **longitude**, `y` = **latitude** (WGS-84).
- Use a **comma** as the decimal separator (locale format): `x="9,096768"`, not `x="9.096768"`.
- Take coordinates from the real world / GNSS log; do not invent arbitrary far-apart points.

### Routes

- Default `width` is `3` (may differ if the user, a GNSS log or a bus logfile provides another value).
- Minimum 2 points; add more points to model curves. A GNSS/KML track maps directly onto route points.
- Stations that move along the same physical path share one route; use separate routes for
  clearly separate paths.

### Stations (on a route)

- A Car2x scenario models one or more **ITS stations** (vehicles, RSUs).
- The station representing the CANoe host / Device-under-Test is commonly named `DuT`.
  **Set `hostvehicle="False"` on every station.** All scenarios shipped with CANoe do this —
  47 stations checked, not one uses `"True"`.
- `trackingid` must be a positive integer, unique across **all** stations in all routes. It
  correlates the station with its V2X messages.
- `offset` is in meters along the route from its first point.
- `stationtype` accepts only **`Undefined`**, **`PassengerCar`** and **`RoadSideUnit`**.
  Any other value makes the Scenario Editor fail with *"The requested value was not found:
  &lt;value&gt;"* and silently drop that station's attributes — while the XSD validation still
  reports VALID. **Default to `Undefined`** unless the station is clearly a passenger car or
  an RSU. Do not invent types such as `Truck`, `SpecialVehicle`, `Bus`, `Motorcycle`,
  `Cyclist` or `Pedestrian`; express a truck or bus through `length`/`width`/`height`
  instead.
- `length` / `width` / `height` are in meters; use `0` for point-like objects such as RSUs.
  If the source gives no height for a vehicle, use `1,5`.
- `color` is packed RGB decimal: red=16711680, blue=255, green=32768.

### Speed attribute

- `name="Speed"`, `defaultvalue="0"`, `trigger="true"`.
- No `datatype` or `interpolation` attributes (linear interpolation, unit: **km/h**).
- Keypoints model constant / accelerating / decelerating motion (value interpolated linearly
  between keypoints).
- `Speed` is **forbidden** on stationary stations.

### V2X event attributes (general)

- Always: `datatype="I"` `interpolation="const"` `defaultvalue="0"` `trigger="true"`.
- Always contains an `<eventKey>` child element identifying the V2X message:
  `<eventKey name="..." protocol="..." scope="..." />`.
- The **first keypoint must be at `time="0"`**.
- The parent event value is binary: `1` = event on, `0` = event off.
- Event-specific parameters are modelled as **nested `<attribute>` sub-elements**, each with
  its own keypoints (see DENM / SREM below). Refer to `scenario.xsd` for the complete,
  authoritative list of sub-attributes and enum values.

### V2X region / scope

| Region | `scope` | Standard | Messages |
|---|---|---|---|
| Europe | `"EU"` | ETSI ITS-G5 (EN 302 637-x) | CAM, DENM, SREM |
| USA | `"US"` | SAE J2735 | BSM |
| China | `"CN"` | Chinese national C-V2X standard | BSM |

**There is no default region.** Do not assume EU. A colleague building a scenario may be
working in the US or China just as much as in Europe. If the region is not explicit in the
user's prompt or source data (country/city names, "SAE J2735", "BSM", coordinates clearly in
a given region, an existing `.scn` already using one `scope`), **ask the user which region the
scenario targets** before generating any V2X event attribute. All stations/events in one
scenario normally share the same region.

---

## V2X Message Reference

The full parameter and enum tables live in `scenario.xsd`. This is a working summary.

### CAM (Cooperative Awareness Message)

Cooperative Awareness Messages describe presence, position and basic status. They are emitted
by moving ITS stations based on their motion (speed / position along the route); a scenario
usually does not need an explicit `Events_CAM` attribute for basic awareness. Model station
motion via the `Speed` attribute and route geometry.

### DENM (Decentralized Environmental Notification Message)

Event notification (e.g. emergency braking, road works, hazard).

- Parent attribute naming: `Events_DENM<N>` (1-based counter, e.g. `Events_DENM1`). The name
  may be prefixed by a logical label as in the example (`Events_Vehicle_Events_DENM1`).
- `eventKey`: `name="DENM" protocol="DENM" scope="EU"`.
- Required sub-attributes (each `datatype="I" interpolation="const"`, keypoint at `time="0"`):
  - `CauseCode` — ETSI EN 302 637-3 cause code (e.g. `99` = DangerousSituation).
  - `SubCauseCode` — paired sub-cause (e.g. `1` = EmergencyElectronicBrakeEngaged).
  - `ActionIdSequenceNumber` — the counter `<N>` from the parent attribute name.
- Optional sub-attributes: `EventZone`, `Termination`, `AwarenessDistance`, `TrafficDirection`,
  `ValidityDuration`, `InformationQuality`, `ActionIdOriginatingStationId` (see schema).

The **EEBL example** (`examples/EEBL-DENM-EXAMPLE.scn`) shows the canonical case: a sender
vehicle drives at 80 km/h, brakes to 0, and at the braking moment switches on a DENM with
`CauseCode=99` / `SubCauseCode=1`.

### SREM (Signal Request Extended Message)

A vehicle requests signal priority at a signalized intersection.

- Composition (see schema for full rules):
  - `Events_SREM_Requestor` — **required singleton** anchor identifying the requesting station
    (sub-attributes: `StationId`, `Role`, `SubRole`, `TransitSchedule`, `TransitStatus`).
  - `Events_SREM_OCIT` — optional singleton (German OCIT public-transport extension).
  - `Events_SREM_RequestLane<N>` / `Events_SREM_RequestApproach<N>` /
    `Events_SREM_RequestConnection<N>` — one or more request payloads; the three variants
    differ only in the inbound identifier (`inBoundLane` / `inBoundApproach` /
    `inBoundConnection`). Required sub-attributes: `Region`, `Id`, `RequestId`, `RequestType`
    (`priorityRequest=1`, `priorityRequestUpdate=2`, `priorityCancellation=3`) plus the
    variant-specific inbound field.
- `eventKey` for all: `protocol="SREM" scope="EU"` (names per variant, see schema).
- **Every SREM sub-attribute must have its first keypoint at `time="0"`** (as in the example),
  even when the request itself only starts later. Set the value at `time="0"` (typically `0`)
  and add further keypoints for the request/update/cancellation times — do **not** let a
  sub-attribute's first keypoint start at a later time such as `time="5"`.

The **SREM priority example** (`examples/SREM-PRIORITY-EXAMPLE.scn`) shows a public-transport
vehicle sending a priority request, update and cancellation over time. It also carries the
attributes `SREM` (with `TransitOccupancy`) and, on `TSC`, `SSEM` (with `Status`). These have no
`eventKey` and are documented neither here nor in the schema — do not copy them into new
scenarios unless the user asks for them.

### BSM (Basic Safety Message, US/CN)

Non-EU regions (`scope="US"` or `scope="CN"`). Only relevant when the scenario targets the US
or China — always confirm the region with the user first (see above), never assume it.

- Single parent attribute per station: **`Events_BSM`** (only one instance allowed).
- `eventKey`: `name="BasicSafetyMessage" protocol="BSM" scope="US"` or `scope="CN"`.
- The parent attribute must have a keypoint at `time="0"` (same on/off semantics as other V2X events).
- `VehicleEventsFlags` — **REQUIRED**, bitwise-OR'd enum, default `0`. **The flag set differs
  slightly between US and CN** — this is the concrete region difference to get right:
  - Both: `HazardLights=0x1`, `StopLineViolation=0x2`, `ABSactivated=0x4`,
    `TractionControlLoss=0x8`, `StabilityControlactivated=0x10`, `HazardousMaterials=0x20`,
    `HardBraking=0x80`, `LightsChanged=0x100`, `WipersChanged=0x200`, `FlatTire=0x400`,
    `DisabledVehicle=0x800`, `AirBagDeployment=0x1000`.
  - **US only**: additionally `JackKnife=0x2000` (`VehicleEventFlagsUSBBSM`).
  - **CN**: no `JackKnife` flag (`VehicleEventFlagsCNBSM`).
- **CN-only optional sub-attribute**: `BrakePedal` (Enum `BSMBrakeSystem`: Unavailable=0, Off=1,
  On=2, Engaged=3). Not present in the US variant.
- **Emergency-vehicle sub-attributes exist in _both_ regions, but under different attribute
  names.** This is easy to get wrong — do not copy a US attribute name into a CN scenario:

  | Meaning | US name | CN name | Enum |
  |---|---|---|---|
  | Response type | `ExtResponse` | `EmergencyExtResponse` | `BSMResponseType`: notInUseOrNotEquipped=0, emergency=1, nonEmergency=2, pursuit=3, stationary=4, slowMoving=5, stopAndGoMovement=6 |
  | Siren | `ExtSirenUse` | `EmergencyExtSirenUse` | `BSMSirenUse`: Unavailable=0, notInUse=1, inUse=2, reserved=3 |
  | Warning lights | `ExtLightsUse` | `EmergencyExtLightsUse` | `BSMLightsUse`: Unavailable=0, notInUse=1, inUse=2, yellowCautionLights=3, schoolBusLights=4, arrowSignsActive=5, slowMovingVehicle=6, freqStops=7 |
- **Shared optional sub-attributes** (both US and CN): `Transmission` (Enum `BSMTransmission`:
  Neutral=0, Park=1, ForwardGears=2, ReverseGears=3, Unavailable=7), `WheelBrakes` (bitstring
  `BSMWheelBrakes`: Unavailable=0x1, LeftFront=0x2, LeftRear=0x4, RightFront=0x8,
  RightRear=0x10), `Traction` / `AntiLockBrake` / `Scs` / `AuxBrakes` (each Enum
  `BSMBrakeSystem`: Unavailable=0, Off=1, On=2, Engaged=3), `BrakeBoost` (Enum
  `BSMBrakeBoost`: Unavailable=0, Off=1, On=2), `Lights` (bitstring `BSMLights`:
  LowBeamHeadlightsOn=0x1, HighBeamHeadlightsOn=0x2, LeftTurnSignalOn=0x4,
  RightTurnSignalOn=0x8, HazardSignalOn=0x10, AutomaticLightControlOn=0x20,
  DaytimeRunningLightsOn=0x40, FogLightOn=0x80, ParkingLightsOn=0x100).
- **Known US issues (tested with CANoe 21.0.80, V2xSystem sample):**
  - `AntiLockBrake` is not encoded. Every BSM raises write window error 46-0108
    "invalid field name antiLockBrake" and carries `antiLockBrakes = 0`. Do not use it in US
    scenarios.
  - `ExtResponse`, `ExtSirenUse`, `ExtLightsUse` are not transmitted: the BSM contains no
    `specialVehicleExt`, and no error is shown. If the user asks for them, say so.
  - All other US sub-attributes and all CN sub-attributes arrive in the BSM with the value from
    the scenario.

See `scenario.xsd` for the exhaustive, authoritative enum definitions.

---

## Stationary stations (RSUs, not on a route)

- Use the `<stationaryStations>` container (child of `<scenario>`, after `<routes>`).
- Use `posX`, `posY`, `heading` instead of `offset`.
- `Speed` is forbidden; V2X event attributes are allowed (e.g. an RSU sending SPAT/MAP).
- **Model _any_ non-moving station via `<stationaryStations>`** — not only RSUs, but also a
  stationary / broken-down vehicle (e.g. one sending a `stationaryVehicle` / `vehicleBreakdown`
  DENM). Do **not** place a non-moving station on a route with an `offset` and no `Speed`;
  a stationary station belongs in `<stationaryStations>` with `posX`/`posY`/`heading`.
- Exception: a station that stands still at first and moves later stays on its route, with
  `Speed` 0 until it starts. The examples also keep `DuT` (EEBL) and `TSC` (SREM) on a route
  with a constant `Speed` of 0; that works, but do not copy it for new scenarios.
- In geodetic scenarios `posX` is the longitude and `posY` the latitude, with a comma as the
  decimal separator, like route points.

## tapes element

Always present, always empty: `<tapes/>` (or `<tapes />`).

---

## Workflow: Generating a New Car2x Scenario

1. Determine: scenario purpose, location (real coordinates), participating ITS stations,
   which V2X messages are sent (DENM / SREM / …), total duration.
2. Define the route(s) in geodetic coordinates (longitude/latitude, comma decimals). From a
   GNSS/KML track, map each track point to a route point.
3. Plan stations: the DuT plus any sender/RSU stations. Assign unique `trackingid`s.
4. Design speed profiles (km/h, linear keypoint interpolation).
5. Add V2X event attributes (DENM / SREM …) with their required sub-attributes; first keypoint
   at `time="0"`.
6. Set `simtimemax` = ceil of the last keypoint time across all stations (whole seconds).
7. **Validate against `scenario.xsd` before writing.** On Windows, PowerShell can do this without
   any installation:

   ```powershell
   $s = New-Object System.Xml.XmlReaderSettings
   $s.ValidationType = 'Schema'
   [void]$s.Schemas.Add($null, '<skill folder>\references\scenario.xsd')
   $errors = New-Object System.Collections.Generic.List[string]
   $s.add_ValidationEventHandler({ param($o, $e) $errors.Add($e.Message) })
   $r = [System.Xml.XmlReader]::Create('<file>.scn', $s)
   try { while ($r.Read()) {} } finally { $r.Close() }
   if ($errors.Count) { $errors } else { 'VALID' }
   ```

   If that is not possible (no PowerShell, or company policies block the .NET calls), check the
   file yourself against `scenario.xsd` and this guide, say in the summary that no schema
   validator was available, and ask the user to open the file in the Scenario Editor. Never skip
   the validation silently.

8. Ask the user for the target path and write the `.scn` file there.
