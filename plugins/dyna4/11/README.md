# DYNA4

## Requirements

- **DYNA4 11.0 or later**, installed on Windows with its license properly configured.
- **The DYNA4 MCP server is switched on** in DYNA4 Studio, on its default port `4319`. The plugin connects to `http://127.0.0.1:4319/mcp`.
- **Always start DYNA4 Studio before you start the AI tool**, for every AI tool. The DYNA4 MCP server does not start DYNA4 itself.
- **vSceneCreator** for querying road networks, installed on Windows.
- **Environment variable `vSceneCreator_InstallDir`**: the vSceneCreator installer sets it to the installation folder (the one that contains `vSceneCreator.exe` and `McpServer\vSceneCreatorMcp.exe`, by default `C:\Program Files\Vector vSceneCreator`). [Double check](#troubleshooting), especially if you have multiple vSceneCreator installations.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for the [Vector AI Knowledge Server](../../vector-ai-knowledge).

## Plugins

Install `dyna4-11` together with `vector-ai-knowledge` with the commands below.

| Plugin | `dyna4-11` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP servers | `vector-dyna4`, `vector-vscenecreator` |
| Agent | `dyna4-scenario-generation` |
| Skills | `road-network-query`, `openscenario-generation`, `scenario-script-generation`, `scenario-setup`, `simulation-verification` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`dyna4-11`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/dyna4/11)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install dyna4-11@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `dyna4-11` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/dyna4/11'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

**DYNA4's own AI Assistant:** DYNA4 Studio has an AI Assistant built in, with its own version of the scenario workflow. It needs no plugin from this marketplace.

## Test it

**Start DYNA4 Studio and open a project first.** Then open a **new chat** in your AI tool and:

1. Select the `dyna4-scenario-generation` agent, or tell the AI in words to use it. For Claude Code, you can @-mention it by writing *"@dyna4-scenario-generation"* and pick it from the autocomplete list.
2. Send: *"List available MCP tools"*. The AI should list DYNA4 tools such as `get_project_overview`. This confirms that the AI can reach DYNA4, and it changes nothing.
3. Send: *"Give me an overview of the open DYNA4 project"*. The AI reads the project and changes nothing.
4. Send: *"What does the DYNA4 Scenario Engine support from OpenSCENARIO?"*. The AI queries the [Vector AI Knowledge Server](../../vector-ai-knowledge) to answer this question. You will be asked to authenticate in the browser with your Vector ID to get access to the server.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Next steps

- Ask the agent for a scenario, for example *"Create a cut-in scenario on a motorway: a car cuts in 20 m ahead of the Ego at 100 km/h"*. It asks its open questions once, writes the files, wires them into a DYNA4 scenario, runs it and checks the result.
- The [DYNA4 help](https://help.vector.com/DYNA4/11.0/en/Help/ai_features.html) describes the AI features of DYNA4 Studio, among them [the MCP server](https://help.vector.com/DYNA4/11.0/en/Help/mcp_server.html) and [its tools](https://help.vector.com/DYNA4/11.0/en/Help/mcp_tool_reference.html).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any DYNA4 MCP tools, or the connection times out | **1.** Make sure **DYNA4 is version 11.0 or later**.<br>**2. Start DYNA4 Studio first** and check that its MCP server is switched on. Then open a new chat or restart the connection.<br>**3. Check the port.** The DYNA4 MCP server must use port `4319`. |
| The AI cannot see any vSceneCreator tools, or the vSceneCreator MCP server does not start | **1.** Make sure **vSceneCreator is installed**.<br>**2. Check `vSceneCreator_InstallDir`.** It must be set and point to your vSceneCreator installation folder (the one that contains `McpServer\vSceneCreatorMcp.exe`). In PowerShell, run `$env:vSceneCreator_InstallDir; Test-Path "$env:vSceneCreator_InstallDir\McpServer\vSceneCreatorMcp.exe"` to show the value and check that the server exists. Restart your AI tool after changing it.<br>**3.** To see the error message yourself, run `McpServer\vSceneCreatorMcp.exe` in a command prompt in that folder.<br>**4.** If you have **multiple vSceneCreator versions installed**, make sure the correct one (the one the environment variable points to) is being used. |

For problems with documentation lookups or signing in, see the [Vector AI Knowledge Server](../../vector-ai-knowledge/README.md#troubleshooting). For other problems that are not specific to DYNA4, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
