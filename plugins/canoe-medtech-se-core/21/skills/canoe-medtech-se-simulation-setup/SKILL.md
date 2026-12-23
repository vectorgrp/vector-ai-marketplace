---
name: canoe-medtech-se-simulation-setup
description: 'Set up and maintain CANoe MedTech Server Edition simulation configurations. Use when adding or wiring networks, databases, nodes, gateways, node layers (modeling libraries), or starting validation for a CANoe MedTech Server Edition environment.'
argument-hint: 'What should I create or update in the CANoe MedTech Server Edition simulation setup?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Server Edition Simulation Setup

Use this skill to set up or maintain CANoe MedTech Server Edition simulation topology: networks, channels, databases, simulation nodes, gateways, and scenarios. There is no live, incremental topology API in SE — no DE-style `Configuration_CreateConfiguration`, `GetClusters`/`GetDatabaseNodes`, `AssignToNetwork`, or `AddNodeLayerToAllNodes`. `Configuration_Create` does exist, but it only selects an environment, test units and scenario to build; it does not author topology. The entire topology is a declarative tree in `venvironment.yaml`: apply when adding or editing `can-networks:`/`ethernet-networks:`/etc. entries, `simulation-nodes:` entries and their `network-assignments`, or `scenarios:`, then selecting the environment with `Configuration_Create` and building with `Configuration_Build` to validate.

## Procedure

