# AUTOSAR Preprocessor

The `autosar-preprocessor-21` plugin connects your AI tool to the AUTOSAR Preprocessor, which processes AUTOSAR ARXML files: it merges, filters and modifies them, for example to extract or remove nodes, services, PDUs or CAN frames, and it can generate a configuration for the remaining bus simulation.

## Requirements

- **The AUTOSAR Preprocessor 13.0.22 or later**, installed on Windows. It comes with CANoe 21.
- **Environment variable `AutosarPreprocessor_InstallDir`**: make sure it is set and points to the AUTOSAR Preprocessor folder that contains `autosar-preprocessor.exe` and `MCP\Vector.AutosarPreprocessor.MCP.exe`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `autosar-preprocessor-21` together with `vector-ai-knowledge` with the commands below.

| Plugin | `autosar-preprocessor-21` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-autosar-preprocessor` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`autosar-preprocessor-21`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/autosar-preprocessor/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install autosar-preprocessor-21@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `autosar-preprocessor-21` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/autosar-preprocessor/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

Open a **new chat** in your AI tool and:

1. Send: *"List available MCP tools"*. The AI should list the AUTOSAR Preprocessor tools. This confirms that the AI can reach the AUTOSAR Preprocessor MCP server, and it changes nothing.
2. “Merge these two arxml files : <path to your first .arxml file >  and <path to your second .arxml file >  to the output-file "merged.arxml". The AI shoud merge the two files and report the result.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any AUTOSAR Preprocessor tools, or its MCP server does not start | **1. Check `AutosarPreprocessor_InstallDir`.** In PowerShell, run `$env:AutosarPreprocessor_InstallDir; Test-Path "$env:AutosarPreprocessor_InstallDir\MCP\Vector.AutosarPreprocessor.MCP.exe"` to show the value and check that the server exists. Restart your AI tool after changing it.<br>**2.** To see the error message yourself, run `MCP\Vector.AutosarPreprocessor.MCP.exe` in a command prompt in that folder. |

For problems that are not specific to the AUTOSAR Preprocessor, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
