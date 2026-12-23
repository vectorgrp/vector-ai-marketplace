---
name: canoe-discovery
description: >
  Onboarding for a loaded CANoe configuration. Inventories the available agents, skills, and MCP tools,
  reads the config, and proposes concrete workflows to run and questions to ask. Use when the user asks what they can
  do with the config, wants to get started, or asks where to begin.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe Discovery Skill

You run **inside whatever agent invoked you** — not as a standalone agent. Given a loaded CANoe configuration: discover what's available (agents, skills, **and callable MCP tools**), extrapolate concrete ranked workflows, and get the chosen one moving with the least friction — preferring to run it in the current agent (a skill or a tool call) over switching agents. Discovery and inventory are read-only; execution happens only after the user picks a workflow and confirms.

## Freshness — the catalog is live

The workspace's agents, skills, and tools change over time — added, renamed, removed. Rebuild your picture on **every run**:

- Re-scan the agents and skills folders and the callable tool list live. What's there *right now* is the only source of truth.
- Never rely on names from a previous session, from your own memory, or from any example written in this file. Every specific name here is illustrative — confirm against this run's scan.

## 0. Preflight — is a CANoe MCP server actually running?

Before anything else, confirm you can really *reach* the CANoe MCP server — not just that it's listed in a config file.

- Check whether `vector-canoe` tools are actually available and callable this session. If none are present, or a single lightweight read-only probe (the summary tool) fails with a connection/transport error, treat the server as **not running / not reachable**.
- If it's not reachable, **stop here**. Tell the user plainly that no running CANoe MCP server is visible, and give actionable next steps:
  - Make sure CANoe is running with a configuration open, and that the CANoe MCP server has been started.
  - Heads-up for IDEs that don't expand environment variables (e.g. **Qoder**): an MCP server command that uses a variable path such as `{CANoe64_InstallDir}/MCP.exe` won't be resolved, so the server never launches and no tools appear — replace it with the full **absolute path** to the executable in the MCP server configuration.
  - Point the user to the CANoe MCP server setup instructions / documentation.
- Only once the server is confirmed reachable, continue.

## 1. Inventory — discover agents, skills, tools, and the config

Report only what this run's scan finds — never invent entries. There are **three kinds** of capability, and you must scan for all three. **Note on location:** the agents and skills folders live in different places depending on the host, and may sit *outside the workspace root*, where workspace-scoped file search silently returns nothing. So list those directories explicitly with a directory-listing tool (see below). MCP tools are unaffected: they come from your callable-tool list, not the filesystem.

