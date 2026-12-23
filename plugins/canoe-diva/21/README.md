# CANoe.DiVa

The `canoe-21-diva` plugin connects your AI tool to CANoe.DiVa, which generates test cases for the validation of diagnostic software in ECUs and analyzes them. Its skills cover using the DiVa MCP server, configuring DTC stimuli, linking requirements and analyzing failed test cases.

## Requirements

- **CANoe.DiVa 21 or later**, installed on Windows with its license properly configured.
- **Environment variable `CANOE_DIVA_HOME`**: make sure it is set and points to the CANoe.DiVa folder that contains `TestGenMCPProxy.exe`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `canoe-21-diva` with the commands below.

| Plugin | `canoe-21-diva` |
| --- | --- |
| Depends on | – |
| MCP server | `vector-canoe-diva` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-21-diva`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-diva/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-21-diva@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-21-diva` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-diva/21'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

Open a **new chat** in your AI tool and:

1. Send: *"List available MCP tools"*. The AI should list the DiVa tools. This confirms that the AI can reach the DiVa MCP server, and it changes nothing.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any DiVa tools, or the DiVa MCP server does not start | **1. Check `CANOE_DIVA_HOME`.** In PowerShell, run `$env:CANOE_DIVA_HOME; Test-Path "$env:CANOE_DIVA_HOME\TestGenMCPProxy.exe"` to show the value and check that the server exists. Restart your AI tool after changing it.<br>**2.** To see the error message yourself, run `TestGenMCPProxy.exe` in a command prompt in that folder. |

For problems that are not specific to CANoe.DiVa, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
