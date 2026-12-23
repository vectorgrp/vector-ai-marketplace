# Car2x Scenario Creation from V2X Bus Logfiles

Reconstructs ITS stations, their geodetic (GNSS) trajectories and the V2X messages they sent (CAM,
DENM, SREM in Europe; BSM in the US and China) from a recorded `.blf`.

Part of the skill `car2x-scenario-creation`. Paths below (`references/`, `examples/`, `assets/`) are
relative to that skill folder. Load first:

- `references/scenario-guide.md` — geodetic + V2X modelling rules.
- `references/scenario.xsd` — authoritative schema.
- `examples/EEBL-DENM-EXAMPLE.scn` and `examples/SREM-PRIORITY-EXAMPLE.scn`.

## 1. What a Car2x `.blf` actually contains

A Vector `.blf` is a **binary, compressed** container — it is **not** directly readable as text:

- File signature `LOGG`; the body is a sequence of `LOG_CONTAINER` objects whose payload is
  **zlib-compressed**. Each container holds inner objects prefixed with `LOBJ`.
- Car2x V2X traffic is carried as **WLAN / Ethernet frames with EtherType `0x8947`
  (GeoNetworking / ITS-G5)**. Inside sits GeoNetworking → BTP → the ITS facility message
  (CAM / DENM / SPAT / SREM), **ASN.1-UPER encoded** per the ETSI ITS standard.
- US (SAE J2735) and CN (CSAE 157 / 0053) logs carry the **BSM** instead, also ASN.1-UPER encoded.
- Consequence: neither a plain text read nor a generic CAN reader (e.g. `python-can`, which only
  yields CAN frames) exposes the V2X content. Full ASN.1-UPER decoding against the ETSI schemas
  would be required to read the messages from the raw bytes.

## 2. Scope: which logs can become a `.scn`

`scenario.xsd` only models the message types `CAM`, `DENM`, `SREM` and `BSM`. A log that contains
**only `MAP` / `SPAT`** (typical for an intersection recording) **cannot** be converted — say so
explicitly instead of producing a stripped-down scenario. Check the message inventory first.

## 3. Extracting the decoded messages

Do **not** build a custom ASN.1-UPER decoder. CANoe contains the ETSI ITS decoders; the job is to get
their output into a file the agent can read. Two paths are **dead ends** and must not be attempted:

- Logging Blocks cannot write Car2x packets to ASCII — CANoe reports *"Logging format for Car2x not
  supported! Only BLF format is supported for logging of packets."* Every such export stays empty.
- The `vector-canoe` MCP server cannot export the events of the Trace window (the `canoe-trace-search`
  skill only finds single events).

The working path is the CAPL node **`assets/V2xExtractor.can`**, which registers Car2x RX callbacks,
reads the decoded ASN.1 fields via the Car2x CAPL API and writes them to a CSV.

**Requirement:** CANoe with the Car2x option, driven through the `vector-canoe` MCP server
(plugin `canoe-core`). `Configuration_Manage` *Load* replaces the configuration open in CANoe, so
ask before loading if the user has one open.

### 3.1 Building an extractor configuration — one per region

One extractor configuration is needed **per region**, because the decoder needs that region's Car2x
database (EU `EU_ApplMsg.xml`, US `SAEJ2735_MsgSet.xml`, CN `CSAE157_MsgSet.xml` / `CSAE0053_MsgSet.xml`).

> **Never build one by swapping the database of an existing configuration.** This is the single most
> expensive mistake in this workflow. A CAPL node in the Simulation Setup is bound to a **database node**
> (`<database name> / <node name>`), and that binding is stored inside the `.cfg`. Remove the database
> the node is bound to and the node loses its Car2x network; the **entire `C2x*` CAPL library then
> disappears** and every
> program fails to compile with `unknown function "C2xGetThisTimeNS"`. The `.cfg` still *looks* right in
> the Database Setup, which is why this costs hours.
>
> If this has happened, do not try to repair the configuration; start again from a fresh copy of the
> region sample.