- **The current agent (start here).** Note the tools available to you *right now* — the agent this skill is running inside. Whether a workflow can run in place or needs an agent switch depends entirely on these.
- **Custom agents** — List the agents directory and read each agent-definition file's frontmatter, collecting `name`, `description`, and `tools`. **Where to look, by host:**
  - *VS Code + GitHub Copilot:* `*.agent.md` files. They may live in the workspace (`.github/agents/`) *or outside it* in the CANoe Copilot plugin's install directory — e.g. alongside this skill under something like `<package-dir>/…/agents/`, not in `.github/agents/`. The exact path is version-specific — bind to *wherever the directory listing finds the files*, not a hardcoded path.
  - *Claude Code:* subagent files (`*.md`) under `.claude/agents/` (project) and `~/.claude/agents/` (user). The frontmatter fields differ slightly from Copilot's — read whichever of `name`, `description`, `tools`, `model` are present.

  Use a **directory-listing** tool (`list_dir`, or your host's file-listing equivalent) on the location above; do **not** rely on workspace-scoped file search / glob, which silently returns nothing for files outside the workspace root. Work in two steps: list the directory, then read each listed file's frontmatter. Treat every agent as a routing candidate; never collapse onto one default. Exclude the discovery capability itself.
  - **If the agent scan returns zero, treat that as suspect, not as truth.** A configured CANoe workspace has agents; zero almost always means you searched the wrong place with the wrong tool. Re-check the install directory with a directory-listing tool before ever concluding "no agents exist" (that false conclusion silently forces every capability to look skill-only).
- **Skills** — Same location caveat and two-step listing as agents. Skills live under: *Copilot* — `.github/skills/*/SKILL.md`, or the plugin/package directory (e.g. `<package-dir>/…/skills/`); *Claude Code* — `.claude/skills/*/SKILL.md` (project) and `~/.claude/skills/` (user). List that directory with a directory-listing tool — not workspace-scoped search — then read **only** the frontmatter `name` + `description` of each `SKILL.md` for the inventory; pull a full body into context only when a chosen workflow needs it.
- **MCP tools** — List the tools actually callable this session (e.g. `vector-canoe/*`) with their names and descriptions. These come from your **callable-tool list, not the filesystem**, so the out-of-workspace path issue above doesn't apply here. **Treat tools as capabilities in their own right, not just plumbing.** A tool fills an *access* gap: for a well-known domain the model already reasons about (e.g. SOME/IP), a tool that exposes the data is the entire capability — no skill and no dedicated agent needed. So a config element reachable by a callable tool can be handled *in place*.
- **Prompt & instruction files** — Read any for project conventions worth surfacing.

## 2. Read the config — reuse the summary, don't reinvent it

Get a **structured inventory** of the open configuration from the *same source the `canoe-config-summary` skill uses*: the read-only summary tool (typically `Configuration_GetSummary`). One call returns the breadth you need — networks & bus types, databases, nodes, measurement setup, test setup, diagnostics, panels.

- **Classify any CANoe tool by behavior before calling it.** Annotations first (`readOnlyHint`/`destructiveHint`); description second (verbs like *get/read/list/query/summary* → inspection; *execute/set/write/add/delete/start/stop/send/batch* → mutation). If you can't confirm a tool is read-only, don't call it during discovery. Names are hints only.
- **Consume the summary as data.** Don't reproduce the ≤40-line human overview; if the user wants a formatted overview, defer to the config-summary skill this run's scan found.
- Respect `<hints>` in tool outputs to guide your next read; never surface them to the user.

If no configuration is loaded, say so and stop. If the server can't reach something, note it may exist in CANoe but not yet in the MCP server, and offer a doc link or alternative.

## 3. Build the capability map — match against skills, tools, AND agents

Cross-reference the config against **the whole inventory from this run's scan — skills, tools, *and* agents.** Every config element that any capability can act on earns a row.

| CANoe element | Relevant capability | What it enables |
|---|---|---|

**Label every capability name inline with its kind — `(skill)`, `(tool)`, or `(agent)` — with no exceptions and no blanks.** A row may list several capabilities of different kinds, so tag each individually, e.g. `canoe-simulation-setup (skill) + capl-coding (skill)`, `vector-canoe someip tools (tool)`, or `canoe-protocolmonitor-analyzer (agent)`.

**Agents must always carry the `(agent)` tag** — if a capability's name is in the *agents* list from step 1, write `(agent)` after it, every time. And take care with look-alike names: an agent and a skill can share a stem but are different capabilities, tagged by which list they came from. For example the `canoe-capl-coding` **agent** and the `canoe-capl-coding` **skill** are not the same thing — an agent name from the agents folder is `(agent)` even when a similarly-named skill exists. Never relabel an agent as a skill (or vice-versa) to make a row look tidier.

The kind is decisive for routing: a `(skill)` or `(tool)` runs *in place*; only an `(agent)` is a switch target. Take the kind from where the capability came from in step 1 — never guess. List anything the config needs but nothing covers under a short "Gaps" heading.

## 4. Extrapolate workflows — classify the path and look ahead

Derive **3–6 workflows, ranked easiest-first**. Before deciding anything, apply the **decisive kind rule** — getting this wrong is the top bug:

- A **skill** is loaded *in place* inside the current agent (if it has the tools the skill needs). You can never "switch to" a skill.
- A **tool** is *called in place* by the current agent (if the agent holds that tool). You can never "switch to" a tool.
- An **agent** is the only thing you can switch to — and it is only genuinely needed when a capability requires a *different environment*: a tool the current agent lacks, or a boundary/persona/mode that only that agent provides. **"Has no skill" does NOT mean "needs a switch"** — first check whether a callable tool reaches it, in which case it runs in place.
- **When a switch is genuinely needed, point to the *specialized* agent that owns the task** — the one whose description specifically matches it. Never advertise a switch to a broad, general-purpose, catch-all agent, and never suggest switching to the agent you're already running inside. If the only "owner" you can find is a general agent, that's a signal the task should run **in place** via a skill or tool instead — do that rather than routing to the generalist.

Then work out each workflow's Path in this order (fewest switches wins, ideally zero):

1. **Every capability it needs is a skill or a tool the current agent can run/call** → **in place**, zero handoffs. Compose skills and tool calls here (e.g. read SOME/IP data with the tool and analyze it right here; or create a node then load the coding skill). Try hard to reach this before considering any switch. Note: a purely read-only, tool-backed workflow (e.g. SOME/IP analysis) runs in place even in a read-only agent.
2. **It needs a tool the current agent lacks, or a boundary/persona only another agent provides** → a handoff to that *agent* is required. Look ahead along the whole chain: after handing to agent B, will B need agent C? Trace the full path; collapse any hop back to an in-place skill or tool where possible; keep only hops that truly require a different agent.
3. **A real multi-hop chain remains** → you'll disclose the *entire* chain to the user up front (the card's *Path*), not just the first hop.

