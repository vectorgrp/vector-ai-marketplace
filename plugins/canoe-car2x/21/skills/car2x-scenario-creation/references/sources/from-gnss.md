# Car2x Scenario Creation from GNSS Route Logs

Converts a recorded geographic track (.kml, .gpx) into a geodetic route with ITS stations that can
broadcast V2X messages (CAM, DENM, SREM in Europe; BSM in the US and China).

Part of the skill `car2x-scenario-creation`. Paths below are relative to that skill folder. Load first:

- `references/scenario-guide.md` — geodetic + V2X modelling rules.
- `references/scenario.xsd` — authoritative schema.
- `examples/EEBL-DENM-EXAMPLE.scn` — station + DENM template.

## Input formats

- **KML** (`.kml`): coordinates live in `<LineString><coordinates>` as newline-separated
  `longitude,latitude,altitude` triples. **Decimal separator is a period (`.`)** and the comma
  separates the three fields, e.g. `9.09618,48.82255,0`.
- **GPX** (`.gpx`): track points are `<trkpt lat="..." lon="..."/>` elements (attributes, period decimals),
  grouped under `<trk><trkseg>`. Route points may instead be `<rtept>`.

## instructions

1. Parse the GNSS file and extract the ordered list of `(longitude, latitude)` points. Ignore altitude.
2. **Convert coordinates to the `.scn` locale format** — this is the critical step:
   - KML/GPX use a **period** decimal separator; the `.scn` requires a **comma** (`9.09618` → `9,09618`).
   - In the `.scn`, a route point is `<point x="<longitude>" y="<latitude>" />` (x = longitude, y = latitude).
3. Build one `<route>` whose `<points>` are the converted track points (order preserved). Keep the point
   density from the log; you may thin near-collinear points, but keep enough for the curve shape.
4. Place the ITS stations:
   - Ask (or infer from the prompt) how many stations, their `stationtype`, which is the DuT, and their
     `offset` along the route.
   - Assign a unique positive `trackingid` to each station.
5. Design the speed profile per moving station (km/h keypoints). If the log carries timing/speed, derive it;
   otherwise ask or assume a constant speed and state the assumption.
6. Add any V2X events the user wants the stations to send (DENM / SREM …) as described in
   `scenario-guide.md` and the examples. A pure route without a specified V2X event yields a CAM-only
   scenario (awareness from motion) — confirm with the user whether that is intended.
7. Set `simtimemax` from the last keypoint time. **Validate against `scenario.xsd` before delivering.**
8. Ask the user for the target path; the user **must** provide one. Do not save the file arbitrarily.

## Notes

- A large GNSS track can contain hundreds of points; that is fine — the route may have many `<point>`
  elements. Ensure the route stays long enough that moving stations remain on it for the whole
  `simtimemax` (a semantic rule from the schema).
- Reference route file in the demo data: `Car2xDay1Scenarios/Routes/DemoRouteFile.kml`.
