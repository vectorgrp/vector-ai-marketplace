---
name: autosar-preprocessor
description: 'Processes AUTOSAR ARXML files. Use whenever ARXML files (.arxml) are to be merged, filtered or modified: extracting or removing nodes/services/PDUs/CAN frames, filtering clusters or channels, removing executables or Adaptive Platform elements, generating remaining bus simulation (RBS, also called restbus simulation), or cleaning up orphaned references.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# AUTOSAR Preprocessor

## Rules

Follow these rules strictly. Violating any rule produces incorrect output.

1. **Never open, read, or parse ARXML files manually.** Do not use file-reading tools, grep, or any other method to inspect ARXML content. Always use `get_asr_elements_for_patch` or `get_open_rbs_counterparts` to discover elements and evaluate their return values. Validation of processing results must also rely on tool output and exit codes, never on manually reading the output ARXML.
2. **Never guess element names** from file paths, directory names, or naming conventions. Always discover via tool.
3. **Resolve input scope.** Use exactly the ARXML files the user provides or references (including editor context if the user refers to the open file). If the user provides a directory, enumerate all `*.arxml` recursively with full absolute paths. Do not add files beyond what the user specifies.
4. **Always pass ALL resolved input files** to `get_asr_elements_for_patch`, `get_open_rbs_counterparts` and `generate_preprocessor_config`. Never drop files from the resolved input scope.
5. **patches.md is authoritative for patch config format, rbs-config.md for the RBS config format.** Before writing any patch config file, look up the exact YAML format in [patches.md](./patches.md). Never invent keys. Discovery output does not define the YAML structure — always translate to the documented format.
6. **Config values must be concrete.** Only use AUTOSAR ShortNames, numeric IDs, VLAN IDs or IP addresses returned by `get_asr_elements_for_patch` or `get_open_rbs_counterparts`. Never use natural language, AUTOSAR paths, or made-up values.
7. **CleanUp only when requested.** Do not add CleanUp patches by default.
8. **OEM defaults to Standard.** Only set OEM when the user explicitly specifies one.
9. **Error handling.** If `get_asr_elements_for_patch` returns empty results, or `get_open_rbs_counterparts` returns none of the services or IP addresses the task needs, report to the user and stop. If `autosar-preprocessor.exe` exits with a non-zero exit code, report the error output to the user. Do not read or inspect the output ARXML after processing — the exit code is the only signal needed to determine success or failure.
10. **RBS config only on demand.** Write an RBS config file only for the cases in "Remaining Bus Simulation (RBS)", with only the keys the task needs.

## Workflow

