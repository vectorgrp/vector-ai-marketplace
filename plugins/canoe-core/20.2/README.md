# CANoe 20 SP2

## Requirements

- **CANoe 20 SP2**, installed on Windows with its license properly configured.
- **Environment variable `CANoe_InstallDir64`**: make sure it is set and points to the `Exec64` folder of your CANoe installation. [Double check](#troubleshooting), especially if you have multiple CANoe installations.
- **Always start CANoe before you start the AI tool**, for every AI tool. The CANoe MCP server does not start CANoe itself.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for documentation lookups.

## Plugins

Install `canoe-20.2-core` with the commands below. Use one CANoe version at a time.

| Plugin | `canoe-20.2-core` |
| --- | --- |
| Depends on | – |
| MCP servers | `vector-canoe` and the included documentation server `vector-canoe-docs` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-20.2-core`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-core/20.2)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-20.2-core@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-20.2-core` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/20.2'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The plugin includes its documentation connection; do not add the separate `vector-ai-knowledge` plugin for it.

## Test it

**Start CANoe and load a configuration first.** Then open a **new chat** in your AI tool and:

1. Select the `canoe-config` agent, or tell the AI in words to use it. For Claude Code, you can @-mention it by writing *"@canoe-config"* and pick it from the autocomplete list.
2. Send: *"List available MCP tools"*. The AI should list CANoe tools. This confirms that the AI can reach CANoe, and it changes nothing.
3. Send: *"Give me a summary of my config"*. This makes the AI really read your open configuration, so it tests the whole chain.
4. Send: *"Tell me about timers in CAPL"*. The AI uses the included CANoe Documentation server (`vector-canoe-docs`). Sign in with your Vector ID when prompted in the browser.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Next steps

- Ask the **`canoe-discovery`** agent *"What can I do with this config?"*. It looks at your loaded configuration and suggests concrete things to try.
- Use the [CANoe 20 SP2 help](https://help.vector.com/CANoe/20.2/en/Help/CANoe.htm#../Subsystems/MCP/Content/html/index.html).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any CANoe MCP tools, the CANoe MCP server does not start, or the connection times out | **1.** Make sure you use **CANoe 20 SP2**.<br>**2. Start CANoe first** and optionally load a configuration. Starting CANoe and loading can take some time, which may cause the connection to time out. Then open a new chat or restart the connection. This is mandatory for every AI tool: CANoe must already be running before you start the AI tool.<br>**3. Check `CANoe_InstallDir64`.** It must be set and point to the `Exec64` folder of your CANoe installation. In PowerShell, run `$env:CANoe_InstallDir64; Test-Path $env:CANoe_InstallDir64` to show the value and check that the folder exists. Restart your AI tool after changing it.<br>**4.** If you have **multiple CANoe versions installed**, make sure the correct one (the one the environment variable points to) is being used.<br>**5.** To see the error message yourself, run `Vector.CANalyzer.MCP.Proxy.exe --useCANoe` in a command prompt in that folder. |
| It worked before, and now it doesn't, or the proxy reports *"Connection failed ... existing connection of another client"* | Only **one** AI tool can be connected to CANoe at a time, including the AI Assistant chat in CANoe. Close any other tool that uses CANoe (for example Copilot while you use Claude Code), and other Copilot or Claude Code sessions. If it is still blocked, restart the MCP server in CANoe: **Home** → **AI Assistant** (dropdown) → **Stop MCP Server**, wait, then **Start MCP Server**. |
| A new Claude Code session does not connect | Each Claude Code session starts its own MCP proxy, which cannot connect while the previous session still holds CANoe. Close the old session, or restart the MCP server in CANoe as above, then reconnect with `/mcp`. |
| The AI works with the wrong CANoe instance | The CANoe MCP server connects to the first CANoe instance it finds. Run only one CANoe instance. |

For documentation lookups, check the included `vector-canoe-docs` connection and sign in to that server in your AI tool. For other problems that are not specific to CANoe, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.

See also the [troubleshooting section in the CANoe 20 SP2 help](https://help.vector.com/CANoe/20.2/en/Help/CANoe.htm#../Subsystems/MCP/Content/html/reference/troubleshooting.html).
