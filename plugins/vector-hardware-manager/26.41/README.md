# Vector Hardware Manager

The `vector-hardware-manager-26.41` plugin lets the AI set up the Vector devices (VN, VX, VT, ...) connected to your computer through the REST API of the Vector Hardware Service: it reads and changes device settings, assigns device channels to the Application Channels of CANoe, CANalyzer or CANape, and finds, connects and disconnects Vector network devices. It has no MCP server: the AI sends the REST requests itself with `curl` or PowerShell. It consists of two skills.

## Requirements

- **Windows with the Vector Hardware Manager 26.41 or later.** Its setup installs the Vector Hardware Service, and 26.41 is the first version with version 5 of its REST API. If the AI cannot reach the service, install the latest driver setup from [vector.com/latest_driver](https://vector.com/latest_driver).
- **The REST API of the Vector Hardware Service**, by default at `http://localhost:24970`. To work with another computer, give the AI its address.
- **An AI tool that may run shell commands**, because the skills call the REST API with `curl` or PowerShell. Changing an IP address needs PowerShell.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `vector-hardware-manager-26.41` with the commands below.

| Plugin | `vector-hardware-manager-26.41` |
| --- | --- |
| Depends on | – |
| MCP server | none, uses the REST API of the Vector Hardware Service |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vector-hardware-manager-26.41`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vector-hardware-manager/26.41)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vector-hardware-manager-26.41@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vector-hardware-manager-26.41` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-hardware-manager/26.41'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

### Skills

| Skill | Use it when you… | Result |
| --- | --- | --- |
| `configure-vector-devices` | want to know which devices are connected and how they are set up, change device settings, or assign device channels to Application Channels | The changed settings deployed to the devices, with every overwritten value named as old → new |
| `connect-vector-network-devices` | look for Vector network devices, connect or disconnect them, or change their IP address | The devices found, connected or with a new IP address |

The AI deploys a change to the devices without asking first, and then names every value it overwrote.

## Test it

Verify the installation:

- **Claude Code**: `/skills` lists `configure-vector-devices` and `connect-vector-network-devices`.
- **VS Code / Copilot**: both skills are listed in the Chat Customizations.

Then open a **new chat** in your AI tool and send: *"Which Vector devices are connected to this computer and how are they set up?"* The AI should list the devices with type and serial number, and it changes nothing.

For a first change, ask in your own words, for example:

> `Assign CAN 1 on the VN1630 as Application Channel 2 of CANoe.`

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot reach the Vector Hardware Service | Install the latest driver setup from [vector.com/latest_driver](https://vector.com/latest_driver), which installs the Vector Hardware Manager with the service. |
| The AI reports that the service has another REST API version | The Vector Hardware Manager is older than 26.41. Install the latest driver setup from [vector.com/latest_driver](https://vector.com/latest_driver). |
| A network device is not found | Check its power, cable and subnet. |

For problems that are not specific to the Vector Hardware Manager, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