- **With RBS config:** `get_open_rbs_counterparts` (node splitting only) → read `rbs-config.md` → write RBS config file (or use the user's file) → `generate_preprocessor_config` with `generate_rbs: true` and `rbs_config_file` → `autosar-preprocessor.exe`
- **With patches and discovery:** `get_asr_elements_for_patch` → read `patches.md` → write patch config files → `generate_preprocessor_config` → `autosar-preprocessor.exe`
- **With patches, no discovery:** read `patches.md` → write patch config files → `generate_preprocessor_config` → `autosar-preprocessor.exe`
- **Plain merge (no patches, no discovery):** `generate_preprocessor_config` → `autosar-preprocessor.exe`
- **Pure listing:** `get_asr_elements_for_patch` only — when the user explicitly asks to list elements with no processing intent

### Step 1: Discover Elements (when needed)

Call `get_asr_elements_for_patch` to find concrete ShortNames or IDs.

- **Required** for Extract, Filter, and RemoveExecutable patches.
- **Skip** for plain merges, CleanUp, RemoveAdaptiveElements, and default RBS generation.
- If multiple element types are needed, call once per element type before proceeding to Step 2.

Call `get_open_rbs_counterparts` only to split the RBS onto several simulation nodes. It reads the unpatched input — only assign counterparts that remain after the patches.

**Exception — pure listing:** If the user only wants to list elements, return results and stop.

### Step 2: Generate Config (mandatory — never skip)

**2a. Write patch config files** (required when the task involves patches):

- **Read [patches.md](./patches.md) using a file-reading tool before writing any patch config file.** Do not rely on memory or training data for YAML format or patch names. This call is mandatory whenever patches are involved — never skip it.
- Copy keys, nesting, and value structure exactly as documented in patches.md.
- Never write discovery output strings directly as values in a patch config file. Discovery strings may be compound values that must be decomposed into separate YAML fields. Always check patches.md for the required value format.
- Each list entry in a patch config may need to be a scalar string or a YAML mapping depending on the patch type. Patches.md defines which.
- Write one file per patch to disk.
- RBS config file (rule 10): read [rbs-config.md](./rbs-config.md) first, pass the file as `rbs_config_file`, never in `custom_patches`.

**2b. Call `generate_preprocessor_config`** MCP tool. Required for every task, even plain merges. Never skip or replace with a manual config file.

### Step 3: Execute

Run `autosar-preprocessor.exe` via the `AutosarPreprocessor_InstallDir` environment variable. Never hardcode the path. Never search for the executable. If the variable is not set, stop and report.

Run the call in PowerShell (PowerShell tool, or `pwsh -Command` from another shell) — the example is PowerShell syntax:

```powershell
& "$env:AutosarPreprocessor_InstallDir\autosar-preprocessor.exe" --config-file <generated_config_file>
```

## User Intent → Patch / RBS Mapping

| User intent | Patch | Discovery `element_type` |
|---|---|---|
| Keep nodes | `ExtractNode` | `nodes` |
| Remove nodes | `ExtractNode` (inverse) | `nodes` |
| Keep services | `ExtractService` | `services` or `service-ids` |
| Remove services | `ExtractService` (inverse) | `services` or `service-ids` |
| Keep PDUs | `ExtractPdu` | `pdus` or `header-ids` |
| Remove PDUs | `ExtractPdu` (inverse) | `pdus` or `header-ids` |
| Keep CAN frames | `ExtractCanFrame` | `can-frames` |
| Remove CAN frames | `ExtractCanFrame` (inverse) | `can-frames` |
| Filter clusters | `FilterCluster` | `clusters` |
| Filter channels | `FilterChannel` | `channels` |
| Remove executables | `RemoveExecutable` | `executables` |
| Remove Adaptive Platform | `RemoveAdaptiveElements` | — |
| Clean up orphaned elements | `CleanUp` | — |
| Reduce file size | `CleanUp` | — |
| RBS generation | *(default)* | — |
| RBS on several simulation nodes | `rbs_config_file` | `get_open_rbs_counterparts` |
| RBS parameters, existing RBS config file | `rbs_config_file` | — |

Extract vs Remove semantics, config requirements, and YAML formats: [patches.md](./patches.md)

## Remaining Bus Simulation (RBS)

`generate_rbs` (default true) generates the counterparts of the real nodes on one simulation node, `VectorSimulationNode` — no config file needed:

- **Service-based:** a consumer for every provided service without consumer, a provider for every required service without provider.
- **Signal-based** (Classic): a counterpart socket for every unbound IP address.

An RBS config file is only needed for several simulation nodes, fixed IP/port/VLAN of a counterpart, MTU, multicast or SD timings: format in [rbs-config.md](./rbs-config.md). A user's file is passed as is. `rbs_config_file` requires `generate_rbs: true` set explicitly.

## Examples

**Pure listing (no processing):** `get_asr_elements_for_patch` with `element_type: can-frames` → return results. Stop — do not call `generate_preprocessor_config`.

**Merge (no patches, no discovery):** `generate_preprocessor_config` with `input_group`, `output_file` → Step 3.

**Keep elements (Extract):** Discover `nodes` in parallel with reading patches.md → write patch config file with `nodes: [ECU1, ECU2]` (format from patches.md) → `generate_preprocessor_config` with patch `ExtractNode` and `configuration_file_path` pointing to the file → Step 3.

**Remove elements (inverse Extract):** There is no RemoveNode/RemoveService/RemovePdu/RemoveCanFrame patch. Discover all elements in parallel with reading patches.md → subtract unwanted → write patch config with the remaining KEEP list → use the corresponding Extract patch. Same pattern for nodes, services, PDUs, and CAN frames.

**RBS on several simulation nodes:** `get_open_rbs_counterparts` in parallel with reading rbs-config.md → assign the returned services and IP addresses to the nodes the user named → write the RBS config file → `generate_preprocessor_config` with `generate_rbs: true` and `rbs_config_file` → Step 3.

**Combined patches:** Different element types require separate discovery calls and separate patch config files. Discover all element types in parallel with reading patches.md. Call `generate_preprocessor_config` once with all patches. Patches without config (e.g. CleanUp) use `configuration_file_path: ""`.