**Correct procedure** (confirmed by Vector's own documentation, which explicitly says: *"If you want to
create a new configuration, you should use a template configuration from the Car2x Demos/MoreExamples
folder of the Car2x sample configurations and develop it further... The Car2x database and an example
sender node are already contained in these sample configurations."* — building the database/network
assignment from scratch is **not** a supported workflow in CANoe at all, not even manually in the GUI;
copying an existing sample is the *only* documented way to start a new Car2x configuration, for anyone,
not just for this skill):

1. **Get a region sample configuration onto disk — no `.cfg` is shipped with this skill, and no CAPL/DB
   assembly happens from scratch.** The reliable, always-present source is Vector's own
   **`CANoe Sample Configurations`** product package, which every CANoe installation with the Car2x
   option provides independently of any customer project:
   `<Program Files (x86)>\Vector\Sample Configurations\CANoe Sample Configurations <version>\Car2x\
   {Car2xSystem.szc, V2xSystem.szc}` (search for the folder — the version segment varies; if there are
   several, take the one matching the running CANoe or ask). Ask the user for a working folder and
   unpack the sample into a subfolder per region (`<work folder>\EU`, `\US`, `\CN`). **A `.szc` is a
   plain ZIP archive.** Unpack it with the `tar` that ships with Windows; it works in every shell and
   accepts the extension:

   ```text
   mkdir "<work folder>\<region>"
   tar -xf "<sample>.szc" -C "<work folder>\<region>"
   ```

   The region template comes from the customer's own CANoe installation — the skill ships nothing but
   `V2xExtractor.can`.
2. Copy `assets/V2xExtractor.can` to `<config folder>\Nodes\V2xExtractor.can`. Inside the folder
   CANoe stores the path relatively, so the configuration stays portable.
3. Write `<config folder>\V2xExtractor.ini` (the node reads it at measurement start):

   ```ini
   [V2xExtractor]
   OutputPath=<absolute path of the output CSV>
   StopAfterSeconds=<recording length + 12, see 3.2>
   ; optional, defaults shown - 0 disables a check
   IdleSeconds=10
   NoDataSeconds=90
   MaxSeconds=1800
   ```

   Put the CSV into the working folder from step 1 unless the user names another place. Without
   the INI the node writes `v2x_extract.csv` into the configuration folder. `IdleSeconds` and
   `MaxSeconds` only apply without `StopAfterSeconds`.
4. Load the configuration: `Configuration_Manage` *Load* with the unpacked `.cfg`.
5. List the nodes with `Configuration_GetMetadata` on `Simulation/Networks/<network>/nodes`
   (EU: `Simulation/Networks/Car2x/nodes/<node>`); `Configuration_GetStructure` only shows the
   schema with placeholders.
   On the node from the table below run `SetProgramFile` with the copied `V2xExtractor.can`
   (`Configuration_Execute`). Do **not** insert a new node — a new node has no database binding.
   Run `SetActive` with `active = false` on **every other** node so they do not inject traffic.
6. Deactivate every Logging Block under `Analysis/LoggingConfigurations`, if there are any
   (`SetActiveStateLoggingConfiguration`, `active = false`). A Logging Block writing into the folder
   of the replayed `.blf` makes CANoe abort with *"file conflict between the Replay input file and
   the Logging output file"* — the only symptom is a measurement that never starts.
7. Replay Block, under `Simulation/Networks/<network>/replayBlocks`: remove blocks the sample brings
   along (`RemoveReplayBlock`), then `AddReplayBlock` with `file = <customer .blf>` and
   `name = V2xExtractorReplay`. For further logs, run `SetReplayFile` on that block instead.
8. `Configuration_CompileAll`, then `Configuration_Manage` *Save*. Compile errors appear in
   `WriteWindow_GetMessages`.

Check function names and parameters with `Configuration_GetFunctions` on the respective path before
calling them. Nothing in this procedure requires the CANoe GUI.

Region configurations (node to redirect in the last column):

| Region | Sample configuration | Source | Node to redirect |
|---|---|---|---|
| EU | `Car2xSystem.szc` → `Car2xSystem.cfg` | official **CANoe Sample Configurations** package | `DuT` |
| US | `V2xSystem.szc` → `V2xSystem.cfg` | official **CANoe Sample Configurations** package | `DuT_Simulator` |
| CN (CSAE 157 / 0053) | none shipped | ask the user for an existing CN Car2x configuration | a database-bound node, e.g. `Node` or `HV` |

