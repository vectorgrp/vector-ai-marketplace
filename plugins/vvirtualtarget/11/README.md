# vVIRTUALtarget

> **AI results are nondeterministic**
>
> AI results differ from run to run. Review generated project files and build results before you use the virtual ECU for testing.

The `vvirtualtarget-11` plugin helps you build virtual ECUs (vECUs, also called SUTs) with vVIRTUALtarget, convert projects from the GUI format (`.vttproj`) to the CLI format (`.vttmake`), and keep an A2L file up to date after each build. It consists of the skills `vtt-create-vecu` and `vtt-asap2-updater-post-build` and the vVIRTUALtarget Project Assistant (`vtt-project-assistant`), the MCP server of vVIRTUALtarget, which creates, reads, edits and builds `.vttmake` files. The skills also run the installed vVIRTUALtarget executables and look things up in the vVIRTUALtarget help through the Vector AI Knowledge Server.

## Requirements

- **vVIRTUALtarget 11 or later**, installed. The MCP server starts from the `Exec64` folder that the environment variable `vVIRTUALtarget_InstallDir` points to (the installer sets it). The skill finds the other executables the same way or in the folder you name.
- **An AI tool that may run shell commands**, because the skill runs vVIRTUALtarget executables such as `VttMake` and `vecu-derive`.
- The general requirements in [Setting Up the Marketplace](../../../README.md#check-the-requirements).

## Plugins

Install `vvirtualtarget-11` together with `vector-ai-knowledge` with the commands below.

| Plugin | `vvirtualtarget-11` |
| --- | --- |
| Depends on | [`vector-ai-knowledge`](../../vector-ai-knowledge) |
| MCP server | `vector-vvirtualtarget` |

### Install commands

Add the marketplace to your AI tool once, then install the plugin with its dependencies:

Plugin folder: [`vvirtualtarget-11`](https://github.com/vectorgrp/vector-ai-marketplace/tree/main/plugins/vvirtualtarget/11)

| AI tool | How to install |
| --- | --- |
| [Claude Code](../../../README.md#claude-code) | `/plugin install vvirtualtarget-11@vector-ai-marketplace`<br>installs `vector-ai-knowledge` with it |
| [GitHub Copilot](../../../README.md#github-copilot) | In the Agent Customizations editor, select `Browse` and install `vvirtualtarget-11` and `vector-ai-knowledge` |
| [OpenCode](../../../README.md#opencode) | `opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vvirtualtarget/11'`<br>`opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'` |

For the steps in detail and for other AI tools, see [Setting Up the Marketplace](../../../README.md#setting-up-the-marketplace).

The Windows and the Linux plugin have the same skills. They differ only in how the MCP server is started. **Install only one of them:** both register the MCP server under the same name.

### Skills

| Skill | Use it when you have… | Result |
| --- | --- | --- |
| `vtt-create-vecu` | a project folder (`.dpa`, `.dvjson`, `.vttproj`, `.vttmake` or ARXML files) that should become a vECU, or a `.vttproj` (GUI project) and you want the CLI format | A `.vttmake` built with VttMake into a vECU. Compile errors on the way are fixed. Covers Level 1 (BSW Emulation) and Level 3 (Classic Integration). For a `.vttproj` alone: a `.vttmake`, converted by the MCP server |
| `vtt-asap2-updater-post-build` | a `.vttmake` and an A2L file that each build should update with the addresses of the vECU (Windows only) | An ASAP2 Updater call in the Debug and Release post-build events, as the GUI button **Add ASAP2 Updater Post-Build Event...** adds it. An exported FMU gets the updated A2L for XCP |

## Test it

Verify the installation:

- **Claude Code**: `/skills` lists the skills `vtt-create-vecu` and `vtt-asap2-updater-post-build`.
- **VS Code / Copilot**: the skills `vtt-create-vecu` and `vtt-asap2-updater-post-build` are listed in the Chat Customizations.

Then try a first task, for example:

> `Convert D:\Projects\MyEcu\MyEcu.vttproj to a vttmake.`

To check the documentation lookups (and the Vector ID sign-in), ask:

> `What is the difference between the Integration and BSW Emulation use cases in vVIRTUALtarget?`

## Next steps

- Ask for a vECU, for example *"Build a vECU from D:\Projects\MyEcu"*. The skill picks Level 1 or Level 3, writes the `.vttmake`, builds it with VttMake and fixes compile errors on the way.
- Change a `.vttmake` through the Project Assistant, for example *"Add the source file D:\Projects\MyEcu\Appl\Source\MyCdd.c to the build of MyEcu.vttmake"*.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| The AI cannot see any vVIRTUALtarget MCP tools, or the MCP server does not start | Check that `vVIRTUALtarget_InstallDir` points to the `Exec64` folder that contains `vtt-project-assistant.exe`. Restart your AI tool after you install vVIRTUALtarget, so that it sees the variable. |
| The AI cannot find the vVIRTUALtarget executables | Check that vVIRTUALtarget is installed and that `vVIRTUALtarget_InstallDir` is set, or tell the AI the installation folder. |
| Documentation lookups fail | See [Troubleshooting](../../vector-ai-knowledge/README.md#troubleshooting) on the Vector AI Knowledge Server page. |
| The AI says a task is out of scope | The skills name the areas they do not cover, for example calibration beyond the ASAP2 Updater post-build event, NVRAM or importing a `.vttsut` / `.vmodule` into CANoe. For those, they point to Vector support. |

For problems that are not specific to vVIRTUALtarget, see [Troubleshooting](../../../README.md#troubleshooting) in Setting Up the Marketplace.

## Customize the Assets

The skills (`SKILL.md`) and their `references/` files are plain Markdown files. You can adapt them to your needs.
