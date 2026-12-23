---
name: car2x-scenario-creation
description: |
  Describes how to create Car2x V2X scenarios (.scn) readable and executable by the CANoe Scenario Editor.
  Car2x scenarios use the geodetic (WGS-84) coordinate system and model ITS stations that broadcast
  V2X messages (CAM, DENM, SREM in Europe; BSM in the US and China). Creation can be based on a text
  prompt, GNSS route logs (KML/GPX), recorded V2X bus logfiles (.blf), or an existing .scn file
  (scenario variation).
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# car2x-scenario-creation

## instructions

1. Identify whether the scenario creation is based on a **text prompt**, **GNSS route
   logs** (`.kml`, `.gpx`), **V2X bus logfiles** (`.blf`), or whether the user wants to
   create a **scenario variation** based on an existing `.scn` file.
2. Load [references/scenario-guide.md](references/scenario-guide.md) to understand how to
   build Car2x `.scn` files (geodetic coordinates, ITS stations, V2X events).
3. Load [references/scenario.xsd](references/scenario.xsd) to understand the authoritative
   XML structure and all V2X event definitions (DENM, BSM, SREM).
4. Study the worked examples before writing:
   - [examples/EEBL-DENM-EXAMPLE.scn](examples/EEBL-DENM-EXAMPLE.scn) — a sender vehicle
     brakes and broadcasts an Emergency Electronic Brake Light DENM.
   - [examples/SREM-PRIORITY-EXAMPLE.scn](examples/SREM-PRIORITY-EXAMPLE.scn) — a public
     transport vehicle requests signal priority via SREM.

## Routing table

Load the matching source reference (or skill) depending on the identified input type:

| If the task touches | Load this file |
|---|---|
| **Text prompt** | [references/sources/from-prompt.md](references/sources/from-prompt.md) |
| **GNSS route logs** (KML/GPX) | [references/sources/from-gnss.md](references/sources/from-gnss.md) |
| **V2X bus logfiles** (`.blf`) | [references/sources/from-buslog.md](references/sources/from-buslog.md) — uses `assets/V2xExtractor.can` in CANoe via the `vector-canoe` MCP server |
| **Scenario variation** | skill `car2x-scenario-variation` (`../car2x-scenario-variation/SKILL.md`) |

If a task spans multiple areas — e.g. build a scenario from a prompt and then create
variations — open each matching file before you start writing.

For a `.blf`, `from-buslog.md` requires the user to confirm the station inventory and the DuT
before the `.scn` is built. Do not skip that step.

## Region / scope — no default

Car2x scenarios target one of three regions: **EU** (`scope="EU"`, ETSI ITS-G5: CAM/DENM/SREM),
**US** (`scope="US"`, SAE J2735 BSM), or **CN** (`scope="CN"`, Chinese C-V2X BSM). **There is no
default region — never assume EU.** If the region is not explicit in the prompt or source data,
**ask the user which region the scenario targets** before generating any V2X event attribute.
For a `.blf`, `from-buslog.md` describes how to detect the region from the log; a detected
region counts as explicit.
See `references/scenario-guide.md` for the US/CN BSM differences.

## Output

Generate the `.scn` file based on the loaded information. **Validate it against
`references/scenario.xsd` before delivering.** Ask the user where to save it. The user
**must** provide a path. **Do not** just save it somewhere. Create the folder if it is
not present. Inform the user when you are ready.

**Never change the root `<scenario name="my scenario">` attribute** — the schema fixes it to
the literal string `"my scenario"`. Renaming it to the scenario topic fails XSD validation.
The scenario identity comes from the **file name**, not this attribute.

**Write the scenario directly into the target file** (via the edit/file tools). **Do not**
print the full `.scn` XML into the chat — large inline XML blocks can abort the response.
A short summary of what was created (stations, speeds, V2X events, `simtimemax`) plus the
saved file path is enough.