> **CN has no shipped sample.** The `CANoe Sample Configurations` package only contains
> `Car2xSystem` and `V2xSystem`. Ask the user for a CN Car2x configuration, copy its folder into the
> working folder and build the extractor from the copy — never change the original. The compiled CAPL
> files (`*.cbf`) can be large and are rebuilt anyway, so leave them out:
> `robocopy "<configuration folder>" "<work folder>\CN" /E /XF *.cbf` (exit codes below 8 mean success).

Further pitfalls, all verified the hard way:

- Without the node layer `C2X_IL` the CAPL program fails to compile with `unknown function "C2x…"`.
  A copied sample configuration already has it — do not add it a second time.
- Register the callbacks in `on start`, not `on preStart`.
- **The extractor node also receives its own transmissions.** The node it replaces is a real simulation
  node whose database node sends cyclically (`GenMsgSendType=Cyclic`, `GenMsgCycleTime=100`), so the RX
  callback sees those frames too. They carry no payload but would keep the CSV growing and the idle
  check from ever firing. `V2xExtractor.can` therefore filters on the callback's `dir` parameter —
  **`dir == 0` is RX, everything else is TX** (verified empirically: one run reported `dirMask;3` with
  `skippedTx;489`). The counters are written to the CSV as `#meta` lines at `on stopMeasurement`;
  check them if a run behaves oddly.

A finished extractor configuration folder is **self-contained and can be copied to any PC** with CANoe
and the Car2x option: CANoe stores every path inside the configuration folder relatively. That is why
step 2 copies `V2xExtractor.can` into the folder — a node pointing at the skill's asset folder stores an
absolute path that does not exist elsewhere, and the node then silently has no program. Allow up to
~3 minutes for the first measurement on a fresh copy while CANoe compiles the nodes.

#### Editing `V2xExtractor.can` — CAPL traps

- **`raw` is a reserved word.** Naming a variable `raw` makes every line referencing it fail with a bare
  `parse error` and no further explanation. Cost: three build cycles.
- **Local `byte` arrays are rejected.** Use `char x[n]` and mask with `& 0xFF` when you need byte values.
- `snprintf` with the same buffer as both source and destination is unreliable — use a second buffer.

### 3.2 Running the extraction

1. Per `.blf`: `LoggingFile_Tool_GetStatisticsAndMetadata` on the `.blf`; recording length = time of
   the last object − measurement start, in seconds, rounded up. Write `StopAfterSeconds=<length + 12>`
   into `V2xExtractor.ini`. Without it the node falls back to the idle check, which takes any pause
   longer than `IdleSeconds` in the traffic for the end of the log and silently cuts the result.
2. `Measurement_Manage` *Start*.
3. Poll `Measurement_Manage` *GetStatus* until the measurement has stopped; wait about 30 s between
   two polls with the MCP server's `Helper_WaitHelper`. **`V2xExtractor.can` stops the measurement
   itself** (`stop()`), because a replay runs in real time and does not end with the logfile. Expect
   a total of about 25 s start-up + `StopAfterSeconds`: CANoe needs about 25 s after
   *Start* before measurement time runs, although the status already says running. On the first
   start of a fresh copy, add up to ~3 minutes for compiling. Do not stop the measurement yourself.
4. Read the `#meta` lines of the CSV. `stopReason` says why the node stopped:

   | `stopReason` | Meaning | Next step |
   |---|---|---|
   | `end` | `StopAfterSeconds` reached — the whole log was replayed | normal |
   | `idle` | `StopAfterSeconds` missing; no message for `IdleSeconds` | **do not use the CSV** — the first pause in the traffic ends the run; write `StopAfterSeconds` (step 1) and rerun |
   | `noData` | not a single CAM/DENM/SREM/BSM within `NoDataSeconds` | wrong region, or a MAP/SPAT-only log |
   | `maxSeconds` | `StopAfterSeconds` missing; `MaxSeconds` reached | **do not use the CSV** — it is cut; write `StopAfterSeconds` (step 1) and rerun |

   With `StopAfterSeconds` set, only `end` and `noData` can occur. `idle` and `maxSeconds` mean that
   step 1 was skipped; the CSV cannot show whether it is complete.

   The registration lines show return code `0` for every message type the region's database knows,
   `460100 (Message '<name>' not found)` for the others (e.g. BSM in EU — expected). The Write
   Window shows the same messages with severity *Error*; that is expected too.