1. **Assess starting point.**
   - **Existing project:** Call `Project_Open(projectDir)` to get the environment's `env:` handle (`workspaceDir` is optional, default `<projectDir>/.vector/mcp`; pass one only if it lies outside the project folder), then read its `venvironment.yaml` directly to see current networks, nodes, datasources, and scenarios — there is no metadata-query tool for topology in SE.
   - **From scratch:** Author a new `venvironment.yaml` against the schema under `installation.schemasDir` (from `Project_Open`'s answer) — one JSON Schema folder per `schemaVersion`; do not guess a key's name or location from memory or the DE analogy. Inventory the given artifacts (database files, program files) the same way as DE; the user's requirements and database contents still define the target topology. Once the file is written, call `Project_Open` again: an environment added after the project was opened has no `env:` handle until it is reopened. If the new environment is not listed, look in `rejectedEnvironments[]` — a `venvironment.yaml` the server cannot parse shows up there (with its `detail`), not as a build error.

2. **Plan topology.** Determine target networks, node-to-network assignments, cross-network gateways, and the scenario(s) that should carry each variant.
   - **From databases:** There is no live cluster/node discovery tool. Open each `.dbc`/`.arxml` file directly to read its clusters (networks) and ECU (node) names — the same approach `canoe-medtech-se-python-coding`'s `signal_access.md` uses for signal lookup.
   - **Gateways:** an ECU appearing in multiple databases is a gateway candidate. Unlike DE's two-step primary/secondary dance (`AssignToNetwork` after creation), a gateway in SE is just a `simulation-nodes:` entry whose `network-assignments:` lists more than one network — declared once, no ordering step.

3. **Declare databases, then networks and their channel.** Declare each database file once under the top-level `databases:` list (`name` + `file-path`); a network's `database:` names that entry **by `name`**, not by file path directly — `database:` can also be a list of names when a network is split across several database files. Add an entry under `can-networks:` (or `ethernet-networks:`, etc., per bus type) for each required bus:
   - `application-channel:` is the SE equivalent of a DE channel number — it binds the network to a physical/virtual channel (and, with real hardware, to the Vector Hardware Manager's Application Channel Configuration). Give each network on a separate bus its own `application-channel`.
   - `mapping:` chooses what the network actually connects to: `internal-simulator` (default, no real hardware or SIL Kit involved), `external-sil-kit`, `tunnel-protocol`, or **`external-hardware`** to bind to a real device on that `application-channel`. **`external-hardware` exists only from `venvironment.yaml` `version: 3.0.0` on** — on an older version the key is rejected outright (not just defaulted), so check the file's `version:` before assuming hardware binding is unavailable. When bumping, go to at least `4.0.0` (pick from the folders under `installation.schemasDir`): a 3.x file targets .NET Framework, which Linux environment-make rejects ("upgrade to schema version 4.0.0 and select .NET 8 or higher"). Re-check other keys against that version's schema after a major bump. A non-default mapping must also be compatible with `global-settings.working-mode.time-source`: the default `internal-realtime` time source rejects `external-hardware` at build time ("uses network-mapping \"external-hardware\" which is incompatible with ... time-source \"internal-realtime\""), because only time-source `external-hardware` accepts every mapping. When a network needs real hardware, set `global-settings: working-mode: {time-source: external-hardware, default-network-mapping: internal-simulator}` (`default-network-mapping` is required whenever `time-source` is set; networks that stay simulated keep it, the hardware network overrides it with its own `mapping:`). Take the allowed time-source/mapping pairs from the schema's `working-mode` settings (the `time-source`/`default-network-mapping` descriptions and examples), not from memory — e.g. `internal-scaled` accepts only `internal-simulator`. Changing the time source moves the measurement clock to the hardware (or SIL Kit), so tell the user.
   - `when:` (optional) scopes the entry to one or more `scenarios:` — the 150%-description mechanism SE uses instead of separate configs per variant.

   ```yaml
   databases:
     - name: Network1
       file-path: path/to/Network1.dbc
   can-networks:
     - name: can1
       database: Network1
       application-channel: 1
   ```

4. **Declare simulation nodes.** Add an entry under `simulation-nodes:` per node, with `file-path` to its program (`.can`/`.canencr`/`.capl`/`.cs`/`.sln`/`.slnx`, for the languages this skill set covers; `.capl` (CAPL 2) needs `venvironment.yaml` `version: 5.0.0` or later) and `network-assignments:` naming every network it participates on (more than one entry makes it a gateway, per step 2). A node takes the database node of the same name by default; `database-node: false` marks a node that does not correspond to a database ECU (e.g. a pure test-support node), and `database-node: <db>::<node>` or just `<node>` picks one explicitly when the names differ or are ambiguous across databases. This is also the SE equivalent of DE's node-layer mechanism: list one or more `.vmodule` files under that node's `modeling-libraries:` to layer them onto its program file; a `.NET DLL` is also accepted there, but only when the node's own program is CAPL (`.can`/`.canencr`).

   ```yaml
   simulation-nodes:
     - name: Gateway1
       file-path: CAPL/Gateway1.can
       network-assignments:
         - network: can1
         - network: can2
       modeling-libraries:
         - AsrNM30.vmodule
   ```

5. **Add datasources and application models, if the task needs them.** vCDL/vCODM files go under `datasources:` (see `canoe-medtech-se-vcdl-coding`'s `data-sources-and-validation.md`), Python application models under `application-models:` (see `canoe-medtech-se-python-coding`'s `simulation.md`) — both are siblings of `can-networks:`/`simulation-nodes:` in the same file, but authoring their content is out of scope for this skill (see Limitations).

6. **Configure additional elements.** Diagnostic descriptions, replay blocks, and other protocol-specific settings each have their own top-level key (`diag-descriptions:`, `can-replay-blocks:`, etc.) and `global-settings:` subsection (e.g. `global-settings.dotnet.target-version`, `global-settings.python.interpreter`) — check the schema for the exact key before adding one; do not guess it from a DE dialog-box name.

7. **Select, build and fix.** Before the first build, and again whenever the environment or scenario changes (or after reopening the project), call `Configuration_Create({environment: <env:>, testUnits: [], edition: <one of installation.editions>, scenario?})` — `Build` on a session without a configuration is rejected with `NoConfiguration`. Then `Configuration_Build({})` is the validation step — it parses every `can-networks:`/`simulation-nodes:`/`datasources:` entry as part of building the environment. If the answer's `status` is not `Ended`, poll `Job_Wait` with its `job` until it is. Then read `build.outcome`. On `BuildFailed`, open each `buildFailures[].stderrFile` (raw environment-make/compiler output naming the file and line; `message` alone is often just an exit code), fix the YAML or source file, and rebuild until `outcome: "Built"`. The Validation section of the `canoe-medtech-se-coding` agent is the canonical description of this edit → build → fix loop. There is no separate "save configuration" step: the file on disk *is* the configuration. See the `canoe-medtech-se-tests` skill for the details of `Configuration_Create` (edition, scenario, test units).

## Completion Checks
- **Networks & channels:** every intended `can-networks:`/`ethernet-networks:`/etc. entry exists with the right `database:`, and each network's `application-channel:` is distinct from every other network that must stay electrically separate; any non-default `mapping:` (e.g. `external-hardware`) is allowed by `global-settings.working-mode.time-source`.
- **Node bindings:** each `simulation-nodes:` entry points at the right `file-path` and lists every network it must be reachable from under `network-assignments:`.
- **Gateways:** a gateway node's `network-assignments:` lists all its networks in one entry — no duplicate node declared once per network.
- **Build:** a configuration was selected with `Configuration_Create`, and `Configuration_Build({})` ends with `build.outcome` `"Built"` (a `built:` token is minted for `env:`).
- **Scenario coverage:** if the topology varies by `scenarios:`, each scenario's `when:`-gated entries were checked by building with that scenario selected (`Configuration_Create`'s `scenario` argument).

## Limitations
- **No communication setup support:** this skill is not intended for authoring the content of `datasources:` (vCDL) or `application-models:` entries — only for declaring that they exist and which networks/nodes surround them. Writing their content belongs to `canoe-medtech-se-vcdl-coding` and the matching coding skill.

## Best Practices
- **Edit the whole topology change in one pass, then build once.** There is no per-operation tool call to batch — a `venvironment.yaml` edit covering several networks/nodes in one go, followed by one `Configuration_Build`, is both the fastest and the only way to see all resulting errors together.
- **Rebuild after every edit, not just at the end** — the server never detects source/YAML changes itself (see the `canoe-medtech-se-tests` skill's *Tokens and handles*); an edited-but-unbuilt topology still reports its last build as current. `Configuration_Create` does not need to run again after a YAML edit, only `Build`; call it again only when the environment/test-unit/scenario selection changes.
- **Prefer `when:`-scoped entries over duplicate files** for topology that only differs by scenario — that is what `scenarios:` and `when:` exist for, instead of maintaining parallel venvironment files.
