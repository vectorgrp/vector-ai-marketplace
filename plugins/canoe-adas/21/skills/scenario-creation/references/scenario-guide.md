# scenario guide

This skill describes how to generate valid ADAS `.scn` scenario files for the CANoe Scenario Editor.

- **ADAS scenarios** — Cartesian coordinate system, with sensor definitions

It is intended for use by colleagues and AI tools alike.

## Reference Files

- **`scenario.xsd`** — formal XML schema for `.scn` files. All field definitions, enum values,
  composition rules, and structural constraints are documented inline as `xs:documentation` annotations.
  Always treat this as the authoritative source of truth.
- **This file** — operational guide: rules summary, XML examples, workflow, and event type reference.

---

## Key Rules for Valid `.scn` Files

### Root element

Fixed attributes (must not be changed except `simtimemax` and `coordinatesystem`):

```xml
<scenario name="my scenario" simtime="0" simtimemax="10" coordinatesystem="geodetic" version="1.1" timelinezoom="1" hscrolloffset="0">
```

- `simtimemax` = ceil of the last keypoint time across all stations (whole seconds)
- `coordinatesystem` = `"geodetic"` (WGS-84 lon/lat) or `"cartesian"`

### Coordinates (geodetic mode)

- `x` = longitude, `y` = latitude
- Use **comma** as decimal separator (locale format): `x="9,096768"` not `x="9.096768"`

### Coordinates (Cartesian mode)

Used for ADAS scenarios (`coordinatesystem="cartesian"`).

- `x` and `y` are in **meters** in a scenario-local plane — not WGS-84
- The origin and axis orientation are defined by the route geometry (no fixed world reference)
- Use **comma** as decimal separator — same rule as geodetic: `x="2,006"` not `x="2.006"`
- Typical layout: Y axis along the direction of travel, X axis lateral

### Routes

- Default `width` is `3` (Can be different if user asks so or bus logfiles or video logfiles provide different values)
- Minimum 2 points; add more for curves
- If an object in the log file has a y-value that deviates by less than ±2 m from the host vehicle, it should be placed on the same route. If the deviation is greater, a separate route should be defined.  
- If an object in the log file has a orientation/Yaw Value of around 0°: The target is moving or pointing exactly in the reference direction (driving direction straight toward the sensor)
- If an object in the log file has a orientation/Yaw Value of around: ±180°: The target is oriented in the opposite direction—that is, pointing exactly away from the reference direction (driving direction away from the sensor)

### Stations (on a route)

- Exactly **one** station in the entire scenario must have `hostvehicle="True"`
- `trackingid` must be a positive integer unique across **all** stations in all routes
- `offset` is in meters along the route from its first point
- `color` is packed RGB decimal: red=16711680, blue=36095, orange=16753920

### Speed attribute

- `name="Speed"`, `defaultvalue="0"`, `trigger="True"`
- No `datatype` or `interpolation` attributes (linear interpolation, unit: km/h)
- Keypoints model constant/accelerating/decelerating motion (value interpolated linearly between keypoints)
- `Speed` is **forbidden** on stationary stations
- A negative relative speed in a logfile means the object is moving towards the hostvehicle. The corresponding speed keypoints must represent that. 
- A positive relative speed in a logfile means the object is moving towards the hostvehicle. The corresponding speed keypoints must represent that. 

### Sensors

Sensors model perception hardware (radar, camera, lidar, etc.) mounted on the host vehicle.

- Sensors are only allowed inside the `<sensors>` child of the station with `hostvehicle="True"`
- Multiple sensors can be defined on the host vehicle; each must have a unique `sensorId`
- All sensor position and geometry values use **comma** as decimal separator
- If no Sensor attributes are given in the prompt, ask the user for it. 