5. **Copy the CSV to `<region>_<blfname>.csv` before the next run.** `openFileWrite` truncates the output
   on **every** measurement start, so the next run silently destroys the result.
6. If the CSV is missing or empty, read `WriteWindow_GetMessages` (filter text `V2xExtractor`): the
   node prints the resolved output path and the active stop settings at measurement start.

**Verify the result instead of trusting it.** Every setup mistake surfaces as the same symptom, an
empty or header-only CSV. A working configuration shows registration code `0` for the expected message
type, `stopReason;end`, and the sender identity field: `header.stationID` for CAM/DENM/SREM, `…id#hex`
for BSM. The identity field distinguishes "decoder ran" from "ASN.1 modules missing". Re-check after any
CANoe or ASN.1 update.

#### Picking the right region configuration

The customer supplies only a `.blf` and usually does not say which region it is from. Detect it, and
ask only if the detection fails:

1. `LoggingFile_Tool_GetStatisticsAndMetadata` on the `.blf` lists the database of the recording:
   `EU_ApplMsg` → EU, `SAEJ2735_MsgSet` → US, `CSAE157_MsgSet` / `CSAE0053_MsgSet` → CN. Start with
   that region.
2. Confirm it with the extraction. If the log names no database, run the extraction against each
   region configuration in turn with `NoDataSeconds=30` in the INI. A configuration whose database
   does not match stops with `noData`; the first one that produces rows is the right one.

Two of the shipped intersection logs contain **only MAP/SPAT** and will therefore produce nothing in
*any* configuration. Do not read that as a broken setup; check the log's message inventory and say so.

**Online mode + Replay Block** is the only combination that works:

- In *Offline* mode the `.blf` only feeds the analysis branch; Simulation Setup nodes do not execute,
  so the extractor produces nothing.
- In *Online* mode the Replay Block injects the log onto the simulated bus and the node runs.

### 3.3 CSV format

`V2xExtractor.can` writes one field per line (long format, `;` separated), so optional ASN.1 fields are
simply absent instead of producing ragged columns:

```
time_ns;msgType;station;msgIndex;field;value
1010480;DENM;RoadSideUnit 1;1;denm.management.eventPosition.latitude;488329133
1010480;DENM;RoadSideUnit 1;1;denm.situation.eventType.causeCode;3
```

`field` is the Car2x token path — identical to the field path shown in the Trace window's Detail View.
A field name ending in **`#hex`** carries an ASN.1 OCTET STRING rendered as hex digits (see below).

#### Units differ per standard — do not carry ETSI units over to BSM

| Quantity | ETSI (CAM/DENM/SREM) | SAE J2735 / CSAE (BSM) |
|---|---|---|
| Latitude / longitude | 1/10 µdeg (1e-7°) | 1/10 µdeg (1e-7°) |
| Speed | **cm/s** (`km/h = v * 0.036`) | **0.02 m/s** (`km/h = v * 0.072`) |
| Heading | **0.1°** | **0.0125°** |
| Vehicle length / width | dm | **cm** |

Applying the ETSI speed factor to a BSM halves the result — a 50 km/h vehicle silently becomes 25 km/h,
and the scenario still validates. Always check the derived speed against `distance / duration`.

#### Token paths differ per region

The BSM token path is **not** the same in the US and in China, because the US message is wrapped in a
`MessageFrame` (`SEQUENCE { messageId, value }`) whose `value` row is named `basicSafetyMessage`:

| Region | Root token path | Position | Identity |
|---|---|---|---|
| US (J2735) | `value.basicSafetyMessage.coreData.` | `lat`, `lon`, `elev` | `id` |
| CN (CSAE 157 / 0053) | `bsmFrame.` | `pos.lat`, `pos.lon`, `pos.elevation` | `id` |

> **Do not guess token paths for an unfamiliar region.** Grep the region's sample CAPL nodes for `C2xGet`
> — e.g. `V2xSystem\Nodes\ScenarioControl.can` contains the literal
> `bsmData.value.basicSafetyMessage.coreData.id.string`. Two wrong guesses cost two full extraction runs.

