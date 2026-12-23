# CANdelaStudio

The `candelastudio-26` plugin lets the AI read, search, compare and change CANdela diagnostic descriptions (`.cdd`) through the MCP server of CANdelaStudio 26, and look things up in the CANdelaStudio help. Its skills cover diagnostic authoring, the tester's view, AUTOSAR and DEXT, SOVD, and scripted runs with the Server Edition command line.

## Requirements

- **Windows with CANdelaStudio 26 and a subscription license.** The MCP server needs a subscription license of CANdelaStudio. The CANdelaStudio setup installs the MCP server `CANdelaStudioMcpServer.exe` and sets the environment variable `CANDELASTUDIO_26_DIR` to the installation folder, by default `C:\Program Files\Vector CANdelaStudio 26`. The plugin starts the MCP server from there.
- **For `candela-server-automation` only:** the CANdelaStudio Server Edition (`candelastudio-se`) with an Agent or Volume License to run the command lines it writes.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `candelastudio-26` with the commands below.

| Plugin | `candelastudio-26` |
| --- | --- |
| Depends on | – |
| MCP server | `vector-candelastudio` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`candelastudio-26`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/candelastudio/26)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install candelastudio-26@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `candelastudio-26` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/candelastudio/26'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

### Skills

| Skill | Use it when you… | Result |
| --- | --- | --- |
| `candela-author` | want to look up, add or change DIDs, routines, IO controls, data types, DTCs, fault memory, variants, sessions or attributes in a `.cdd`, or have a general CANdela question | The answer, or the change written to the document after you confirm it |
| `candela-tester` | test an ECU with CANoe, vTESTstudio or Indigo and need to know what a DID, routine, DTC, NRC, timing or session in the `.cdd` means, or what changed between two deliveries | The answer from the document, read only |
| `candela-autosar` | work with the DEXT export or import, SWC sync from ARXML, or the AUTOSAR attributes that drive code generation | The answer, or changed AUTOSAR attribute values |
| `candela-sovd` | author SOVD resources, data types or fault memory in a CANdelaStudio document | The SOVD content written to the document after you confirm it |
| `candela-server-automation` | script CANdelaStudio steps for a build server, CI pipeline or batch run over many documents | The `candelastudio-se` command lines, with the license they need |

The AI prepares a change first and writes it to the `.cdd` only after you confirm it.

## Test it

Open a **new chat** in your AI tool and:

1. Send: *"List available MCP tools"*. The AI should list CANdelaStudio tools such as `read_cdd` and `write_cdd`. This confirms that the AI can start the MCP server, and it changes nothing.
2. Send: *"Which DIDs does `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples\ABS_ESP-Example.cdd` contain?"* The AI reads the example document and changes nothing.
3. Send: *"What is a diagnostic class in CANdelaStudio?"* The AI looks it up in the CANdelaStudio help.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI lists no CANdelaStudio tools | Check that CANdelaStudio 26 is installed and that `CANDELASTUDIO_26_DIR` points to its installation folder, then restart the AI tool. |
| The AI reports a license error | The plugin needs a subscription license of CANdelaStudio. Start CANdelaStudio 26 once and check that it opens with one. |

For problems that are not specific to CANdelaStudio, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
