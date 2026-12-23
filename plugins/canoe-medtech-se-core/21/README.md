# CANoe MedTech Server Edition

## Requirements

- **CANoe MedTech Server Edition 21 or later**, installed on Windows with its license properly configured.
- **Environment variable `CANoeMedTechSE_InstallDir64`**: it must point to the installation folder that contains `net10.0\Vector.CANoe.SE.MCP.Server.exe`.
- **No running instance needed.** The MCP server is part of the installation and builds and launches CANoe MedTech Server Edition itself when the AI needs it. It asks you before it runs tests, launches an instance or changes project files.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements): a way to talk to an AI model, and a Vector ID with internet access for the [Vector AI Knowledge Server](../../vector-ai-knowledge).

## Plugins

Install `canoe-medtech-se-21-core` together with `vector-ai-knowledge` with the commands below.

| Plugin | `canoe-medtech-se-21-core` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-canoe-medtech-se` |
| Agents | `canoe-medtech-se-discovery`, `canoe-medtech-se-coding` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`canoe-medtech-se-21-core`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/canoe-medtech-se-core/21)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install canoe-medtech-se-21-core@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `canoe-medtech-se-21-core` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-medtech-se-core/21'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The Windows and the Linux plugin have the same skills and agents. They differ only in how the MCP server is started. **Install only one of them:** both register the MCP server under the same name.

## Test it

Open the folder of your CANoe MedTech Server Edition project (the folder with your `venvironment.yaml` and `.vtestunit.yaml` files) in your AI tool. Then open a **new chat** and:

1. Select the `canoe-medtech-se-discovery` agent, or tell the AI in words to use it. For Claude Code, you can @-mention it by writing *"@canoe-medtech-se-discovery"* and pick it from the autocomplete list.
2. Send: *"List available MCP tools"*. The AI should list the CANoe MedTech Server Edition tools. This confirms that the AI can start the MCP server, and it changes nothing.
3. Send: *"Give me a summary of my project"*. This makes the AI open your project and read its environments and test units, so it tests the whole chain. It changes nothing.
4. Send: *"Tell me about timers in CAPL"*. The AI queries the [Vector AI Knowledge Server](../../vector-ai-knowledge) to answer this question. You will be asked to authenticate in the browser with your Vector ID to get access to the server.

If all prompts work, you are ready. If not, see [Troubleshooting](#troubleshooting).

## Next steps

- Ask the **`canoe-medtech-se-discovery`** agent *"What can I do with this project?"*. It looks at your project and suggests concrete things to try, for example running a test unit or setting up a simulation.
- Use the **`canoe-medtech-se-coding`** agent to write CAPL, C#, Python or vCDL code for your project.

## Troubleshooting

| Problem | What to try |
| --- | --- |
| The AI cannot see any CANoe MedTech Server Edition MCP tools, or the MCP server does not start | **1. Check that you installed the Windows plugin** `canoe-medtech-se-21-core`, not the Linux plugin.<br>**2. Check `CANoeMedTechSE_InstallDir64`.** In PowerShell, run `$env:CANoeMedTechSE_InstallDir64; Test-Path (Join-Path $env:CANoeMedTechSE_InstallDir64 'net10.0\Vector.CANoe.SE.MCP.Server.exe')` to show the value and check that the server is there. Restart your AI tool after changing it. |
| The MCP server is registered twice, or the AI uses the wrong installation | You installed both the Windows and the Linux plugin. Uninstall the one that does not fit your operating system. |

For problems with documentation lookups or signing in, see the [Vector AI Knowledge Server](../../vector-ai-knowledge/README.md#troubleshooting). For other problems that are not specific to CANoe MedTech Server Edition, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.