#### Identifying stations

> **Do not identify stations by the `station` column.** It comes from `C2xGetStationHandle` and is only
> mostly right: in a two-sender simulation it mapped both senders correctly, but on the roadworks log it
> reported the local node for 524 of 540 messages. Use it at most as a human-readable label.

- **CAM / DENM / SREM (EU):** group by **`header.stationID`**, the authoritative ITS sender identity.
- **BSM (US/CN):** there is **no `header.stationID`**. The sender identity is `coreData.id` /
  `bsmFrame.id`, an OCTET STRING (4 bytes US, 8 bytes CN) holding a *temporary* ID. Read it from the
  **`…id#hex`** field; the plain integer field is frequently `0` and useless. Neither US nor CN BSM
  carries a `stationType` — derive it from `size.length`/`size.width` or ask the user.

  ```
  value.basicSafetyMessage.coreData.id#hex   58915644            (US, 4 bytes)
  bsmFrame.id#hex                            44E5D095F32A59DD    (CN, 8 bytes)
  ```

> **Discard invalid positions before building a route.** A CAM may carry
> `latitude`/`longitude` = `900000001` (the ASN.1 "unavailable" value) **or plain `0`** when the sender
> has no GNSS fix yet. In the validation run **653 of 1250 CAM (52 %) had `latitude = 0`** — feeding
> those into a route drags it to Null Island. Filter both values.

> **Mind the two different position structures.** CAM and DENM use `ITS_Container` with
> `latitude` / `longitude`. SREM uses `DSRC.Position3D` with `lat` / **`lon`** — not `long`, not
> `longitude`. Getting this wrong costs you the longitude silently: the token simply reports as
> unavailable and the station ends up on the prime meridian.

> **The SREM request container is optional.** In the validation run 2 of 60 SREM carried
> `header.stationID`, `requestor.type.role` and the requestor position, but no
> `srm.requests.[0]` fields at all. Skip those messages instead of assuming the fields exist.

A station's trajectory comes from **CAM** (EU) or from **BSM** (US/CN) — both carry the sender's own
position. A log containing only DENM (or only DENM from a single station) yields exactly one stationary
station and an empty `<routes />` — say so explicitly instead of inventing a route or a DuT vehicle.

## 4. From decoded messages to a `.scn`

Once decoded V2X messages (with timestamps) are available:

1. **Report the station inventory and let the user confirm it before building anything.** Users ask
   for this explicitly ("find out how many different stations occur in the log"), and it is the last
   point at which wrong assumptions are cheap to correct. Group by `header.stationID` (EU) or by the
   `…id#hex` field (US/CN BSM) and report per station: station type, message types with counts,
   whether usable positions exist, and the time range covered. Then state which station you propose
   as the DuT and wait for confirmation.

   ```
   Found in MyLog.blf: 2 stations
     Station 11  PassengerCar  1078 CAM               position available, t = 65..191 s
     Station 7   PassengerCar   172 CAM, 1198 DENM    position available, t = 67..191 s

   Proposal: station 11 as DuT. Build the scenario?
   ```

   Name any station that has **no** usable position here rather than silently emitting it as a
   stationary station with an empty route. Also name any station that appears only after the start
   of the log or disappears before its end, and say how you will model it (see step 3).
   If a station disappears and later reappears at a different position (e.g. a looped source
   simulation), ask the user how to model it; do not invent the missing motion.

2. **Identify stations.** Group by `header.stationID` (EU) or by the `…id#hex` field (US/CN BSM) —
   **not** by the CSV `station` column. Each distinct station becomes a `<station>` (assign a unique
   positive `trackingid`; set `stationtype` from the message where known, otherwise `Undefined`).
   Decide with the user which station is the DuT.
   - The ETSI `stationType` is a 0–15 enum, but `.scn` only accepts three values. Map it:
     `5` (passengerCar) → `PassengerCar`, `15` (roadSideUnit) → `RoadSideUnit`, **everything else**
     (including truck `6`, bus `7`, motorcycle `8`, pedestrian `1`, cyclist `2`) → `Undefined`, and
     express the vehicle class through `length` / `width` / `height` instead.
   - **CAM and BSM carry the sender's own position** (`cam.camParameters.basicContainer.referencePosition`
     resp. `…coreData.lat/lon` / `bsmFrame.pos.lat/lon`).
     A DENM's `eventPosition` is the position of the *event*, not of the sender. If a station sends only
     DENM, placing it at the event position is a plausible approximation for a stationary RSU, but it is
     an assumption — mark it as such with an XML comment on the station and mention it in your summary.
