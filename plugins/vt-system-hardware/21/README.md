# VT System

The `vt-system-hardware-21` plugin helps you work with the Vector VT System (HIL test hardware) in CANoe. Its skills cover configuration, CAPL and .NET access, the application board, user FPGAs, the module reference and troubleshooting. It also connects your AI tool to the VT System FPGA Manager.

## Requirements

- **CANoe 21 or later** with its requirements, see [CANoe](../../canoe-core/21/README.md#requirements).
- **The VT System Tools of CANoe 21 or later**, installed in `%ProgramFiles%\Vector Informatik GmbH\Vector VT System Tools`, which contains `VTSFPGAManager.CLI.exe`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `vt-system-hardware-21` together with `canoe-21-core` and `vector-ai-knowledge` with the commands below.

| Plugin | `vt-system-hardware-21` |
| --- | --- |
| Depends on | [`canoe-21-core`](../../canoe-core/21), [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vts-fpga-manager` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vt-system-hardware-21`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vt-system-hardware/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vt-system-hardware-21@vector-ai-marketplace`<br>installs `canoe-21-core` and `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vt-system-hardware-21`, `canoe-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vt-system-hardware/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

Open a **new chat** in your AI tool and:

1. Send: *"List available MCP tools"*. The AI should list the VT System FPGA Manager tools next to the CANoe tools. This confirms that the AI can reach the FPGA Manager, and it changes nothing.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any FPGA Manager tools, or the `vts-fpga-manager` MCP server does not start | **1.** Check that `VTSFPGAManager.CLI.exe` exists in `%ProgramFiles%\Vector Informatik GmbH\Vector VT System Tools`. If the VT System Tools are installed elsewhere, the server is not found.<br>**2.** To see the error message yourself, run `VTSFPGAManager.CLI.exe mcp` in a command prompt in that folder. |
| Problems with CANoe or the CANoe MCP server | See [Troubleshooting](../../canoe-core/21/README.md#troubleshooting) on the CANoe page. |

For problems that are not specific to the VT System, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
