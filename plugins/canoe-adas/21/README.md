# CANoe.ADAS

> **AI results are nondeterministic**
>
> AI results differ from run to run. Always open generated scenarios in the CANoe Scenario Editor and review them before you use them for testing.

The `canoe-21-adas` plugin helps you create and vary ADAS scenarios (`.scn` files) for the CANoe Scenario Editor. It extends the CANoe plugin `canoe-21-core` for the CANoe.ADAS option: it has no MCP server of its own and works through the CANoe MCP server. It consists of one agent and two skills. The agent knows the `.scn` format and loads the matching instructions for your input: a text prompt, a video, a bus logfile or an existing scenario.

## Requirements

- **CANoe 21 or later** with its requirements, see [CANoe](../../canoe-core/21/README.md#requirements).
- **The CANoe.ADAS option and the Scenario Editor**, so you can open and check the generated files.
- To create scenarios from videos, an LLM that can process videos or images. If it only handles images, you also need [ffmpeg](https://ffmpeg.org/) to extract screenshots.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

> **Model recommendation**
>
> Scenario generation includes geometry and speed calculations. Use a large model with a high reasoning effort for the best results.

## Plugins

Install `canoe-21-adas` together with `canoe-21-core` and `vector-ai-knowledge` with the commands below.

| Plugin | `canoe-21-adas` |
| --- | --- |
| Depends on | [`canoe-21-core`](../../canoe-core/21), [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | none, uses the CANoe MCP server (`vector-canoe`) |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-21-adas`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-adas/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-21-adas@vector-ai-marketplace`<br>installs `canoe-21-core` and `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-21-adas`, `canoe-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-adas/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The agent uses the Vector AI Knowledge Server (tool `search`) whenever the skills don't cover a question.

### Agent

| Agent | Purpose |
| --- | --- |
| `canoe-adas` | Assistant for CANoe.ADAS use cases. Creates scenarios, builds variations of existing scenarios and validates every generated file against the scenario schema. It refuses tasks that are not ADAS-related. |

### Skills

| Skill | Use it when you have… | Result |
| --- | --- | --- |
| `scenario-creation` | a text prompt, a video or a bus logfile (entry point for any scenario task) | One new `.scn` file. Identifies the input type, loads the `.scn` guide and XSD schema and the matching source instructions, or routes to `scenario-variation` |
| `scenario-variation` | an existing `.scn` file and a list of parameters to vary | One `.scn` file per variation |

`scenario-creation` also ships reference material that `scenario-variation` relies on as well:

- `references/scenario-guide.md`: rules for valid `.scn` files (coordinates, routes, stations, speed keypoints, sensors, events)
- `references/scenario.xsd`: the formal schema. It's treated as the authoritative source.
- `references/sources/from-prompt.md`, `from-video.md` and `from-buslog.md`: input-specific instructions for creating a scenario from a text prompt, a video or a bus logfile
- `examples/MINIMAL-SCN-EXAMPLE.scn` and `examples/ADAS-SCN-EXAMPLE.scn`: templates for a minimal and a full ADAS scenario

```mermaid
flowchart LR
    U[Your request] --> M[scenario-creation]
    M -->|text description| P[references/sources/from-prompt.md]
    M -->|video / screenshots| V[references/sources/from-video.md]
    M -->|bus logfile| B[references/sources/from-buslog.md]
    M -->|existing .scn| X[scenario-variation]
    P & V & B & X --> O["Validated .scn file(s)"]
```

## Test it

Verify the installation:

- **Claude Code**: `/skills` lists the two skills `scenario-creation` and `scenario-variation` and `/agents` lists `canoe-adas`.
- **VS Code / Copilot**: the agent `canoe-adas` can be selected in the chat window.

Then select the `canoe-adas` agent and create a first scenario, for example with the prompt from [Create a Scenario from a Text Prompt](#create-a-scenario-from-a-text-prompt).

## General Behavior

Every workflow follows the same rules:

- **You choose the output location.** The agent always asks where to save the `.scn` files and does not save until you provide a path. It creates the folder if it doesn't exist.
- **Your originals stay untouched.** Input files are only read; results are always written as new files.
- **Missing information is requested, not invented.** If important parameters are missing, the agent asks for them. It states any assumptions it makes in its final summary.
- **Every result is validated** against `scenario.xsd` and the scenario guide before it is delivered.
- **Decimal separator:** the `.scn` format uses a comma (`x="28,83"`), not a period. Keep this in mind when you edit generated files by hand.

## Workflows

### Create a Scenario from a Text Prompt

Describe the traffic situation. The more of the following information your prompt contains, the fewer follow-up questions you get:

| Topic | Information |
| --- | --- |
| Host vehicle | Dimensions, route, offset on the route, initial speed |
| Sensors | Name, mounting position, range, aperture angle of each host-vehicle sensor |
| Routes | Number of routes, length, width and alignment of each |
| Other stations | Number, type (moving or stationary), route or position, offset, initial speed |
| Behavior over time | Speed keypoints for the host vehicle and stations |
| Duration | Scenario length in seconds. If omitted, the agent derives it from route length and host speed. |

Example prompt:

> `Create an ADAS scenario: a straight two-lane road, 300 m long, 3.5 m lane width. The host vehicle (4.5 m x 1.8 m) starts on the right lane at 80 km/h and has a front radar "FrontRadar" (mounted at the front center, range 150 m, aperture angle 30°). A car drives 60 m ahead on the right lane at 60 km/h and brakes to 30 km/h after 5 s. Save the result to D:\Scenarios\cut-in.`

### Create a Scenario from a Video

Provide the path to a video (e.g. `.mp4`, `.avi`) or to a folder with screenshots.

- If your model can process videos, the agent analyzes the video directly.
- If your model can only process images, the agent asks you to install ffmpeg and for a screenshot cycle time. It then stores the screenshots in a `screenshots` folder next to the video.
- If your model can process neither, the agent asks you to select a different model.

The agent also asks for the host vehicle's speed, dimensions and sensors if the video doesn't reveal them. It asks for a camera calibration file as well. It creates one route per recognized lane and one station per clearly recognized vehicle. Before writing the file, it presents a plan with the number of detected vehicles, stations and routes. Check this plan, because detection from images is the least exact of all workflows.

Example prompt:

> `Create a scenario from the video D:\Recordings\highway_merge.mp4. Host speed is 100 km/h.`

### Create a Scenario from a Bus Logfile

Provide the logfile(s) and, if available, the service description (DBC/ARXML) of the sensor services. The skill currently covers **CAN** and **SOME/IP over Ethernet in ASC format**: parsing the frames, handling several CAN and/or SOME/IP messages per frame, and filtering the duplicate Tx/Rx entries. It also decodes the dynamic payload serialization, reading units and scaling from the DBCs/ARXML `COMPU-METHOD`.

Behavior worth knowing:

- The agent selects **one representative snapshot**: the frame with the most detected lane segments. Sensor geometry is relative to the sensor's position at that moment, so the resulting routes typically cover the sensor's field of view of about 40–60 m.
- Before creating routes, the agent **asks you which detected lanes become routes**. Usually only centerlines should become routes; boundary lines are informational.
- If the log contains detected objects, the agent always adds a host vehicle station. The Scenario Editor rejects scenarios with detected objects but without a host vehicle.
- If the scenario contains sensors with lane detection, open the `.scn` file once in CANoe. CANoe then generates the required `<ScenarioName>_<sensorId>_detections.xml` file.

Example prompt:

> `Create a scenario from D:\Logs\camera_lanes.asc. The service description is D:\Logs\camera_services.arxml. Save it to D:\Scenarios\from-log.`

### Create Variations of an Existing Scenario

Provide an existing `.scn` file and describe what should change in each variation. Use **exactly the names from the `.scn` file** for stations, sensors and routes. The agent refuses to work with ambiguous or wrong names.

Typical variations:

- **Speed**: e.g. station `Car1` is 1 km/h faster in each variation
- **Distance**: e.g. the offset of station `Car1` increases by 1 m in each variation
- **Routes**: e.g. `Route 1` gets 1 m shorter, wider or differently aligned in each variation
- **Sensors**: e.g. the range or aperture angle of `FrontRadar` decreases by 1 m in each variation
- Any combination of the above

Each variation is written as its own file. The name of the original file is extended by `_varNN`, e.g. `roadCrossing.scn` → `roadCrossing_var01.scn`, `roadCrossing_var02.scn`, and so on.

Example prompt:

> `Create 5 variations of D:\Scenarios\roadCrossing.scn: in each variation, station "Car1" is 2 km/h slower than in the previous one. Save them to D:\Scenarios\roadCrossing-variations.`

## Troubleshooting

| Problem | What to do |
| --- | --- |
| The agent doesn't start working and only asks questions | Required information is missing, often the output path or exact station/sensor/route names. Answer the questions or add the information to your prompt. |
| The Scenario Editor refuses to open the file | Check that there is exactly one station with `hostvehicle="True"` if there are other stations. Also check that decimal values use a comma. Ask the agent to validate the file against `scenario.xsd` again and to explain the result. |
| Lane detections are missing in CANoe | Open the `.scn` file once in CANoe so that the `_detections.xml` file is generated. |
| Video analysis isn't possible | Select a model that supports video or image input, or install ffmpeg for the screenshot-based approach. |
| The AI cannot use the CANoe MCP tools | See [Troubleshooting](../../canoe-core/21/README.md#troubleshooting) on the CANoe page. |
| The agent refuses a request | The agent is limited to ADAS use cases. For Car2x scenarios, use the `canoe-car2x` agent of the [CANoe.Car2x plugin](../../canoe-car2x/21); for other CANoe tasks, use the agents of the `canoe-21-core` plugin. |

## Scope and Limitations

- The agent's description mentions mapping files and test automation. The skills currently cover **scenario creation and variation only**.
- Bus logfile support is currently limited to CAN and SOME/IP over Ethernet.
- Scenarios are generated in the **Cartesian** coordinate system (local geometry in meters).

## Customize the Assets

The agent (`canoe-adas.agent.md`), the skills (`SKILL.md`) and their references are plain Markdown files. You can adapt them to your needs. For example, you can add frequently used host vehicle and sensor setups to `scenario-creation/references/sources/from-prompt.md`, so you don't have to repeat them in every prompt.
