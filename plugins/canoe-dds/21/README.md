# CANoe DDS

> **AI results are nondeterministic**
>
> AI results differ from run to run. Always validate generated vCDL in CANoe and review it before you use it.

The `canoe-21-dds` plugin helps you model DDS communication in CANoe with vCDL and the RTI Connext DDS binding: topics, participants, publishers and subscribers, readers and writers, QoS as vCDL attributes or QoS XML profiles, IDL type mapping, network setup and monitoring. It also helps when a DDS participant sends or receives nothing. It extends the CANoe plugin `canoe-21-core` for the DDS option: it has no MCP server of its own and works through the CANoe MCP server. It consists of one skill.

## Requirements

- **CANoe 21 or later** with its requirements, see [CANoe](../../canoe-core/21/README.md#requirements).
- **The DDS option** with the RTI Connext DDS binding.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `canoe-21-dds` together with `canoe-21-core` with the commands below.

| Plugin | `canoe-21-dds` |
| --- | --- |
| Depends on | [`canoe-21-core`](../../canoe-core/21) |
| MCP server | none, uses the CANoe MCP server (`vector-canoe`) |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-21-dds`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-dds/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-21-dds@vector-ai-marketplace`<br>installs `canoe-21-core` and `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-21-dds`, `canoe-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-dds/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

### Skills

| Skill | Use it when you… | Result |
| --- | --- | --- |
| `canoe-dds-modeling` | model DDS communication in vCDL, convert IDL types, set QoS, or debug a DDS participant that sends or receives nothing | vCDL that follows the binding's rules, validated with the `canoe-vcdl-coding` loop |

The skill reads attribute, method and monitoring declarations from the binding's own vCDL files, so it always matches the installed binding version.

## Test it

Verify the installation:

- **Claude Code**: `/skills` lists `canoe-dds-modeling`.
- **VS Code / Copilot**: the skill `canoe-dds-modeling` is listed in the Chat Customizations.

Then ask for a first model, for example:

> `Model a DDS topic "vehicle/wheel/speed" on domain 5 in vCDL: CANoe publishes the wheel speed (wheelId as uint16 key, speed as float) with reliable QoS, and a second participant subscribes to it. Validate the file in CANoe.`