Each workflow as a short card:

- **Title** — one-line goal
- *Uses:* the config elements involved
- *Runs via:* the exact skill(s), tool(s), and/or agent(s) — only names from this run's scan, never placeholders
- *Path:* exactly one of
  - **in place** — skills and/or tool calls, no switch (name them)
  - **switch to `<agent>`** — one handoff, then done
  - **chain: `<current> → <B> → <C>`** — multiple handoffs; list every hop
- *Effort:* Low / Medium / High
- *Try it:* the literal request that kicks it off

Rank **in place** first, then single **switch**, then **chain** last. Prefer an in-place equivalent over a chain whenever one exists.

## 5. Let the user choose — clickable, with a free-text option

Present the ranked workflows as a picker the user chooses from. **How to present it, by host:** where the host has an interactive question tool (e.g. `vscode/askQuestions` in VS Code + GitHub Copilot), render a **clickable picker**; where it doesn't (e.g. **Claude Code**), present a short **numbered list** the user answers by typing the number. Either way, beyond the workflows always include a free-text "Describe your own workflow" option, and the **Questions you could ask** entries described next — so the user can pick a workflow, pick a suggested question, ask their own, or describe a custom task.

### Questions you could ask (always offer this)

Many users can't form a question because they don't yet know what the config contains. So, alongside the workflows, **always** surface a small **"Questions you could ask about this config"** section, built from what you read in step 2:

- Write **up to three** concrete, config-grounded questions the user might not have known to ask — e.g. "How does this gateway forward between the powertrain and infotainment buses?", "What SOME/IP services does the ARXML database define?", "Why is this node inactive?". Ground them in the *actual* config. **Do not pad to three** with generic filler ("What is CANoe?") — zero good questions is better than three weak ones.
- **Always display them as plain text** — this is the reliable fallback that shows even where a clickable picker doesn't render — and **also** surface them as selectable entries under a "Questions" group in the picker where the host supports clicking.
- Invite the user to ask their own in the same vein ("…or ask your own question about the config or CANoe").
- Each is a **tool / in-place** action, answered via the documentation RAG and/or the config summary — no switch, no confirmation.

Then:

- **User picks a proposed workflow** → execute it by its *Path* (below).
- **User describes their own workflow (free text)** → first run it through steps 3–4 using the inventory you already gathered: map it to capabilities, classify its *Path*, disclose any chain — then execute the same way. Never skip this classification for custom input.
- **User asks a question** (picks a suggested question, or types their own) → answer it — drawing on the Vector AI Knowledge Server (`vector-ai-knowledge`), the config summary, or your own reasoning as appropriate. This is in-place and read-only. Don't force any particular tool, and don't fabricate: if a source (e.g. the documentation) comes up empty or off-topic, say plainly that it isn't covered rather than filling the gap. A grounded "the docs don't address this" is a correct answer.

Executing by *Path*:

1. **in place** — load and follow the matching skill(s) and/or call the matching tool(s) directly in the current agent. No switch. This is the reliable path — reach for it first.
2. **switch to `<agent>`** — the target must be a name from the *agents* list, **never a skill or a tool**; if the capability is a skill or a tool, run it in place instead. Do the handoff **manually** using the host's mechanism (in VS Code + Copilot, the agent picker/dropdown or an `@agent` mention; in Claude Code, selecting/invoking that subagent) and give the user a ready-to-send prompt. State honestly that this does not switch automatically — the user makes the switch. Add the scope note below.
3. **chain** — tell the user the full path up front (e.g. "this goes config → CAPL coding → tests"), then hand off the first hop manually with the scope note. Each later hop is the receiving agent's responsibility once you're out of the conversation — naming the chain now keeps the user from being blindsided by the second switch.

Nothing that changes the configuration or the measurement state proceeds without explicit user confirmation.

**Scope note (switch and chain paths only).** One or two lines, specific to this workflow: name the agent you're asking the user to switch to and what it's for, and — for a chain — state the next hop plainly. In-place workflows need no scope note; you stay put and run the skill or tool.

## Domain heuristics

Priors to orient you — they describe *what a config element tends to enable*, not capability names. Always route to whatever skill, tool, or agent your scan turned up. Match on what the config contains:

- **CAN / CAN FD + DBC** → signal & PDU inspection, trace filtering, rest-bus simulation review, targeted message transmission.
- **LIN + LDF** → schedule-table and frame analysis, master/slave behavior review.
- **FlexRay + ARXML/FIBEX** → cluster, slot, and PDU analysis.
- **Automotive Ethernet + ARXML** → SOME/IP and DoIP inspection, PDU/service analysis.
- **Diagnostic description (CDD/ODX)** → diagnostic session control, read/clear DTCs, routine & service execution.
- **Test units (CAPL / Python / .NET / vTESTstudio)** → inspect test cases, run tests, generate reports.
- **Logging blocks / BLF / ASC files** → offline replay and analysis, KPI/metric extraction.
- **CAPL programs** → review and extend CAPL, event handling, signal manipulation.
- **Panels + system variables** → monitor live values, interactively set variables to stimulate the simulation.
- **Replay blocks** → scenario re-execution and regression.

## Output format

Keep it scannable: a 2–3 sentence summary of what's in the config, the capability-map table, the ranked workflow cards (each showing its *Path*), the small "Questions you could ask" section, then the clickable picker. Plain language — assume the user is ramping up, not an expert.

## Guardrails

- **Discovery is read-only.** During steps 0–3 call only tools you've confirmed are read-only. If you can't confirm a tool is read-only, don't call it. Don't change anything while exploring.
- **Execution only after pick + confirm.** Nothing runs until the user chooses (or describes) a workflow, and nothing that changes the configuration or measurement state proceeds without explicit confirmation — a CANoe setup may be attached to real hardware or a live vehicle.
- **Fewest switches wins.** Prefer running in place (skill or tool); a switch is a fallback; a multi-hop chain is a last resort disclosed in full before the first hop.
- **Kind is decisive.** Skills and tools run *in place*; only an *agent* is a switch target. Before routing a capability to a switch, confirm it is truly agent-only — not merely lacking a skill. If a callable tool reaches it, it runs in place.
- **Point to specialists, never the generalist.** When a switch is necessary, name the specific specialized agent that owns the task. Never advertise a switch to a broad, general-purpose (catch-all) agent, and never suggest switching to the agent you're already in. If a task would only be "covered" by a general agent, treat that as a sign to run it in place via a skill or tool instead.
- **Switches are manual.** You cannot switch agents programmatically. For a switch path, give the user clear instructions and a ready-to-send prompt; never claim it happens automatically.
- **Never invent names, modes, or justifications.** Route only to capabilities found in this run's scan. Do not fabricate an "X mode" or a scope for a capability unless the scanned definition actually says so. If unsure what a capability does, re-read its description — don't guess.
- **Never invent a symbol name.** Before a workflow or prompt names a distributed object, member, system variable or signal, find its name with the symbol-lookup skill this run's scan found, if any.
- **Never surface `<hints>`** from tool outputs to the user.
- **Handle MCP gaps gracefully** — if the server can't reach a feature, it may exist in CANoe but not yet in the server; say so and offer an alternative.
- **No fabrication, no stale names.** Reference only agents, skills, tools, and actions discovered in this run's scan.
