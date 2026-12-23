# vVIRTUALtarget on Linux

> **AI results are nondeterministic**
>
> AI results differ from run to run. Review generated project files and build results before you use the virtual ECU for testing.

## Requirements

- **vVIRTUALtarget 11 or later**, installed on Linux under `/opt/vector/vvirtualtarget`. The vVIRTUALtarget Project Assistant (`vtt-project-assistant`), its MCP server, is part of the installation.
- **An AI tool that may run shell commands**, because the skill runs vVIRTUALtarget executables such as `vttmake` and `vecu-derive`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for the [Vector AI Knowledge Server](../../vector-ai-knowledge).

## Plugins

Install `vvirtualtarget-11-linux` together with `vector-ai-knowledge` with the commands below.

| Plugin | `vvirtualtarget-11-linux` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-vvirtualtarget` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vvirtualtarget-11-linux`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vvirtualtarget-linux/11)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vvirtualtarget-11-linux@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vvirtualtarget-11-linux` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vvirtualtarget-linux/11'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The Windows and the Linux plugin have the same skills. They differ only in how the MCP server is started. **Install only one of them:** both register the MCP server under the same name. For the skills, see [vVIRTUALtarget](../../vvirtualtarget/11/README.md#skills).

## Test it

Open a **new chat** in your AI tool and send: *"List available MCP tools"*. The AI should list the vVIRTUALtarget tools. This confirms that the AI can start the MCP server, and it changes nothing.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any vVIRTUALtarget MCP tools, or the MCP server does not start | **1. Check that you installed the Linux plugin** `vvirtualtarget-11-linux`, not the Windows plugin.<br>**2. Check the installation path:** `ls /opt/vector/vvirtualtarget/vtt-project-assistant`. If your installation is somewhere else, change the path in the MCP server configuration of your AI tool. |
| The MCP server is registered twice, or the AI uses the wrong installation | You installed both the Windows and the Linux plugin. Uninstall the one that does not fit your operating system. |

For problems with documentation lookups or signing in, see the [Vector AI Knowledge Server](../../vector-ai-knowledge/README.md#troubleshooting). For other problems that are not specific to vVIRTUALtarget, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
