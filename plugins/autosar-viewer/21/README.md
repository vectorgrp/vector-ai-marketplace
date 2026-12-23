# AUTOSAR Viewer

The `autosar-viewer-21` plugin connects your AI tool to the AUTOSAR Viewer, so that the AI can use its MCP tools. The plugin contains only the MCP server configuration, no skills or agents.

## Requirements

- **The AUTOSAR Viewer 1.9.25 or later**, installed on Windows.
- **Environment variable `AutosarViewer_InstallDir`**: make sure it is set and points to the AUTOSAR Viewer folder that contains `AutosarViewer.MCP.exe`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `autosar-viewer-21` with the commands below.

| Plugin | `autosar-viewer-21` |
| --- | --- |
| Depends on | – |
| MCP server | `vector-autosar-viewer` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`autosar-viewer-21`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/autosar-viewer/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install autosar-viewer-21@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `autosar-viewer-21` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/autosar-viewer/21'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

Open a **new chat** in your AI tool and:

1. Send: *"List available MCP tools"*. The AI should list the AUTOSAR Viewer tools. This confirms that the AI can reach the AUTOSAR Viewer MCP server, and it changes nothing.
2. Send, with the path of one of your ARXML files: *"List the CAN frames in `<path to your .arxml file>`"*. The AI should list them without changing the file.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any AUTOSAR Viewer tools, or its MCP server does not start | **1. Check `AutosarViewer_InstallDir`.** In PowerShell, run `$env:AutosarViewer_InstallDir; Test-Path "$env:AutosarViewer_InstallDir\AutosarViewer.MCP.exe"` to show the value and check that the server exists. Restart your AI tool after changing it.<br>**2.** To see the error message yourself, run `AutosarViewer.MCP.exe` in a command prompt in that folder. |

For problems that are not specific to the AUTOSAR Viewer, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