3. **Reconstruct routes.** From each station's CAM/BSM position series (latitude/longitude over time),
   build a geodetic route: `<point x="<longitude>" y="<latitude>" />`.
   - Convert decimals to the `.scn` locale format: **comma** decimal separator (`9.0961` → `9,0961`).
   - Preserve chronological order.
   - **Decimate.** Logs are recorded at 10 Hz, so a two-minute drive yields >1000 positions; putting all
     of them into a route is unusable in the editor. Reduce with **Douglas-Peucker at ~0.2 m tolerance**
     (well below lane width, so the geometry is preserved) and report the resulting point count and the
     maximum deviation. On a straight track Douglas-Peucker collapses to 2–3 points; add evenly spaced
     points so the route stays readable, and say that you did.
   - **Stations that appear late or disappear early.** A `.scn` station exists for the whole
     scenario. By default, let it stand at its first valid position (`Speed` 0) until its first
     message and at its last valid position after its last message. Mark this with an XML comment on
     the station and mention it in the summary. A station that never moves goes into
     `<stationaryStations>` as usual. This does not cover a station that reappears at a different
     position; ask the user (see step 1).
   - Dimensions: take `length` / `width` from the log. If the log has no height (CAM and BSM carry
     none), use `1,5` m for vehicles. A reported length or width of 0 means unknown; keep it and
     mention it in the summary.
4. **Speed profile.** Derive `Speed` keypoints (km/h) for each moving station — from the message's speed
   field using the **per-standard factor** in section 3.3, or from position deltas over time.
   Cross-check against `distance / duration` before writing the file.
5. **V2X events.** For each DENM / SREM / BSM the station transmitted, add the corresponding event
   attribute with an `<eventKey>` and its required nested sub-attributes, using the message time as the
   keypoint time (first keypoint at `time="0"`). Map decoded fields to sub-attributes per `scenario.xsd`
   (e.g. DENM `CauseCode` / `SubCauseCode`; SREM `Region` / `Id` / `RequestId` / `RequestType`).
   - **Deduplicate repeated DENM.** A DENM is retransmitted at 1–2 Hz for as long as the event lasts, so
     540 messages in the log do **not** mean 540 events. Group by
     `originatingStationID + sequenceNumber + causeCode` and split a group into separate events only
     where there is a clear time gap (several times the repetition interval). Do **not** use
     `detectionTime` as the key — it is not stable across retransmissions in the sample logs. Emit one
     event keypoint pair (on / off) per group, not one per message.
   - **Switching an event off.** If a message type is still being sent when the log ends, the
     recording ended, not the event: keep it on until `simtimemax` (no off keypoint). If it stops
     before the log ends, switch it off at the last message plus one repetition interval.
   - **BSM is modelled as an event too** — `Events_BSM` with
     `<eventKey name="BasicSafetyMessage" protocol="BSM" scope="US"|"CN" />`. Do **not** substitute CAM
     for a US/CN log; CAM is not modellable as an event attribute at all. `VehicleEventsFlags` is
     mandatory: take it from `…partII[<i>].partII_Value.vehicleSafetyExt.events` (US) or
     `bsmFrame.safetyExt.events` (CN); if the log has none, use `0`. Take `Lights` from
     `…vehicleSafetyExt.lights` (US) or `bsmFrame.safetyExt.lights` (CN). The CSV values of these
     bit strings are the scenario flag values (verified in both regions). Map the constant log
     fields onto the optional sub-attributes (`Transmission`, `WheelBrakes`, `Traction`, `Scs`,
     `BrakeBoost`, `AuxBrakes`; CN additionally `BrakePedal`, `AntiLockBrake`,
     `EmergencyExtResponse`, `EmergencyExtSirenUse`, `EmergencyExtLightsUse`). Not for US:
     `AntiLockBrake` — CANoe 21.0.80 cannot encode it (see the known US issues in the BSM
     section of `scenario-guide.md`). See that section for the enums.
