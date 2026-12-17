# vSignalyzer 25

## Requirements

- **vSignalyzer 25**, installed on Windows with its license properly configured. Once the AI evaluation phase has ended, the vSignalyzer MCP server needs a subscription license.
- **Always start vSignalyzer before you start the AI tool**, for every AI tool. The MCP server runs inside vSignalyzer. The plugin connects to its default address, `http://127.0.0.1:9090/mcp`.
- **A way to talk to an AI model**, see [Setting Up the Marketplace](../../../README.md#choose-your-ai-tool).

## Plugins

Install `vsignalyzer-25` with the commands below. Don't install it together with `canape-25` and `vmeasure-11`: all three connect to the same address.

| Plugin | `vsignalyzer-25` |
| --- | --- |
| Depends on | – |
| MCP servers | `vector-vsignalyzer` |
| Skills | `casl-vsignalyzer` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin:

Plugin folder: [`vsignalyzer-25`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vsignalyzer/25)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vsignalyzer-25@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vsignalyzer-25` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vsignalyzer/25'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

**Start vSignalyzer and open a project first.** Then open a **new chat** in your AI tool and:

1. Send: *"List the available vSignalyzer MCP tools"*. This confirms that the AI can reach vSignalyzer, and it changes nothing.
2. Send: *"Check whether this CASL code compiles in vSignalyzer: `Write("Hello");`"*. The AI compiles the code with the tool `script_check`. Nothing is run.

If both prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any vSignalyzer MCP tools, or the connection fails | **1.** Make sure you use **vSignalyzer 25** and that it is running.<br>**2.** Once the AI evaluation phase has ended, check that you have a subscription license.<br>**3.** Open a new chat or restart the connection. |
| The AI reaches the wrong product | Another Vector product with an MCP server uses the same address. Close it, and uninstall its plugin. |
| Tools answer `Main-thread dispatch timed out after 5s` | A dialog is probably open in vSignalyzer. Close it and try again. |

For problems that are not specific to vSignalyzer, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