| Attribute | Type | Description |
|---|---|---|
| `name` | string | Unique sensor name |
| `color` | integer | Display color as packed RGB decimal |
| `sensorId` | positive integer | Unique sensor ID within the scenario |
| `posX` | decimal | Mounting offset in meters — **longitudinal** (forward from station center) |
| `posY` | decimal | Mounting offset in meters — **lateral** (left/right from station center) |
| `posZ` | decimal | Mounting offset in meters — **vertical** (height above station center) |
| `rotationAngle` | decimal | Rotation of the detection cone from the vehicle forward direction in degrees (0 = forward) |
| `apertureAngle` | decimal | Full opening angle of the detection cone in degrees |
| `range` | decimal | Maximum detection distance in meters |
| `detectionType` | integer | Bitmask: `MovingObjects=1`, `StationaryObjects=2`, `Lanes=4`. Combine with bitwise OR. |

**`detectionType` common values:**

| Value | Meaning |
|---|---|
| `1` | Moving objects only |
| `2` | Stationary objects only |
| `4` | Lane geometry only |
| `5` | Moving objects + lanes |
| `6` | Stationary objects + lanes |
| `7` | All three — moving objects, stationary objects, lanes (most common, use as default) |

**Detection file:** When `detectionType` includes the `Lanes` bit (`& 4`), CANoe automatically
generates a companion `<ScenarioName>_<sensorId>_detections.xml` file next to the `.scn` when
the scenario is first opened in CANoe. This file pre-computes the sensor's lane visibility at
each 100 ms simulation tick and is required at runtime for the ADAS sensor model. **Do not
author it manually — open the scenario in CANoe once to generate it.**

```xml
<sensors>
  <sensor name="FrontRadar" color="8036607" sensorId="1"
          posX="2" posY="0" posZ="0"
          apertureAngle="20" rotationAngle="0"
          range="60" detectionType="7"/>
</sensors>
```

### Event attributes (general)

- Always: `datatype="I"` `interpolation="const"` `defaultvalue="0"` `trigger="True"`
- Always contains an `<eventKey>` child element
- First keypoint **must** be at `time="0"`
- Value is binary: `1` = event on, `0` = event off

### Stationary stations (not on a route)

- Use `<stationaryStations>` container (child of `<scenario>`, after `<routes>`)
- Have `posX`, `posY`, `heading` instead of `offset`
- `Speed` attribute is forbidden

### Reference points (optional, on routes)

- Placed in `<refpoints>` inside `<stations>`, after all `<station>` elements
- Used for collision points, synchronization markers, reference locations

### tapes element

Always present but always empty: `<tapes/>`

---

## Minimal Valid Scenario Template

A minimal valid scenario template can be found in [examples/MINIMAL-SCN-EXAMPLE.scn]

---

## ADAS Scenario Example

A minimal ADAS emergency brake scenario in Cartesian mode can be found in [examples/ADAS-SCN-EXAMPLE.scn]
Two vehicles travel toward each other on parallel routes; the braking vehicle decelerates; 
the ego vehicle has a front radar sensor.

After generating this file, open it in CANoe once — CANoe will automatically produce
`ADAS-SCN-EXAMPLE_1_detections.xml` next to it (required for the radar sensor model).

---

## Workflow: Generating a New Scenario

1.  Determine: scenario purpose, road/location, number of vehicles, coordinate system
    (`cartesian` for ADAS / local geometry), event type (sensor only / none), total duration
2.  Cartesian: define route geometry in meters in a local XY plane (Y = direction of travel)
3.  Plan route points to match the described road geometry (more points = smoother curve)
4.  Plan stations: one HV (`hostvehicle="True"`), other traffic participants as needed
5.  Design speed profiles (km/h, linear keypoint interpolation)
6.  Add a `<sensors>` block on the host vehicle station with the appropriate sensor geometry
7.  Set `simtimemax` = ceil of the last keypoint time across all stations (whole seconds)
8.  Validate against `scenario.xsd` before writing
9.  Write the output file to the correct generated folder for the use case:
    - **ADAS** (sensor logfile derived): `ADAS/recording_NN/generated/<descriptive_name>.scn`
10. If the scenario contains sensors with `detectionType` including `Lanes` (bit 2, value `4`):
    open the `.scn` in CANoe once — CANoe will generate the required
    `<ScenarioName>_<sensorId>_detections.xml` file automatically