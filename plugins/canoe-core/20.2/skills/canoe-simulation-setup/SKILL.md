---
name: canoe-simulation-setup
description: 'Set up and maintain CANoe simulation configurations. Use when adding or wiring networks, databases, nodes, gateways, node layers, or starting validation for a CANoe config.'
argument-hint: 'What should I create or update in the CANoe simulation setup?'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Simulation Setup

Use this skill to set up or maintain CANoe simulation topology: networks, channels, databases, CAPL nodes, gateways, and node layers. Apply when adding networks, assigning channels, binding nodes to ECUs, creating gateways, deriving node layers, or validating configuration coherence.

## Procedure

1. **Assess starting point.**
   - **Existing config:** Call `CANoe_Configuration_GetMetadata` at the respective data paths to identify current networks, channels, databases, nodes, gateways, and node layers. Determine what needs to change.
   - **From scratch:** Call `CANoe_Configuration_CreateConfiguration` to create a new blank config. Inventory the given artifacts (database files, CAPL programs, node layer modules, system variable definitions). The user's requirements and database contents define the target topology.

2. **Plan topology.** Determine target networks, node-to-network assignments, cross-network gateways, and required node layers.
   - **From databases:** Use `GetClusters` on each database file to discover available clusters (networks). Use `GetDatabaseNodes` on each cluster to discover ECU names. This defines your network and node inventory.
   - **Gateways:** ECU names appearing in multiple databases/clusters are gateway candidates. Plan their primary network (create node first) and secondary networks (add via `AddNodeToNetwork` later).

3. **Create networks and assign channels.** Build new networks for each required bus type.
   - **Channels** are the physical or virtual communication links that networks use (e.g. CAN Channel 1, Ethernet Channel 2).
   - When creating a network, assign it to an appropriate channel.
   - For multi-channel setups (e.g. CAN1 + CAN2 in a gateway config), ensure each network is mapped to the correct channel number.

4. **Attach databases.** Add database files to their target networks. Use cluster information from step 2 to select the correct cluster when a database contains multiple.

5. **Create nodes.** Create CAPL nodes bound to database ECUs. Set program file paths if provided.
   - **Gateway order:** Create gateway nodes on their primary network first, then use `AddNodeToNetwork` to add them to secondary networks. You cannot add a node to a network if the node doesn't exist yet.

6. **Add node layers.** Determine required modules:
   - **From existing config:** Inspect existing nodes' node layers as patterns to determine which modules belong where.
   - **From scratch:** Call `CANoe_Application_GetNodeLayerInstallationFolders` to get root installation paths. Search these paths **recursively** for `.vmodule` files — modules may be in subdirectories, not at the root level.
   - Use `AddNodeLayerToAllNodes` for layers shared across all nodes on a network.

7. **Configure additional elements.** Set up system variables, communication parameters, or other protocol-specific settings as available and required.

8. **Validate.** Compile all program files with `CANoe_Configuration_CompileAll`. Resolve errors, if possible; confirm node layers, bindings, and gateway status. Save when complete.

## Completion Checks
- **Networks & channels:** All intended networks exist, each is assigned to the correct channel, and no channel conflicts exist between networks that should be on separate buses.
- **Program files & bindings:** Each node points to the right program file and is bound to the correct database ECU.
- **Node layers validated:** Verify all required modules are present on all nodes via `CANoe_Configuration_GetMetadata` on each node's `nodeLayers`.
- **Compilation:** All program files compile successfully with no errors or unresolved symbols.
- **Gateways & duplicates:** Shared nodes appear in multiple networks; no stale duplicate logical ECUs remain.
- **Configuration saved:** No unsaved changes remain.

## Limitations
- **No communication setup support:** This skill is not intended for configuring the communication setup, its datasources or application models.

## Best Practices
- **Batch writes with `CANoe_Configuration_BatchExecute` aggressively** — Whenever you can determine all operations upfront, group them into a single `CANoe_Configuration_BatchExecute` instead of calling `CANoe_Configuration_Execute` in a loop; individual `CANoe_Configuration_Execute` is for one-off calls or when the next operation depends on the current result.
- **Group operations by dependency** — Create all networks first, then all databases, then all nodes. Cross-cutting operations like `AddNodeLayerToAllNodes` should come last.
- **Isolate error-prone batches** — When a `CANoe_Configuration_BatchExecute` call might contain operations that error non-fatally (e.g. "already exists"), isolate those into separate batches so they don't abort the remaining operations.
