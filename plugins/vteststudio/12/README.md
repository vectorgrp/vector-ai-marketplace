# vTESTstudio

## Requirements

- **vTESTstudio 12 or later**, installed on Windows with its license properly configured.
- **Environment variable `vTESTstudio_InstallDir`**: make sure it is set and points to your vTESTstudio installation folder (the one that contains `TSO.exe`). [Double check](#troubleshooting), especially if you have multiple vTESTstudio installations.
- **Always start vTESTstudio before you start the AI tool**, for every AI tool. The vTESTstudio MCP server does not start vTESTstudio itself.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for the [Vector AI Knowledge Server](../../vector-ai-knowledge).

## Plugins

Install `vteststudio-12` together with `vector-ai-knowledge` with the commands below.

| Plugin | `vteststudio-12` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-vteststudio` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vteststudio-12`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vteststudio/12)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vteststudio-12@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vteststudio-12` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vteststudio/12'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

**Further plugins for vTESTstudio:** the test code usually runs in CANoe or CANoe MedTech, so their plugins fit as well, and [CANoe.DiVa](../../canoe-diva/21), [VT System](../../vt-system-hardware/21), [AUTOSAR Preprocessor](../../autosar-preprocessor/21) and [AUTOSAR Viewer](../../autosar-viewer/21).

## Test it

**Start vTESTstudio and open a project first.** Then open a **new chat** in your AI tool and:

1. Select the `vteststudio-coding` agent, or tell the AI in words to use it. For Claude Code, you can @-mention it by writing *"@vteststudio-coding"* and pick it from the autocomplete list.
2. Send: *"List available MCP tools"*. The AI should list vTESTstudio tools. This confirms that the AI can reach vTESTstudio, and it changes nothing.
3. Send: *"Tell me about timers in CAPL"*. The AI queries the [Vector AI Knowledge Server](../../vector-ai-knowledge) to answer this question. You will be asked to authenticate in the browser with your Vector ID to get access to the server.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Next steps

- The vTESTstudio help describes the AI features and the vTESTstudio MCP server.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any vTESTstudio MCP tools, the vTESTstudio MCP server does not start, or the connection times out | **1.** Make sure **vTESTstudio is version 12 or later**.<br>**2. Start vTESTstudio first** and optionally open a project. Starting vTESTstudio and loading can take some time, which may cause the connection to time out. Then open a new chat or restart the connection. This is mandatory for every AI tool: vTESTstudio must already be running before you start the AI tool.<br>**3. Check `vTESTstudio_InstallDir`.** It must be set and point to your vTESTstudio installation folder (the one that contains `TSO.exe`). In PowerShell, run `$env:vTESTstudio_InstallDir; Test-Path $env:vTESTstudio_InstallDir` to show the value and check that the folder exists. Restart your AI tool after changing it.<br>**4.** If you have **multiple vTESTstudio versions installed**, make sure the correct one (the one the environment variable points to) is being used.<br>**5.** To see the error message yourself, run `Vector.ITE.MCP.Proxy.exe --use "%vTESTstudio_InstallDir%\TSO.exe"` in a command prompt in that folder. |
| It worked before, and now it doesn't, or the proxy reports *"Connection failed ... existing connection of another client"* | Only **one** AI tool can be connected to vTESTstudio at a time, including the AI Assistant chat in vTESTstudio. Close any other tool that uses vTESTstudio (for example Copilot while you use Claude Code), and other Copilot or Claude Code sessions. If it is still blocked, restart the MCP server in vTESTstudio: **Home** → **AI Assistant** (dropdown) → **Stop MCP Server**, wait, then **Start MCP Server**. |
| A new Claude Code session does not connect | Each Claude Code session starts its own MCP proxy, which cannot connect while the previous session still holds vTESTstudio. Close the old session, or restart the MCP server in vTESTstudio as above, then reconnect with `/mcp`. |
| The AI works with the wrong vTESTstudio instance | The vTESTstudio MCP server connects to the first vTESTstudio instance it finds. Run only one vTESTstudio instance. |

For problems with documentation lookups or signing in, see the [Vector AI Knowledge Server](../../vector-ai-knowledge/README.md#troubleshooting). For other problems that are not specific to vTESTstudio, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