6. **Duration.** Set `simtimemax` = ceil of the last message/keypoint time. If the log does not start at
   `t = 0`, either normalise all timestamps to zero **or** keep the offset and make sure the route is long
   enough to cover `speed * simtimemax` — otherwise the station runs off the end of its route. State
   which of the two you chose.
   Even with normalised timestamps, the decimated route can come out a few metres shorter than the
   distance the `Speed` keypoints integrate to (Douglas-Peucker cuts corners, the speed field is
   rounded). Then extend the last route segment along its heading by the missing distance plus a few
   metres. Do not change the `Speed` keypoints — they come from the log. Mention the extension in
   the summary.
7. **Validate against `scenario.xsd` before delivering.** Ask the user for the target path; the user
   **must** provide one.

## 5. Reference sample data

### US / China (BSM) — all verified end to end

| Log | Region | Content |
|---|---|---|
| `V2xSystem/Logging_T001.blf` | US | 1138 BSM, 1.1–114.8 s, one moving station (Michigan), constant 80.4 km/h |
| `CV2xDay1Scenarios/Logging.blf` | CN 157 | 569 BSM, 0–56.8 s, one moving station (Shanghai), 0–50 km/h |
| `CV2xScenarioGLOSA/Logging…T001.blf` | CN 0053 | 400 BSM, 0.07–40.0 s, straight line, constant 35 km/h |
| `CV2xConnector/Logging_T001.blf` | CN 157 | 326 BSM, **stationary** — a single position, no route |
| `CV2xSignalizedIntersectionTest/LGE_…T001/T002.blf` | — | **not convertible**: zero CAM/DENM/SREM/BSM, MAP/SPAT only |

All of these carry exactly one station. BSM fields verified in these logs: `msgCnt`, `id`, `secMark`,
position, `speed`, `heading`, `accelSet.lon`, `size.length`, `size.width`, `transmission`. `brakes.*` is
not in every log (`CV2xConnector` has none); model only the fields that are present. US additionally has
`elev`, `angle`, `accelSet.lat`, `accelSet.yaw`. Fields reported as unavailable in these logs
(`angle = 127`, `accelSet.lat = 2001`, `elev = 0`) must be discarded, not modelled.

### Europe (CAM / DENM / SREM)

- Roadworks-warning log (convertible): `Car2xRoadworksTrailerTest/Logfiles/RWW-LC.blf`
  Verified content: 540 DENM from a single station (`header.stationID = 1`, `stationType = 15`
  RoadSideUnit), 2 Hz over 269.5 s, no CAM and no SREM. Yields one stationary station, no route.
- Intersection log (**not** convertible — use only to verify the scope check):
  `Car2xSignalizedIntersectionTest/Logfiles/DemoIntersection.blf`
  Verified by running the extractor against it: **zero** CAM, DENM and SREM (output was the CSV header
  only). Its content is MAP/SPAT, which `scenario.xsd` does not support.

> Neither sample log contains CAM. The CAM token paths in `V2xExtractor.can` were therefore validated
> against a **live simulation** instead: `Car2xDay1Scenarios` with `Car2xScenario_EEBE.scn` on
> `Routes/DemoRouteFile.kml`, ego at 50 km/h. Result: 1250 CAM from two stations
> (`stationID 11` = ego, `stationID 7` = braking vehicle, which also sent DENM), all 11 CAM fields
> populated, reconstructed track matching the KML route start to ~0.5 m.
>
> **SREM** was validated the same way with `Car2xPublicTransportPrioritySREM` + `Standard_SREM.scn`
> (point the existing `TSC` node at `V2xExtractor.can`; that only costs the SSEM reply, the SREM sender
> keeps running). 60 SREM, all 8 token paths correct after fixing `lon`. All three message types are
> therefore verified.

To reproduce that setup: open the config, point the existing `Sender_VB` node's *Node/Program file* at
`V2xExtractor.can` (do **not** insert a new node - the database ECU is already assigned, and do **not**
add `C2X_IL`, it is already present), then start the measurement, the ego simulation and the scenario.
Give the Scenario Control panel an **absolute** route path; the relative default resolves against the
CANoe process working directory and fails.
