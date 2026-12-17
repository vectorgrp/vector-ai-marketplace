# vMeasure 11

## Requirements

- **vMeasure 11**, installed on Windows with its license properly configured. Once the AI evaluation phase has ended, the vMeasure MCP server needs a subscription license.
- **Always start vMeasure before you start the AI tool**, for every AI tool. The MCP server runs inside vMeasure. The plugin connects to its default address, `http://127.0.0.1:9090/mcp`.
- **A way to talk to an AI model**, see [Setting Up the Marketplace](../../../README.md#choose-your-ai-tool).

## Plugins

Install `vmeasure-11` with the commands below. Don't install it together with `canape-25` and `vsignalyzer-25`: all three connect to the same address.

| Plugin | `vmeasure-11` |
| --- | --- |
| Depends on | – |
| MCP servers | `vector-vmeasure` |
| Skills | `casl-vmeasure` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin:

Plugin folder: [`vmeasure-11`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vmeasure/11)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vmeasure-11@vector-ai-marketplace` |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vmeasure-11` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vmeasure/11'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

## Test it

**Start vMeasure and open a project first.** Then open a **new chat** in your AI tool and:

1. Send: *"List the available vMeasure MCP tools"*. This confirms that the AI can reach vMeasure, and it changes nothing.
2. Send: *"Check whether this CASL code compiles in vMeasure: `Write("Hello");`"*. The AI compiles the code with the tool `script_check`. Nothing is run.

If both prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any vMeasure MCP tools, or the connection fails | **1.** Make sure you use **vMeasure 11** and that it is running.<br>**2.** Once the AI evaluation phase has ended, check that you have a subscription license.<br>**3.** Open a new chat or restart the connection. |
| The AI reaches the wrong product | Another Vector product with an MCP server uses the same address. Close it, and uninstall its plugin. |
| Tools answer `Main-thread dispatch timed out after 5s` | A dialog is probably open in vMeasure. Close it and try again. |

For problems that are not specific to vMeasure, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
