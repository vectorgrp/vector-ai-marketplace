# CANoe.Car2x

> **AI results are nondeterministic**
>
> AI results differ from run to run. Always open generated scenarios in the CANoe Scenario Editor and review them before you use them for testing. For the video vs. SPAT analysis, only the status and numbers in the generated report count.

The `canoe-21-car2x` plugin helps you with two CANoe.Car2x tasks:

- **V2X scenarios:** create and vary Car2x scenarios (`.scn` files) for the CANoe Scenario Editor from a text prompt, a GNSS route log, a recorded V2X bus logfile or an existing scenario.
- **Video vs. SPAT:** check whether the traffic lights in an intersection video switch when the recorded SPAT (Signal Phase and Timing) messages say they do.

It extends the CANoe plugin `canoe-21-core` for the CANoe.Car2x option: it has no MCP server of its own and works through the CANoe MCP server. It consists of one agent and three skills. Car2x scenarios use the **geodetic** coordinate system (WGS-84) and model ITS stations (vehicles, roadside units) that broadcast V2X messages: CAM, DENM and SREM in Europe, BSM in the US and China.

## Requirements

- **CANoe 21 or later** with its requirements, see [CANoe](../../canoe-core/21/README.md#requirements).
- **The CANoe.Car2x option and the Scenario Editor**, so you can open and check the generated files.
- **For bus logfiles and the video vs. SPAT analysis:** the **CANoe Sample Configurations** with the Car2x samples (`Car2xSystem.szc` for Europe, `V2xSystem.szc` for the US). The agent builds its working configurations from these samples and drives CANoe through the CANoe MCP server. Vector doesn't ship a Chinese sample, so for China you must provide a Car2x configuration with the Chinese message set.
- **For the video vs. SPAT analysis:** Python 3.9 or later with `numpy` and `opencv-python`, and an LLM that can view images. The agent has to look at the lamp images to confirm lamp positions.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

> **Model recommendation**
>
> Scenario generation includes coordinate and speed calculations, and the SPAT analysis requires image review. Use a large model with a high reasoning effort and image support for the best results.

## Plugins

Install `canoe-21-car2x` together with `canoe-21-core` and `vector-ai-knowledge` with the commands below.

| Plugin | `canoe-21-car2x` |
| --- | --- |
| Depends on | [`canoe-21-core`](../../canoe-core/21), [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | none, uses the CANoe MCP server (`vector-canoe`) |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-21-car2x`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-car2x/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-21-car2x@vector-ai-marketplace`<br>installs `canoe-21-core` and `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-21-car2x`, `canoe-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-car2x/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The agent uses the Vector AI Knowledge Server (tool `search`) whenever the skills don't cover a question.

### Agent

| Agent | Purpose |
| --- | --- |
| `canoe-car2x` | Assistant for CANoe.Car2x use cases. Creates and varies scenarios, validates every generated file against the scenario schema and runs the video vs. SPAT analysis. It refuses tasks that are not Car2x-related, including ADAS scenarios. |

### Skills

| Skill | Use it when you have… | Result |
| --- | --- | --- |
| `car2x-scenario-creation` | a text prompt, a GNSS route log (`.kml`, `.gpx`) or a V2X bus logfile (`.blf`) (entry point for any scenario task) | One new `.scn` file. Identifies the input type, loads the `.scn` guide and XSD schema and the matching source instructions, or routes to `car2x-scenario-variation` |
| `car2x-scenario-variation` | an existing `.scn` file and a list of parameters to vary | One `.scn` file per variation |
| `car2x-video-spat-analysis` | an intersection video (`.avi` + `.VideoSync`) and the V2X logfile (`.blf`) recorded in the same CANoe measurement | A report per recording with status, signal group assignment and the delay of every lamp change |

`car2x-video-spat-analysis` is independent of the scenario skills. It doesn't create or read `.scn` files.

`car2x-scenario-creation` also ships reference material that `car2x-scenario-variation` relies on as well:

- `references/scenario-guide.md`: rules for valid Car2x `.scn` files (geodetic coordinates, routes, stations, speed keypoints, V2X events, US/CN BSM differences)
- `references/scenario.xsd`: the formal schema including all V2X event definitions. It's treated as the authoritative source.
- `references/sources/from-prompt.md`, `from-gnss.md` and `from-buslog.md`: input-specific instructions for creating a scenario from a text prompt, a GNSS route log or a V2X bus logfile
- `examples/EEBL-DENM-EXAMPLE.scn` and `examples/SREM-PRIORITY-EXAMPLE.scn`: templates for an emergency brake warning (DENM) and a public transport priority request (SREM)
- `assets/V2xExtractor.can`: CAPL node that lets CANoe decode the V2X messages of a `.blf` (used by `from-buslog.md`)

`car2x-video-spat-analysis` ships its own files in `assets/`: two CAPL nodes that decode SPAT with CANoe, and the Python script `spat_video.py` that pairs recordings, locates the lamps and runs the analysis.

```mermaid
flowchart LR
    U[Your request] --> M[car2x-scenario-creation]
    U --> S[car2x-video-spat-analysis]
    M -->|text description| P[references/sources/from-prompt.md]
    M -->|KML / GPX| G[references/sources/from-gnss.md]
    M -->|.blf| B[references/sources/from-buslog.md]
    M -->|existing .scn| X[car2x-scenario-variation]
    P & G & B & X --> O["Validated .scn file(s)"]
    S --> R["Report per recording (.txt / .json / images)"]
```

## Test it

Verify the installation:

- **Claude Code**: `/skills` lists the three skills `car2x-scenario-creation`, `car2x-scenario-variation` and `car2x-video-spat-analysis` and `/agents` lists `canoe-car2x`.
- **VS Code / Copilot**: the agent `canoe-car2x` can be selected in the chat window.

Then select the `canoe-car2x` agent and create a first scenario, for example with the prompt from [Create a Scenario from a Text Prompt](#create-a-scenario-from-a-text-prompt).

## General Behavior

Every workflow follows the same rules:

- **You choose the output location.** The agent always asks where to save the results and does not save until you provide a path. It creates the folder if it doesn't exist.
- **Your originals stay untouched.** Input files and CANoe configurations are only read. Results and working copies are always written as new files.
- **Missing information is requested, not invented.** If important parameters are missing, the agent asks for them. It states any assumptions it makes in its final summary.
- **There is no default region.** If your request doesn't make clear whether it targets Europe (EU), the US or China (CN), the agent asks. It never assumes Europe. For a bus logfile, it detects the region from the log and asks only if that fails.
- **Every scenario is validated** against `scenario.xsd` and the scenario guide before it is delivered.
- **Decimal separator:** the `.scn` format uses a comma (`x="9,0961"`), not a period. Keep this in mind when you edit generated files by hand.

## Workflows

### Create a Scenario from a Text Prompt

Describe the traffic situation. The more of the following information your prompt contains, the fewer follow-up questions you get:

| Topic | Information |
| --- | --- |
| Region | EU (CAM, DENM, SREM), US (BSM) or CN (BSM) |
| Location and routes | Real-world coordinates or a described road; number and shape of the routes. Without coordinates the agent picks a plausible route and states this. |
| ITS stations | Number, role and type, which one is the device under test (DuT), route and offset, moving or stationary (roadside unit) |
| Behavior over time | Speed keypoints in km/h for each moving station |
| V2X messages | Which station sends what and when, e.g. DENM with cause code (emergency brake, road works) or SREM (signal priority request). CAMs follow implicitly from station motion. |
| Duration | Scenario length in seconds. If omitted, the agent derives it from the last keypoint. |

Example prompt:

> `Create a Car2x scenario for Europe: a vehicle drives at 80 km/h on a straight road behind the DuT, sends CAMs and after 4 s brakes to standstill within 5 s while sending an EEBL DENM. Save the result to C:\Car2x\Scenarios\eebl.`

### Create a Scenario from a GNSS Route Log

Provide a `.kml` or `.gpx` file. The agent converts the track points into a geodetic route (period to comma decimals, order preserved) and places the stations on it. It asks for the number and type of stations, their offsets and speeds if the log doesn't contain them. A route without any V2X event results in a CAM-only scenario; the agent asks whether that is what you want.

Example prompt:

> `Create a Car2x scenario (EU) from C:\Car2x\Routes\DemoRouteFile.kml. The DuT drives the route at 50 km/h; a second vehicle starts 40 m ahead at 50 km/h and sends a road works DENM after 10 s. Save it to C:\Car2x\Scenarios\from-gnss.`

### Create a Scenario from a V2X Bus Logfile

Provide the `.blf` file. A `.blf` is a compressed binary container, and the V2X messages inside are ASN.1-UPER encoded. The agent therefore doesn't parse the file itself: it lets CANoe decode the messages. To do this, it loads an extractor configuration built from the Car2x sample of the matching region into the running CANoe, replays the logfile and writes the decoded messages to a CSV file. The extractor configuration and the CSV are written to the working folder you name, never next to your originals.

Behavior worth knowing:

- **Only CAM, DENM, SREM and BSM can become a scenario.** Logs that contain only MAP/SPAT (typical for intersection recordings) can't be converted, because `scenario.xsd` doesn't model these messages. The agent tells you so instead of producing a stripped-down scenario.
- **CANoe must be running**, because the agent controls it through the `vector-canoe` MCP server. Loading the extractor configuration replaces the configuration open in CANoe; the agent asks first. The replay runs in real time, so the extraction takes about as long as the recording plus roughly half a minute; the first run takes a few minutes longer because CANoe compiles the configuration.
- The agent detects the region from the database named in the log and confirms it with the extraction. If the log doesn't name a database, it tries the region configurations one after the other.
- Before building the scenario, the agent **shows the station inventory** (stations, message types and counts, time range) and proposes a DuT. Confirm or correct it.
- Routes are reconstructed from the CAM/BSM positions and reduced to a readable number of points (max. deviation about 0.2 m). Repeated DENMs are merged into one event per occurrence, not one per message. An event that is still being sent at the end of the log stays active until the end of the scenario.
- A scenario station exists for the whole scenario. A station that appears in the log only later or disappears before its end stands at its first or last position for the rest of the time; the agent marks this in the file and in its summary. If a station reappears at a different position, the agent asks you how to model it.
- For China, you need to provide a Car2x configuration with the Chinese message set.

Example prompt:

> `Create a scenario from C:\Car2x\Logs\RWW-LC.blf. Save it to C:\Car2x\Scenarios\from-log.`

### Create Variations of an Existing Scenario

Provide an existing `.scn` file and describe what should change in each variation. Use **exactly the names from the `.scn` file** for stations, routes and events. The agent refuses to work with ambiguous or wrong names.

Typical variations:

- **Speed**: e.g. station `Sender` is 1 km/h faster in each variation
- **Distance**: e.g. the offset of station `Sender` increases by 1 m in each variation
- **Routes**: e.g. `Route 1` gets 1 m shorter or differently aligned in each variation
- **DENM**: trigger time, `CauseCode` / `SubCauseCode`
- **SREM**: request parameters such as `RequestType`
- Any combination of the above

Each variation is written as its own file. The name of the original file is extended by `_varNN`, e.g. `Car2xScenario_EEBE.scn` → `Car2xScenario_EEBE_var01.scn`, `Car2xScenario_EEBE_var02.scn`, and so on.

Example prompt:

> `Create 5 variations of C:\Car2x\Scenarios\eebl.scn: in each variation, the DENM of station "Sender" is triggered 0.5 s later than in the previous one. Save them to C:\Car2x\Scenarios\eebl-variations.`

### Compare an Intersection Video with SPAT

Provide the recordings of a CANoe measurement: the V2X logfile (`.blf`) and the video (`.avi` plus the `.VideoSync` file with the frame timestamps). Without the `.VideoSync` file there is no timing and the analysis is not possible. Before starting, the agent collects:

| Topic | Information |
| --- | --- |
| Recordings | Folder with the `.blf` files and folder with the videos |
| Selection | All recordings or only some of them |
| Output folder | Must not be the folder with the originals |
| Delay limit | Maximum allowed delay in ms, or "measurements only". The agent never invents a limit. |
| Region | EU (ETSI), US (SAE J2735) or CN (CSAE 53). For CN, also the path to your Chinese Car2x configuration. |
| Optional | Known intersection and signal group of the filmed traffic lights (used as a cross-check only) |

The workflow:

1. **Pair recordings and videos.** File numbers don't have to match. A pair counts as proven only if the `.blf` and `.VideoSync` carry the same measurement ID and their recording times overlap. Otherwise the agent asks you which video belongs to which recording.
2. **Decode SPAT.** The agent loads a working copy of the Car2x sample into the running CANoe through the `vector-canoe` MCP server, replays each `.blf` and writes the decoded SPAT to `spat_<blf>.csv`. If you have a configuration open in CANoe, the agent asks first; no measurement may be running. Replay runs in real time (recording length plus a few seconds).
3. **Locate the lamps.** The agent computes a brightness image of the video with numbered candidates, writes a lamp file with the positions of the signal heads and checks it. It looks at the images to confirm each position and to exclude candidates that are not lamps (e.g. vehicles). If it can't decide, it asks you and shows the image.
4. **Analyze.** The script assigns every signal head to its SPAT signal group automatically and measures the delay of every lamp change.
5. **Resolve open points.** If lamp changes can't be explained or a signal group isn't certain, the agent shows you the evidence and asks you to decide, e.g. whether a truck covered the light (harmless) or the light really didn't match (finding).

The report states one of these results:

| Status | Meaning |
| --- | --- |
| `OK` | All checkable lamp changes match SPAT and are within the delay limit. |
| `NOT OK` | At least one delay is above the limit or you confirmed a real mismatch. |
| `MEASUREMENTS ONLY` | No delay limit was given; the report lists the measured delays without a verdict. |
| `OPEN` | No verdict yet: open points need a decision. Never read this as OK. |

Example prompt:

> `Check whether the traffic lights in the video match SPAT. Recordings: C:\Car2x\Logs, videos: C:\Car2x\Logs\Videos, only CNOE_A_T003.blf, delay limit 300 ms, region EU. Output to C:\Car2x\Results\spat.`

Behavior worth knowing:

- **Numbers come from the report only.** The agent copies every delay, count and status from `<blf>_vs_<video>.txt` and doesn't compute its own values.
- **Accuracy:** SPAT arrives about every 100 ms, the video has a frame about every 33 ms. The measured delay includes the camera latency; for an absolute statement the camera must be calibrated once.
- **Forwarded SPAT copies (EU):** many ETSI SPAT messages arrive twice, directly from the roadside unit and re-broadcast by another station. The copies are discarded, and the report lists how late they were.
- **Outputs** in the output folder: `<blf>_vs_<video>.txt` (report), `.json` (same content, machine-readable), `<video>_lamps.png` (lamp positions) and, if needed, `<blf>_vs_<video>_unexplained.png` (frames around unexplained changes).

## Troubleshooting

| Problem | What to do |
| --- | --- |
| The agent doesn't start working and only asks questions | Required information is missing, often the output path, the region or exact station/route names. Answer the questions or add the information to your prompt. |
| The Scenario Editor refuses to open the file | Check that decimal values use a comma and that the root element is still `<scenario name="my scenario">`. Ask the agent to validate the file against `scenario.xsd` again and to explain the result. |
| A bus logfile results in no scenario | The log probably contains only MAP/SPAT, or the region configuration doesn't match. Ask the agent for the message inventory of the log. |
| The agent can't reach CANoe | Start CANoe before your AI tool, so the `vector-canoe` MCP server can connect, and stop any running measurement. See also [Troubleshooting](../../canoe-core/21/README.md#troubleshooting) on the CANoe page. |
| The Car2x samples aren't found | Install the CANoe Sample Configurations with the Car2x samples, or name a suitable Car2x configuration yourself. |
| The SPAT analysis stops at the lamp positions | The model must be able to view images. Select a model with image support, or look at `<video>_lamps.png` yourself and confirm the positions to the agent. |
| The status stays `OPEN` | Open the report's `Open` list. Points marked `[User]` need your decision; the agent asks you about them. |
| The agent refuses a request | The agent is limited to Car2x use cases. For ADAS scenarios, use the `canoe-adas` agent of the [CANoe.ADAS plugin](../../canoe-adas/21); for other CANoe tasks, use the agents of the `canoe-21-core` plugin. |

## Scope and Limitations

- Scenarios are generated in the **geodetic** coordinate system (WGS-84). Supported V2X events are CAM (implicit), DENM, SREM and BSM. MAP and SPAT can't be modeled in a scenario.
- Vector doesn't ship Chinese Car2x sample configurations. For China, both the bus logfile workflow and the SPAT analysis need a configuration from you.
- The video vs. SPAT analysis was tested with Europe recordings. For the US and China, SPAT decoding was tested with real Chinese logs and a synthetic US log; no US or Chinese videos were available.
- The SPAT analysis needs a fixed camera that films the signal heads, and the video must be recorded in the same CANoe measurement as the `.blf`.

## Customize the Assets

The agent (`canoe-car2x.agent.md`), the skills (`SKILL.md`) and their references are plain Markdown files. You can adapt them to your needs. For example, you can add frequently used station setups or locations to `car2x-scenario-creation/references/sources/from-prompt.md`, so you don't have to repeat them in every prompt.
