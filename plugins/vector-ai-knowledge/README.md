# Vector AI Knowledge Server

The `vector-ai-knowledge` plugin connects your AI tool to the Vector AI Knowledge Server, a remote MCP server that lets the AI look things up in the Vector documentation, for example the CANoe help. It contains only the MCP server configuration, no skills or agents. Most other plugins depend on it, so install it together with them.

## Requirements

- **A Vector ID.** You have to sign in with it before the AI can use the server, see [Sign in](#sign-in).
- **Internet access** to the server. Its address is already set in the plugin, so you don't need to enter it. If you are in China, use the **China version** of the offline package: GitHub and the address of the server in these plugins cannot be reached from China.

## Plugins

Install `vector-ai-knowledge` together with the plugin for your product with the commands below.

| Plugin | `vector-ai-knowledge` |
| --- | --- |
| Depends on | – |
| MCP server | `vector-ai-knowledge` (remote) |
| Used by | `canoe-21-core`, `canalyzer-21-core`, `canoe-medtech-21-core`, `canoe-se-21-core`, `canoe-se-21-core-linux`, `canoe-medtech-se-21-core`, `canoe-medtech-se-21-core-linux`, `vteststudio-12`, `canoe-21-adas`, `canoe-21-car2x`, `vt-system-hardware-21`, `autosar-preprocessor-21`, `dyna4-11`, `vvirtualtarget-11`, `vvirtualtarget-11-linux` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vector-ai-knowledge`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vector-ai-knowledge)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../README.md#claude-code) | `/plugin install vector-ai-knowledge@vector-ai-marketplace` |
| [GitHub Copilot](../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vector-ai-knowledge` |
| [OpenCode](../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../README.md#setting-up-the-marketplace).

## Sign in

On first use, your AI tool opens the Vector ID login in the browser. Sign in there and return to your AI tool. Some tools need a command for it:

- **Claude Code:** run `/mcp`, select `vector-ai-knowledge` and authenticate.
- **GitHub Copilot in VS Code:** signing in currently fails with the Copilot harness. Use the Local harness, see [Known issues](../../README.md#known-issues) in the Copilot installation guide.

## Test it

Open a **new chat** in your AI tool and send: *"Tell me about timers in CAPL"*. The AI queries the Vector AI Knowledge Server to answer this question. If you are not signed in yet, you are asked to sign in with your Vector ID.

## Next steps

Continue with the plugin for your Vector tool: test it and follow the *Next steps* on its page, see [Plugins](../../README.md#plugins). Its agents and skills look things up in the documentation through the Vector AI Knowledge Server whenever they need to.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| Documentation lookups fail | Check your internet connection and any firewall or proxy. In China, use the China version of the offline package instead. Additionally, make sure you are signed in with your Vector ID (in Claude Code via `/mcp`). |
| Signing in fails in VS Code with the Copilot harness | This is a known issue. See [Known issues](../../README.md#known-issues) in the Copilot installation guide for the workarounds. |
| Documentation lookups fail behind a company proxy | In VS Code and Claude Code, the AI tool's own proxy settings apply. |

For problems that are not specific to the Vector AI Knowledge Server, see [Troubleshooting](../../README.md#troubleshooting) in Setting Up the Marketplace.
