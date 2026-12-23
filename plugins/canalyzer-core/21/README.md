# CANalyzer

## Requirements

- **CANalyzer 21 or later**, installed on Windows with its license properly configured.
- **Environment variable `CANalyzer_InstallDir64`**: make sure it is set and points to the `Exec64` folder of your CANalyzer installation. [Double check](#troubleshooting), especially if you have multiple CANalyzer installations.
- **Always start CANalyzer before you start the AI tool**, for every AI tool. The CANalyzer MCP server does not start CANalyzer itself.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for the [Vector AI Knowledge Server](../../vector-ai-knowledge).

## Plugins

Install `canalyzer-21-core` together with `vector-ai-knowledge` with the commands below.

| Plugin | `canalyzer-21-core` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-canalyzer` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canalyzer-21-core`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canalyzer-core/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canalyzer-21-core@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canalyzer-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canalyzer-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

**Further plugins for CANalyzer:** [AUTOSAR Preprocessor](../../autosar-preprocessor/21), [AUTOSAR Viewer](../../autosar-viewer/21).

## Test it

**Start CANalyzer and load a configuration first.** Then open a **new chat** in your AI tool and:

1. Select the `canalyzer-config` agent, or tell the AI in words to use it. For Claude Code, you can @-mention it by writing *"@canalyzer-config"* and pick it from the autocomplete list.
2. Send: *"List available MCP tools"*. The AI should list CANalyzer tools. This confirms that the AI can reach CANalyzer, and it changes nothing.
3. Send: *"Give me a summary of my config"*. This makes the AI really read your open configuration, so it tests the whole chain.
4. Send: *"Tell me about timers in CAPL"*. The AI queries the [Vector AI Knowledge Server](../../vector-ai-knowledge) to answer this question. You will be asked to authenticate in the browser with your Vector ID to get access to the server.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Next steps

- The [CANalyzer help](https://help.vector.com/CANalyzer/21/en/Help/CANalyzer.htm#../Subsystems/MCP/Content/html/index.html) has [step-by-step tutorials](https://help.vector.com/CANalyzer/21/en/Help/CANalyzer.htm#../Subsystems/MCP/Content/html/tutorials/index.html) for the common tasks.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any CANalyzer MCP tools, the CANalyzer MCP server does not start, or the connection times out | **1.** Make sure **CANalyzer is version 21 or later**.<br>**2. Start CANalyzer first** and optionally load a configuration. Starting CANalyzer and loading can take some time, which may cause the connection to time out. Then open a new chat or restart the connection. This is mandatory for every AI tool: CANalyzer must already be running before you start the AI tool.<br>**3. Check `CANalyzer_InstallDir64`.** It must be set and point to the `Exec64` folder of your CANalyzer installation. In PowerShell, run `$env:CANalyzer_InstallDir64; Test-Path $env:CANalyzer_InstallDir64` to show the value and check that the folder exists. Restart your AI tool after changing it.<br>**4.** If you have **multiple CANalyzer versions installed**, make sure the correct one (the one the environment variable points to) is being used.<br>**5.** To see the error message yourself, run `Vector.CANalyzer.MCP.Proxy.exe --useCANalyzer` in a command prompt in that folder. |
| It worked before, and now it doesn't, or the proxy reports *"Connection failed ... existing connection of another client"* | Only **one** AI tool can be connected to CANalyzer at a time, including the AI Assistant chat in CANalyzer. Close any other tool that uses CANalyzer (for example Copilot while you use Claude Code), and other Copilot or Claude Code sessions. If it is still blocked, restart the MCP server in CANalyzer: **Home** → **AI Assistant** (dropdown) → **Stop MCP Server**, wait, then **Start MCP Server**. |
| A new Claude Code session does not connect | Each Claude Code session starts its own MCP proxy, which cannot connect while the previous session still holds CANalyzer. Close the old session, or restart the MCP server in CANalyzer as above, then reconnect with `/mcp`. |
| The AI works with the wrong CANalyzer instance | The CANalyzer MCP server connects to the first CANalyzer instance it finds. Run only one CANalyzer instance. |

For problems with documentation lookups or signing in, see the [Vector AI Knowledge Server](../../vector-ai-knowledge/README.md#troubleshooting). For other problems that are not specific to CANalyzer, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
