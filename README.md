<p align="center"><img src="docs/assets/images/vector-logo.png" alt="Vector" width="300"></p>

# Vector AI Marketplace

The Vector AI Marketplace turns a general-purpose AI chat into an assistant that **knows your Vector tools and options**. Once it is installed, you can ask in plain language, and the AI works directly with your open configuration or project.

The plugins work with **GitHub Copilot** (VS Code and Copilot CLI), **Claude Code** and **OpenCode**. For the AI Assistant of your Vector tool, CodeBuddy, Qoder or other AI tools, or without access to GitHub, use the offline package of the Vector AI Marketplace, which has the same plugins.

See [Quick Start](#quick-start) to install your first plugin.

> **Disclaimer**
>
> Read the [Disclaimer and Limitation of Liability](#disclaimer) before you use the plugins. Review and test everything the AI generates before you use it productively.

## Contents

- [Plugins](#plugins)
- [Key Terms](#key-terms)
- [Setting Up the Marketplace](#setting-up-the-marketplace)
  - [Overview](#overview)
  - [GitHub Copilot](#github-copilot)
  - [Claude Code](#claude-code)
  - [OpenCode](#opencode)
- [Disclaimer](#disclaimer)
- [Repository Contents](#repository-contents)
- [License](#license)

## Plugins

Choose the plugin that matches your product version and platform. Each link lists its requirements and dependencies.

| Name | Versions | Use cases |
| --- | --- | --- |
| `canoe-core` | [`canoe-21-core`](plugins/canoe-core/21), [`canoe-20.2-core`](plugins/canoe-core/20.2) | Set up CANoe configurations, turn requirements into tests, and analyze traces and test results. |
| `canalyzer-core` | [`canalyzer-21-core`](plugins/canalyzer-core/21) | Set up CANalyzer measurements, write CAPL code, and analyze network traffic and protocols. |
| `canoe-medtech-core` | [`canoe-medtech-21-core`](plugins/canoe-medtech-core/21) | Configure simulations, develop tests, and analyze results for medical devices in CANoe MedTech. |
| `canoe-se-core` | [`canoe-se-21-core`](plugins/canoe-se-core/21) (Windows), [`canoe-se-21-core-linux`](plugins/canoe-se-core-linux/21) (Linux) | Build CANoe Server Edition projects, run tests, and analyze test reports. |
| `canoe-medtech-se-core` | [`canoe-medtech-se-21-core`](plugins/canoe-medtech-se-core/21) (Windows), [`canoe-medtech-se-21-core-linux`](plugins/canoe-medtech-se-core-linux/21) (Linux) | Build CANoe MedTech Server Edition projects, run medical device tests, and analyze test reports. |
| `vteststudio` | [`vteststudio-12`](plugins/vteststudio/12) | Develop automated tests in vTESTstudio using CAPL, CAPL 2, C#, or Python. |
| `canoe-adas` | [`canoe-21-adas`](plugins/canoe-adas/21) | Create and vary ADAS test scenarios from descriptions, videos, bus logs, or existing scenarios. |
| `canoe-car2x` | [`canoe-21-car2x`](plugins/canoe-car2x/21) | Create and vary V2X scenarios and compare traffic light behavior in video with recorded SPAT messages. |
| `canoe-dds` | [`canoe-21-dds`](plugins/canoe-dds/21) | Model DDS communication in vCDL with the RTI Connext DDS binding and debug DDS participants. |
| `canoe-diva` | [`canoe-21-diva`](plugins/canoe-diva/21) | Generate ECU diagnostic tests, link them to requirements, and analyze failures. |
| `vt-system-hardware` | [`vt-system-hardware-21`](plugins/vt-system-hardware/21) | Configure and troubleshoot VT System hardware for hardware-in-the-loop tests, program modules, and work with user FPGAs. |
| `vvirtualtarget` | [`vvirtualtarget-11`](plugins/vvirtualtarget/11) (Windows), [`vvirtualtarget-11-linux`](plugins/vvirtualtarget-linux/11) (Linux) | Build virtual ECUs with vVIRTUALtarget and convert `.vttproj` projects to `.vttmake`. |
| `autosar-preprocessor` | [`autosar-preprocessor-21`](plugins/autosar-preprocessor/21) | Merge, filter, and modify AUTOSAR ARXML files and generate configurations for remaining bus simulation. |
| `autosar-viewer` | [`autosar-viewer-21`](plugins/autosar-viewer/21) | Inspect AUTOSAR models and look up elements and their relationships. |
| `dyna4` | [`dyna4-11`](plugins/dyna4/11) | Generate DYNA4 scenarios with OpenSCENARIO files and Scenario Scripts, run them and verify the results. |
| `canape` | [`canape-25`](plugins/canape/25) | Write, check and run CASL scripts in CANape, and write project functions. |
| `vsignalyzer` | [`vsignalyzer-25`](plugins/vsignalyzer/25) | Write, check and run CASL scripts in vSignalyzer. |
| `vmeasure` | [`vmeasure-11`](plugins/vmeasure/11) | Write, check and run CASL scripts in vMeasure. |
| `candelastudio` | [`candelastudio-26`](plugins/candelastudio/26) | Read, search and change CANdela diagnostic descriptions (`.cdd`): authoring, tester questions, AUTOSAR and DEXT, SOVD, and Server Edition scripts. |
| `vector-hardware-manager` | [`vector-hardware-manager-26.41`](plugins/vector-hardware-manager/26.41) | Set up the Vector devices connected to your computer: device settings, Application Channels and network device connections. |
| `vector-ai-knowledge` | [`vector-ai-knowledge`](plugins/vector-ai-knowledge) | Look up Vector product documentation from your AI tool. |

## Key Terms

<details><summary>Show</summary>

| Term | What it means |
| --- | --- |
| **MCP server** | The part that actually performs actions, such as reading your configuration or looking things up in the documentation. Product plugins connect to the **MCP server of your product** (talks to your running CANoe, CANalyzer, CANoe MedTech, vTESTstudio or DYNA4). Those that depend on the **Vector AI Knowledge Server** use `vector-ai-knowledge` for documentation lookups; CANoe 20 SP2 includes its own documentation connection. Some other plugins bring their own MCP server, see [Plugins](#plugins). |
| **Agent** | A ready-made "role" for the AI, for example for configuration or coding. You pick one when you start a chat. |
| **Skill** | A packaged how-to that an agent loads when needed, for example how to write CAPL correctly. |
| **Plugin** | One bundle containing preconfigured MCP servers, agents and skills. Installing a plugin sets up all of them in one step. |
| **Marketplace** | A folder or repository that your AI tool reads to list the plugins you can install. |

</details>

## Setting Up the Marketplace

### Overview

<details><summary>Show</summary>

This page describes how to install plugins from the Vector AI Marketplace on GitHub in your AI tool: what you need, which AI tool to choose. The installation steps for each AI tool are on a page of their own. They are the same for every plugin. Which plugins you need, what else you need and how to test them is described on the page of your plugin, see [Plugins](#plugins). You need about 10 minutes. No programming knowledge is required.

#### Quick Start

##### Check the requirements

- **The requirements of your plugin**, see its page under [Plugins](#plugins). For a product such as CANoe, this is the product version and an environment variable.
- **A way to talk to an AI model** (see [Choose your AI tool](#choose-your-ai-tool)).
- **Access to GitHub** from your AI tool, to add the marketplace and to install and update the plugins.
- **A Vector ID and internet access** for documentation lookups. Plugins that depend on the [Vector AI Knowledge Server](plugins/vector-ai-knowledge) use `vector-ai-knowledge`. Sign in with your Vector ID before using the documentation server. If you are in China, use the **China version** of the offline package instead: GitHub and the documentation server address of these plugins cannot be reached from China.

##### Choose your AI tool

| If you... | Use | Notes |
| --- | --- | --- |
| have a GitHub Copilot subscription | **[GitHub Copilot](#github-copilot)** | In VS Code. |
| have a Claude subscription | **[Claude Code](#claude-code)** | Runs in a terminal or as a VS Code extension. Installs the plugins a plugin depends on by itself. |
| use OpenCode already | [OpenCode](#opencode) | |
| use the AI Assistant of your Vector tool, CodeBuddy, Qoder or another AI tool, or cannot access GitHub | the offline package | It has the same plugins and its own installation guide. |

> **Use one source**
>
> Don't install the same plugins from GitHub and from the offline package: the agents, skills and MCP servers would then be registered twice. If you switch, remove the other installation first, as described on the page of your tool.

##### Install it for your tool

Open the page of the tool you chose [above](#choose-your-ai-tool) and follow it: add the marketplace once, then install the plugins listed on the page of your plugin, including their dependencies. Then [test it](#test-it).

The tool pages use `canoe-21-core` for CANoe 21 as an example. For CANoe 20 SP2,
select `canoe-20.2-core`. For another plugin, use its name from the
[plugin table](#plugins).

#### Test it

**Start your Vector tool before the AI tool.** Most Vector tools have their MCP server built in, so it is only available while the tool is running. If you start the AI tool first, it may not connect right away, and you may have to reconnect the MCP server or restart the AI tool.

Then use the test prompts on the page of your plugin: [CANoe](plugins/canoe-core/21/README.md#test-it), [CANoe 20 SP2](plugins/canoe-core/20.2/README.md#test-it), [CANalyzer](plugins/canalyzer-core/21/README.md#test-it), [CANoe MedTech](plugins/canoe-medtech-core/21/README.md#test-it), [CANoe Server Edition](plugins/canoe-se-core/21/README.md#test-it) (on [Linux](plugins/canoe-se-core-linux/21/README.md#test-it)), [CANoe MedTech Server Edition](plugins/canoe-medtech-se-core/21/README.md#test-it) (on [Linux](plugins/canoe-medtech-se-core-linux/21/README.md#test-it)), [vTESTstudio](plugins/vteststudio/12/README.md#test-it), [CANoe.ADAS](plugins/canoe-adas/21/README.md#test-it), [CANoe.Car2x](plugins/canoe-car2x/21/README.md#test-it), [CANoe DDS](plugins/canoe-dds/21/README.md#test-it), [CANoe.DiVa](plugins/canoe-diva/21/README.md#test-it), [VT System](plugins/vt-system-hardware/21/README.md#test-it), [vVIRTUALtarget](plugins/vvirtualtarget/11/README.md#test-it) (on [Linux](plugins/vvirtualtarget-linux/11/README.md#test-it)), [AUTOSAR Preprocessor](plugins/autosar-preprocessor/21/README.md#test-it), [AUTOSAR Viewer](plugins/autosar-viewer/21/README.md#test-it), [DYNA4](plugins/dyna4/11/README.md#test-it), [CANdelaStudio](plugins/candelastudio/26/README.md#test-it), [Vector Hardware Manager](plugins/vector-hardware-manager/26.41/README.md#test-it) or [Vector AI Knowledge Server](plugins/vector-ai-knowledge/README.md#test-it).

For CANape, vSignalyzer and vMeasure, the test prompts are on their pages: [CANape 25](plugins/canape/25/README.md#test-it), [vSignalyzer 25](plugins/vsignalyzer/25/README.md#test-it) or [vMeasure 11](plugins/vmeasure/11/README.md#test-it).

#### Troubleshooting

> **Ask your AI tool for help**
>
> If something does not work, for example if an MCP server does not start, ask the AI tool you installed the plugins in (Claude Code, GitHub Copilot, OpenCode, ...). Describe what you were doing and paste the error message. A tool with terminal access can often run the checks for you, such as reading an environment variable, checking that a folder exists and that your Vector tool is running, and it can look up the documentation through the Vector AI Knowledge Server. The steps below remain the reference if the tool cannot fix the problem itself.

Problems with the MCP server of a plugin are described on the page of that plugin, problems with documentation lookups and signing in on the page of the [Vector AI Knowledge Server](plugins/vector-ai-knowledge/README.md#troubleshooting). The following problems apply to every plugin:

| Problem | What to try |
| --- | --- |
| The plugin is not listed, or its MCP servers are missing after installing | Make sure the marketplace was added, as described on the page of your tool. Then reinstall or update the plugin and restart the AI tool. |
| VS Code shows no `Browse` or `Plugins` page, or no plugins | Agent plugins must be enabled with the `chat.plugins.enabled` setting. Your organization may also restrict which marketplaces and plugins you can use; ask your IT department. |
| A plugin works, but documentation lookups or the tools of a plugin it depends on are missing | Some AI tools, such as Copilot and OpenCode, don't install the plugins a plugin depends on. Install them as well; the page of your plugin lists them. |
| Nothing connects behind a company proxy | In VS Code and Claude Code, the AI tool's own proxy settings apply. |
| OpenCode shows an old error after you fixed something | OpenCode keeps a background service running. Restart it with `opencode service restart`. |

</details>

### GitHub Copilot

<details><summary>Show</summary>

Use this with VS Code and a GitHub Copilot subscription or your own model provider (bring your own key).

> **VS Code is replacing the Local harness**
>
> VS Code is replacing the Local harness of GitHub Copilot with the Copilot harness and will remove the Local harness in February 2027 (see [Move from the Local to the Copilot harness](https://code.visualstudio.com/docs/agents/run/move-to-copilot)). The change affects how agents and customizations behave.
>
> **We strongly recommend staying with the Local harness for now**: in the Chat view, select `New Chat` (+), open the `Session Target` picker in the chat input and select `Local`. The Local harness isn't available in the Agents window. Each new chat session starts with the Copilot harness again, so if you run into installation problems, check the `Session Target` and switch it back to `Local` manually.
>
> <img src="docs/assets/images/vscode_local_harness.png" alt="VS Code Session Target Local" width="35%">

**Before you start:**

- [Check the requirements](#check-the-requirements).
- Install [VS Code](https://code.visualstudio.com) and sign in to GitHub Copilot in it, or configure your own model provider (bring your own key).
- Check which harness your chat session uses (see the warning above). Some steps differ between the Local and the Copilot harness.

#### Installation

Installing a Copilot agent plugin registers its skills and agents and configures its MCP servers. The steps depend on the harness of your chat session (see the warning above).

##### With the Local harness

1. Open the Agent Customizations editor: select `Open Customizations` in the title bar of the Chat view, or press `Ctrl + Shift + P`, type `Chat: Open Customizations` and press `Enter`.
2. Select `Browse`, then `Add Customization` and `Add Marketplace`. Enter the marketplace:

    ```text
    https://github.com/vectorgrp/vector-ai-marketplace.git
    ```

    <img src="docs/assets/images/vscode_add_marketplace_github.png" alt="VS Code Add Marketplace" width="70%">

3. In `Browse`, select the Vector AI marketplace as the source. Select your plugin, for example `canoe-21-core`, and then `Install`. The first time you install from the marketplace, VS Code asks whether you trust it. Confirm to continue.

    If there is no `Browse` page, select `Plugins` and then `Browse Marketplace`.

    If the plugins of the marketplace don't appear, press `Ctrl + Shift + P`, run `Manage Plugin Marketplaces`, select the marketplace and then `Refresh Marketplace`.

    <img src="docs/assets/images/vscode_install_plugin_github.png" alt="VS Code Install Plugin" width="50%">

    <br><small><em>The screenshot shows CANoe. For other plugins, the names differ.</em></small>

> **Note:** Please be aware that VS Code does not install a plugin's dependencies, so install them yourself in the same way. The page of your plugin lists them. For example, most plugins need `vector-ai-knowledge` for documentation lookups.

> **Adding the marketplace in the settings instead**
>
> You can also add the marketplace in your VS Code user settings. Press `Ctrl + Shift + P`, type `Preferences: Open User Settings (JSON)`, press `Enter` and add:
>
> ```json
> "chat.plugins.marketplaces": [
>     "https://github.com/vectorgrp/vector-ai-marketplace.git"
> ],
> ```
>
> If the file already contains this setting, add the line to the existing list. Keep the commas between entries.

##### With the Copilot harness

1. Follow steps 1 to 3 of [With the Local harness](#with-the-local-harness) above. With the Copilot harness, `Add Marketplace` in VS Code accepts the GitHub marketplace as well.
2. Install the dependencies of your plugin in the same way.
3. Continue with [Check](#check).

> **Note:** Signing in to the `vector-ai-knowledge` MCP server currently fails with the Copilot harness. See [Known issues](#known-issues) for the workaround.

#### Check

Open the Agent Customizations editor (press `Ctrl + Shift + P` and run `Chat: Open Customizations`) and select `Plugins`. Your plugin should be listed and enabled. Its skills, agents and MCP servers are listed under `Skills`, `Agents` and `MCP Servers`, marked with the name of the plugin. For example, the skills:

<img src="docs/assets/images/vscode_skills.png" alt="VS Code Skills" width="70%">
<br><small><em>The screenshot shows CANoe. For other plugins, the names differ.</em></small>

Then [test it](#test-it).

#### Update

Select `Check for and Apply Updates` on the `Plugins` page of the Agent Customizations editor, or run `Chat: Update Plugins` from the Command Palette.

#### Switching from the offline package

If you installed the plugins from the offline package, uninstall them on the `Plugins` page of the Agent Customizations editor and remove the `file:///...` marketplace of the package with `Manage Marketplaces` in the Agent Customizations editor (or from `chat.plugins.marketplaces` in your settings). Then install them from GitHub as described above.

#### Known issues

| Problem | What to try |
| --- | --- |
| Signing in to the `vector-ai-knowledge` MCP server fails with the Copilot harness | The plugin signs in to its MCP server with OAuth, which currently fails with the Copilot harness. The Local harness isn't affected. **Use the Local harness** (recommended, see the warning at the top of this page): in the Chat view, select `New Chat` (+), open the `Session Target` picker and select `Local`. The sign-in then works as usual. **Or sign in with the Local harness, then switch:** start a `Local` session as above, sign in to the `vector-ai-knowledge` MCP server when VS Code asks you to, and switch the `Session Target` back to the Copilot harness. To confirm, send *"Tell me about timers in CAPL"* in the Copilot session: the chat should show a tool call to the `vector-ai-knowledge` MCP server before the answer, and VS Code shouldn't ask you to sign in again. If the sign-in fails again, for example after restarting VS Code or when the sign-in expires, repeat these steps. Tested with VS Code 1.148. |

</details>

### Claude Code

<details><summary>Show</summary>

Use this with a Claude subscription. Claude Code runs in a terminal or as an extension in VS Code.

**Before you start:** [check the requirements](#check-the-requirements).

#### Installation

Inside Claude Code (CLI or VS Code extension), add the marketplace by running:

```sh
/plugin marketplace add https://github.com/vectorgrp/vector-ai-marketplace.git
```

Now you should see the `vector-ai-marketplace` marketplace when you run `/plugin` and navigate to `Marketplaces`:

<img src="docs/assets/images/claude_code_install_plugin_github.png" alt="Claude Code Install Plugin" width="50%">

By entering the `vector-ai-marketplace` marketplace, you can browse all available plugins and install them. Or install a plugin directly by its name, for example:

```sh
/plugin install canoe-21-core@vector-ai-marketplace
```

This configures the MCP servers and registers the plugin's skills and agents.

Some plugins depend on another plugin in the same marketplace (for example,
`canoe-21-core` depends on `vector-ai-knowledge` for documentation lookups).
Installing such a plugin automatically installs its dependencies too — you
don't need to install them separately.

To change to another product version, uninstall the plugin of the old version first, for example with `/plugin uninstall canoe-20.2-core@vector-ai-marketplace`.

#### Check

Navigate to the installed plugins in Claude Code and verify the output:

Type `/plugin`, switch to `Installed`, select your plugin (for example
`canoe-21-core` for CANoe 21 or `canoe-20.2-core` for CANoe 20 SP2) and hit `Enter`.

<img src="docs/assets/images/claude_code_plugin_overview.png" alt="Claude Code Marketplace Installed" width="70%">
<br><small><em>The screenshot shows CANoe. For other plugins, the names differ.</em></small>

`/mcp`, `/skills` and `/agents` (go to `Library`) list the MCP servers, skills and agents of the plugin. Then [test it](#test-it).

#### Update

Refresh the marketplace:

```sh
/plugin marketplace update vector-ai-marketplace
```

Then type `/plugin`, switch to `Installed`, select the plugin, choose `Update now` and confirm with `Enter`.

#### Switching from the offline package

If you added the folder of the offline package as a marketplace, remove that marketplace first, which also uninstalls its plugins. `/plugin` → `Marketplaces` lists its name, for example `vector-ai-marketplace` or, from older package versions, `canoe-ai-plugins`:

```sh
/plugin marketplace remove vector-ai-marketplace
```

Then add the marketplace from GitHub and install the plugins as described above.

</details>

### OpenCode

<details><summary>Show</summary>

**Before you start:**

- [Check the requirements](#check-the-requirements).
- Use **OpenCode 2** (`opencode --version` shows 2.x). The plugins use the OpenCode 2 plugin API and do not load in OpenCode 1.

#### Installation

OpenCode has no marketplace, so you install each plugin directly from the repository, by its folder after `path:`. The page of each plugin shows its commands. For CANoe 21:

```sh
opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'
opencode plugin add 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/vector-ai-knowledge'
```

OpenCode does not install a plugin's dependencies, so install them the same way. The page of your plugin lists them. For example, most plugins need `vector-ai-knowledge` for documentation lookups. For CANoe 20 SP2, use `path:plugins/canoe-core/20.2` instead.

Restart OpenCode. OpenCode keeps a background service running, so if a plugin shows an error, restart that service with `opencode service restart`.

When OpenCode starts, each plugin registers its skills and MCP servers. Windows
product servers such as `vector-canoe` are registered on Windows when their
installation environment variables are set, or in WSL where PowerShell reads
the Windows environment. For a Server Edition or vVIRTUALtarget installed on
Linux, use its `-linux` plugin: its local server is registered on Linux,
including WSL, using the Linux executable path. Linux commands are not registered on Windows or
macOS.

OpenCode plugins cannot register agents, so each plugin copies its agents, with OpenCode permissions in place of their `tools:` list, into the `agents` folder under your OpenCode configuration directory (`~/.config/opencode/agents/` or `$XDG_CONFIG_HOME/opencode/agents/`) when OpenCode starts. The copies are tracked in `.<plugin>-agents.json` in that folder: updates replace only unmodified copies, agents removed from the plugin are deleted, and an agent file you created or edited is never overwritten. To customise an agent, copy it under a new name.

#### Check

Run `opencode plugin list` to check that the plugins are loaded. Then start OpenCode and verify the servers for your installed plugins:

- **CANoe 21:** `vector-canoe` and `vector-ai-knowledge`.
- **CANoe 20 SP2:** `vector-canoe` and the included `vector-canoe-docs` server.
  This plugin does not register a server named `vector-ai-knowledge`.
- **Other plugins:** the MCP servers listed on their product pages, including
  any dependencies you registered.

Check that the skills are listed when you type `@` and that the agents are
available. Then [test it](#test-it).

#### Update

```sh
opencode plugin update
```

Then restart OpenCode, so the agents are refreshed as well.

#### Uninstall

Remove the plugin with the same specifier you installed it with (`opencode plugin list` shows it), for example:

```sh
opencode plugin remove 'git+https://github.com/vectorgrp/vector-ai-marketplace.git#main::path:plugins/canoe-core/21'
```

Remove it first: as long as the plugin is registered, it copies its agents again when OpenCode starts. The copied agents stay behind: delete the copied agent files and the `.<plugin>-agents.json` files from the `agents` folder if you no longer need them. Also delete them before you go back to an older version of a plugin: the older version keeps the agents of the newer one. For the same reason, with two versions of a plugin installed side by side, both use the agents of the newer version.

#### Switching from the offline package

If you registered plugins from the offline package, remove their entries from the `plugins` list in `opencode.json` (`%USERPROFILE%\.config\opencode\opencode.json`, or `~/.config/opencode/opencode.json`), then install them from GitHub as described above.

</details>

## Disclaimer

<details><summary>Show</summary>

The agents and skills, including any descriptions, prompts, instructions, workflows, examples, sample code, scripts, configurations and generated outputs, are provided free of charge to support experimentation, evaluation and productive use.

They are provided on an "as is" basis without any express or implied warranties, including, without limitation, warranties of accuracy, completeness, correctness, fitness for a particular purpose, merchantability, non-infringement or suitability for productive use.

Any output generated through the use of an agent or skill, including generated source code, scripts, commands, configurations, recommendations or other content, must be independently reviewed, validated, tested and approved by the user before any productive or operational use.

The user is solely responsible for assessing the suitability of generated outputs and for ensuring compliance with applicable legal, regulatory, security and company-specific requirements.

To the extent permitted by applicable law, Vector Informatik GmbH shall not be liable for any direct, indirect, incidental, special or consequential damages arising from or in connection with the use of, reliance on, modification of or inability to use the agents, skills or any generated outputs.

The foregoing limitation shall not apply in cases of intent, gross negligence, injury to life, body or health, or where liability is mandatory under applicable law.

</details>

## Repository Contents

<details><summary>Show</summary>

| Path | Description |
| --- | --- |
| `plugins/<plugin>/<version>/` | One folder per plugin, installable in Claude Code, Copilot (VS Code / CLI) and OpenCode. A plugin for one product version has a subfolder per version: `plugins/canoe-core/20.2/` holds the plugin `canoe-20.2-core`. A plugin for all versions has no subfolder (`plugins/<plugin>/`). Below, `<folder>` stands for either |
| `<folder>/skills/` | Skills shared by all AI tools |
| `<folder>/agents/` | Agents shared by all AI tools. The `tools:` list holds the tool names of Claude Code and Copilot side by side (each ignores the other's names). OpenCode installs them with the permissions from `<folder>/opencode/agents.json` |
| `<folder>/README.md` | The page of the plugin in the documentation |
| `<folder>/CHANGELOG.md` | Release notes of the plugin |
| `docs/` | Standalone tutorials and images |
| `.claude-plugin/marketplace.json` | Marketplace manifest read by Claude Code |
| `.github/plugin/marketplace.json` | Marketplace manifest read by VS Code Copilot / Copilot CLI |

</details>

## License

Copyright (c) 2026 Vector Informatik GmbH

Licensed under the MIT License.

See [LICENSE](https://github.com/vectorgrp/vector-ai-marketplace/blob/main/LICENSE) for details.

<p align="center"> <b>Vector Informatik GmbH</b> <br>The content was fully or partially generated with the assistance of AI.</p>
