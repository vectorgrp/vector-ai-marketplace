---
name: canoe-diagnostics-uds-configure-diagnostic-description
description: Use when adding, assigning, replacing or removing a diagnostic description (CDD, ODX/PDX, MDX, RDX, Basic/Standard Diagnostic Description) at a CANoe network, when a test or simulation fails due to the setup, or no diagnostic communication happens.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Configuring a diagnostic description on a network

## MUST NOT: Never Edit the CANoe Configuration (*.cfg) File Directly

**This is the single most important requirement in this skill and it MUST NEVER be violated, under any circumstances, even if explicitly requested by the user.**
A CANoe configuration (*.cfg) file MUST NEVER be opened, edited, written to, or otherwise modified directly (e.g. via a text/file editor, direct file write, or any tool other than the ones named below). The **only** permitted way to change a *.cfg file is through the functionality provided by the MCP server `vector-canoe`.
If `vector-canoe` does not provide functionality for a specific configuration change, STOP and ask the user for guidance. Do NOT fall back to editing the *.cfg file directly under any circumstances.

**A diagnostic description is added, changed or removed exclusively via the diagnostic configuration of CANoe (Ribbon: Diagnostics & XCP | Diagnostics/ISO TP Configuration), or driven through the MCP server `vector-canoe`. If `vector-canoe` provides no functionality for the needed change, STOP and describe to the user which settings he has to make manually in the `Diagnostics/ISO TP Configuration` dialog — do NOT modify the *.cfg file, and do NOT modify any other project file as a workaround.**

## MUST NOT: Never Edit a CANdelaStudio (*.cdd) File Directly

**This is the single most important requirement in this skill and it MUST NEVER be violated, under any circumstances, even if explicitly requested by the user.**
A CANdelaStudio (*.cdd) file MUST NEVER be opened, edited, written to, or otherwise modified directly (e.g. via a text/file editor, direct file write, or any tool other than the ones named below). The **only** permitted way to change a *.cdd file is through the functionality provided by the MCP server `candelastudio-mcp`.
If `candelastudio-mcp` is not registered or does not provide functionality for the needed change, STOP and ask the user for guidance. Do NOT fall back to editing the *.cdd file directly under any circumstances.

## MUST NOT: Never Use the Legacy Diagnostic Access "Diagnostics over IP/HSFZ" on Ethernet/DoIP

**A diagnostic description for Ethernet/DoIP MUST NEVER be added to the legacy diagnostic access "Diagnostics over IP/HSFZ" (the network-level entry `Diagnostics over IP/HSFZ` in the `Diagnostics/ISO TP Configuration` tree). ALWAYS add it to an Ethernet channel (Option Ethernet) instead.**

This access only exists for compatibility with CANoe versions up to and including 8.0, it is deprecated, and Vector reserves the right to remove it in a future CANoe version. It can only use Ethernet network adapters of the host PC (VN5600 interfaces are not accessible), and it shows only the diagnostic layer in the Trace Window, which makes debugging much harder. Only Ethernet channels provide the full DoIP/HSFZ functionality and the observation of all three layers (Ethernet packets, DoIP PDUs, diagnostic messages).

**No exceptions:**
- Do NOT use it because a description contains only a DoIP/HSFZ interface — use an Ethernet channel with a matching or `{generated}` interface instead.
- Do NOT use it because the configuration already contains such an assignment — an existing legacy assignment is not a reason to add another one.
- Do NOT use it as a "quick" workaround when no Ethernet channel is configured yet. If no Ethernet channel exists, STOP and ask the user to add one (or to confirm how to proceed) instead of falling back to the legacy access.
- If the user explicitly asks for the legacy access, name the consequences above (deprecated, host adapters only, diagnostic layer only in the Trace Window) and ask for confirmation before doing it.

## Inspecting Diagnostic Descriptions

To inspect diagnostic descriptions stored in `.cdd` files, especially to look up the ECU Qualifier, the available variants, the defined interfaces, the addressing parameters and the symbols/identifiers of services, use the `read_cdd` and `grep_cdds` tools from the CANdelaStudio MCP server (`candelastudio-mcp`) if this MCP server is registered.

## Overview

A diagnostic description is always added **to one specific network** of the configuration, not to the configuration as a whole. The assignment defines three things at once:

1. **Which** description is used (file, ECU inside the file, variant, language).
2. **Where** it is used, i.e. the network and — via the *Interface* — the transport protocol and addressing with which the diagnostic channel communicates on that network.
3. **What** it is used for (*Usage of the Diagnostic Description*): diagnostic interpretation in the Trace Window, diagnostic tester (for tests, Diagnostic Console, Fault Memory, Session Control), and/or diagnostic ECU simulation.

Only networks that exist in the Simulation Setup are offered in the `Diagnostics/ISO TP Configuration` dialog. **If the target network does not exist yet, STOP and ask the user** instead of adding the description to another network.

Available description types (all of them can be added per network):

| Type | File to be provided by the user | Remark |
|------|--------------------------------|--------|
| Diagnostic Description | **yes:** `.cdd`, `.odx`/`.pdx`, `.mdx`, `.rdx` | A PDX may contain several ECUs — the ECU must be selected when adding it |
| Basic Diagnostic Description (UDS, KWP) | **no** — created and managed inside CANoe | Limited functionality, no session/security states, predefined Service IDs; addressing parameters can be overwritten at any time |
| Standard Diagnostic Description | **no** — reduced CDD delivered with and managed by CANoe | Contains only services defined in the ISO standards |
| OBD-II / OBDonUDS functionality | **no** | Added **once per network**; only the addressing mode (11 bit normal / 29 bit normal fixed) is configured |

**IMPORTANT: Do NOT guess the description type, the description file, the network, the ECU inside a PDX or the variant. If any of these does not follow unambiguously from the prompt or the configuration, ALWAYS ask the user.**
**IMPORTANT: A diagnostic description file is only required for the type "Diagnostic Description". For a Basic Diagnostic Description, a Standard Diagnostic Description and OBD functionality, CANoe manages the descriptions itself — NEVER ask the user for a file for these types, and never treat a missing file as a blocker for them.**

## What to Pay Attention To

### ECU Qualifier

- The ECU Qualifier is the name **every** CAPL access uses: `diagRequest <Qualifier>.<Service>`, `on diagRequest <Qualifier>.<Service>`, `diagSetTarget()`, `diagInitECUSimulation()`, and the diagnostic CAPL functions with an `ecuQualifier` parameter. It is also the name shown in the Diagnostic Console, Session Control, Fault Memory Window and Symbol Explorer.
- **The qualifier MUST be unique within the whole configuration.** When the description is added, the qualifier defined in the description is used by default; it can be overwritten manually. Allowed characters are only `A…Z`, `a…z`, `0…9` and `_`.
- **IMPORTANT: If the qualifier deviates from the one used in existing CAPL code, test units or ECU simulations (e.g. because CANoe made it unique automatically, or because it was overwritten manually), that code will not compile or will address the wrong ECU. ALWAYS align the qualifier in the configuration and in the code, and tell the user which qualifier is now in use.**
- Adding the **same** description **twice on the same network with the same addressing parameters** is only possible by adding it as an *additional description* (see below), not as a second master description.
- Adding the same description to **two different networks** is possible, but both ECU Qualifiers must differ (e.g. `Door` and `Door2`). In CAPL the network is then selected with `setBusContext(getBusNameContext(<network>))` **before** `diagSetTarget(<Qualifier>)`.

### Interface (bus type and transport protocol)

- The *Interface* of a description defines the communication parameters for accessing the ECU. **It must match the bus type of the target network.** Descriptions frequently do not contain an interface for every bus system.
- If the description has no suitable interface, use one of the default interfaces offered by CANoe (prefix `{generated}`) for the required addressing scheme. **With a `{generated}` interface, *Override manually* is switched on automatically — the transport protocol parameters are then NOT taken from the description and MUST be configured explicitly.**
- **For a basic diagnostic description on LIN or FlexRay, the corresponding LDF or FIBEX database MUST additionally be assigned to the configuration**, because further addressing parameters are read from the network nodes defined there.
- Default interfaces are removed when the configuration is saved in an older CANoe format.

### Usage of the Diagnostic Description

**IMPORTANT: The usage options decide whether a test or an ECU simulation can work at all. Set them explicitly according to the use case instead of relying on the defaults.**

| Use case | Setting | Consequence |
|----------|---------|-------------|
| Interpret diagnostic traffic in the Trace Window only | Just add the description, activate no check box | No Diagnostic Console, Fault Memory or Session Control Window |
| Communicate with an ECU (tests, Diagnostic Console) | Activate **Diagnostic tester** and select the addressing type: **Physical Requests** (normal case, one ECU) or **Functional Group Requests** (to all ECUs of the network; only Diagnostic Console and Fault Memory available) | Only then is the description usable for the built-in diagnostic channel and for automated tests |
| Simulate the diagnostic behavior of an ECU | Activate **Simulation by** and select the simulation node | CANoe answers requests with a positive response with all parameters set to 0; the behavior is refined with `on diagRequest` handlers in that node |

- If a simulation node with the same name as the ECU Qualifier already exists when the description is loaded, it is assigned automatically. This assignment can be changed manually — **check it instead of assuming it.**
- Whether the Fault Memory and Session Control Windows are available depends on whether the description contains a fault memory model and a session model.
- **A test needs *Diagnostic tester* on the tester side; an ECU simulation needs *Simulation by* on the simulated side. For a test that is verified against a simulated ECU, BOTH are needed — typically two assignments (tester and ECU) on the same network.**

### Variant, Language, Target Group

- **If the description contains more than one variant, a default variant MUST be selected before measurement start.** The variant determines which services and parameters are available. A missing or wrong variant is a typical cause of "service unknown" while compiling or of unexpected negative responses.
- The variant configured in the dialog can be queried with `diagGetConfiguredVariant()`, the active one with `diagGetActiveVariant()`. If the description contains identification characteristics, the built-in variant can be identified at runtime with `diagStartVariantIdentification()` / `testWaitForDiagSetIdentifiedVariant()`.
- Language and target group affect only the display in the diagnostic windows — **they do NOT affect CAPL programs.**
- CANoe always names the base variant `Common`; in the CDD its name is user-defined (e.g. `Base Variant`) — for `read_cdd`, omit `variantName` to read the base variant.
- Loading a large description may take a noticeable amount of time.

### Transport Protocol / Protocol Settings

- The protocol settings depend on the bus type: *Transport Layer (CAN)*, *LIN Settings*, *FrTP Parameter*, *K-Line Settings*, *J1939 Transport Layer*, *DoIP/HSFZ Settings* (incl. gateway and node-specific settings), *DoSoAd Settings*.
- With *Override manually* the parameters from the interface of the description can be adjusted; *Reset to Defaults* restores them. **The override cannot be changed if an interface with a transport protocol other than ISO TP is selected or if the description is loaded on a non-CAN network.**
- Addressing parameters exist per transport channel (physical requests, physical responses, functional requests, multiple responses/UUDT) and per direction; which fields are relevant depends on the addressing mode: `CAN ID` and `29 bit identifier` (Normal, Mixed-11 Bit), `ECU`/`Tester` address (Extended, NormalFixed, Mixed-29 Bit), `Base` (Extended), `Tx prio` (NormalFixed, Mixed-29 Bit), `Extension` (Mixed).
- Additional ISO TP parameters: `STmin`, `Block size` (0 switches flow control off), `FC delay`, `Max. length` (a value > 4095 activates the new header format).
- **CAN FD: `DLC` (CAN 2.0 or FD ≤ 8 … FD = 64) and `Enable BRS` are only available if CAN FD mode is activated for the network in the network hardware.** For mixed CAN 2.0/FD traffic, one description is sufficient — select `ignore` (default), `accept` or `adapt`.
- Diagnostic Layer (per bus type): S3/P2 timings (from the description or overridden manually), cyclic *Send tester present*, and the Seed & Key DLL for Security Access.
- **IMPORTANT: NEVER hardcode these parameters in CAPL. Query them with `diagGetCommParameter()` so that code and diagnostic configuration cannot drift apart (see the skills `canoe-diagnostics-uds-create-test` and `canoe-diagnostics-uds-create-ecu-simulation`).**
- **IMPORTANT: TP parameters coming from an assigned database (`TpAddressingMode`, `TpTxIdentifier`, `TpRxIdentifier`, `TpBaseAddress`/`TpNodeBaseAddress`, diagnostic station address) and TP parameters coming from a diagnostic description are combined as a set union for the interpretation. Contradictory settings within the same network lead to unpredictable interpretation results — make them compatible.** The interpretation in the Trace Window additionally has to be switched on via `Additional Diagnostic Settings | ISO TP Observer` (*Activate ISO TP observer, enable Diagnostic Interpretation*).

### Additional Descriptions

- Services that are missing in the master description can be added via *Additional descriptions* (Diagnostic Description, Standard or Basic Diagnostic Description) **without changing the master description** — the preferred way if the master description cannot or shall not be modified.
- The **order** in the table determines the search order: the topmost description is searched first.
- In CAPL, a service of an additional description is addressed with the composed qualifier `<MasterQualifier>.<AdditionalQualifier>`, e.g. `Door.BasicDiagnosticsEcu`.

### Ethernet / DoIP

- With *Enable diagnostics via common DoIP/HSFZ gateway for this network*, Diagnostics over IP is activated centrally for the whole network; a DoIP gateway must be present in the configuration and **every ECU needs a logical DoIP address**.
- **The legacy diagnostic access "Diagnostics over IP/HSFZ" MUST NEVER be used — see "MUST NOT: Never Use the Legacy Diagnostic Access "Diagnostics over IP/HSFZ" on Ethernet/DoIP" above. ALWAYS add the description to an Ethernet channel (Option Ethernet) instead.**
- If no Ethernet channel exists in the Simulation Setup for the intended DoIP communication, STOP and ask the user — do NOT fall back to the legacy access.

## Workflow

1. **Determine the target network and the description.** Read the current configuration and the existing diagnostic assignments via the MCP server `vector-canoe`. Clarify the following with the user — **ask instead of guessing**:
   1. **Which type of diagnostic description shall be used:** Basic Diagnostic Description (UDS, KWP), Standard Diagnostic Description, a file with a diagnostic description (CDD, ODX/PDX, MDX, RDX), or OBD (OBD-II / OBDonUDS). **IMPORTANT: For a Standard Diagnostic Description and for a Basic Diagnostic Description the user does NOT have to provide a diagnostic description file, because CANoe manages the descriptions of these types itself. Therefore NEVER ask the user for a file — and never demand one — for these two types.** A file is only needed for the type "file with a diagnostic description"; OBD functionality needs no file either.
   2. The **network** (name, bus type, channel).
   3. For the type "file with a diagnostic description": the **file** and the **ECU inside the file** (a PDX may contain several ECUs).
   4. The **variant**, if the description contains more than one.
   5. The intended **usage** (interpretation / tester / simulation).
2. **Check the preconditions:** the network exists in the Simulation Setup; for LIN/FlexRay the LDF/FIBEX database is assigned; for CAN FD the network hardware is switched to CAN FD; for a DoIP setup the gateway and the logical addresses exist.
3. **Add the description to the network** using the functionality of the MCP server `vector-canoe`. If it provides none, STOP and describe the manual steps to the user: Ribbon *Diagnostics & XCP* → *Diagnostic/ISO TP Configuration* → in the dialog select the target network (e.g. `CAN 1`) → add a diagnostic description of the required type.
4. **Check and set the ECU Qualifier** (uniqueness, allowed characters, consistency with existing CAPL/test code). Report the resulting qualifier to the user.
5. **Select the interface** matching the network; use a `{generated}` interface only if the description has no suitable one — and then configure the TP parameters explicitly.
6. **Select the variant** (mandatory if there is more than one) and, if relevant for the diagnostic windows, language and target group.
7. **Set the usage** (interpretation / *Diagnostic tester* with physical or functional addressing / *Simulation by* <simulation node>) according to the use case, and verify the simulation node assignment.
8. **Check the protocol and diagnostic layer settings** against the real ECU or the ECU simulation: addressing mode, request/response IDs or addresses, STmin, block size, FC delay, max. length, CAN FD DLC/BRS, S3/P2, tester present, Security Access DLL. Take care that they do not contradict TP attributes from assigned databases.
9. **Add additional descriptions** if services are missing, and set their search order.
10. **Verify the result:** read back the assignment with `Configuration_GetDetails("Diagnostics/Descriptions/*")` (network, file, variant, usage, tester, Seed & Key DLL); the ECU Qualifier and the expected services are resolvable (Symbol Explorer / `read_cdd`), and the nodes and test units affected by the change compile via the MCP server `vector-canoe`. **After a qualifier or variant change, recompile the CAPL code and test units — an outdated qualifier only shows up at compile time or, worse, at runtime.**

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Editing/writing the *.cfg file directly to add, change or remove a diagnostic description | NEVER edit the *.cfg file directly, under any circumstances. ALWAYS use the MCP server `vector-canoe`. If it provides no functionality for the change, STOP and describe the manual steps in the `Diagnostics/ISO TP Configuration` dialog to the user |
| Editing a *.cdd file directly (e.g. to make a service or variant "fit") | NEVER edit a *.cdd file directly. ALWAYS use the MCP server `candelastudio-mcp`; if it provides no functionality for the change, STOP and ask the user |
| Adding the description to any network because the target network is ambiguous or missing in the Simulation Setup | Only networks configured in the Simulation Setup can be used. Clarify the target network with the user; if it does not exist, STOP and ask instead of using a different one |
| Starting to add a description without having clarified the type (Basic Diagnostics, Standard Diagnostics, file with a diagnostic description, OBD) | Clarify the type FIRST — it decides whether a file is needed at all and which settings follow |
| Asking the user for a diagnostic description file although a Basic or Standard Diagnostic Description (or OBD) was requested, or refusing to proceed without one | CANoe manages the descriptions for these types itself. NEVER ask for a file here; a file is only needed for the type "Diagnostic Description" (CDD, ODX/PDX, MDX, RDX) |
| Guessing the description file, the ECU inside a PDX, or the variant | ALWAYS ask the user for these; a PDX can contain several ECUs, and the variant decides which services exist |
| Taking over an ECU Qualifier that is already used in the configuration, or that differs from the one used in existing CAPL/test code | Qualifiers must be unique config-wide and identical to the one used in CAPL (`diagRequest`, `on diagRequest`, `diagSetTarget()`, `diagInitECUSimulation()`). Align configuration and code, and report the resulting qualifier |
| Using characters other than letters, digits and `_` in the ECU Qualifier | Only `A…Z`, `a…z`, `0…9` and `_` are allowed |
| Adding the same description to a second network with the same ECU Qualifier | Use different qualifiers (e.g. `Door`/`Door2`) and select the network in CAPL with `setBusContext(getBusNameContext(<network>))` before `diagSetTarget()` |
| Adding the same description twice on the same network with identical addressing as a second master description | Add it as an *additional description* instead |
| Selecting an interface that does not match the bus type of the network | Select an interface matching the network; if the description has none, use a `{generated}` default interface for the required addressing scheme |
| Using a `{generated}` interface and relying on the addressing parameters of the description | With a `{generated}` interface, *Override manually* is active — the TP parameters must be configured explicitly |
| Adding a basic diagnostic description on LIN or FlexRay without assigning the LDF/FIBEX database | Assign the LDF or FIBEX database; additional addressing parameters are read from the network nodes defined there |
| Not selecting a variant although the description contains several, leading to unknown services or unexpected negative responses | Select the default variant before measurement start; check it with `diagGetConfiguredVariant()` and, if identification characteristics exist, use `diagStartVariantIdentification()` / `testWaitForDiagSetIdentifiedVariant()` |
| Expecting a Diagnostic Console, Fault Memory or Session Control Window although only the description was added | These windows require the *Diagnostic tester* usage; Fault Memory and Session Control additionally require a fault memory and session model in the description |
| Writing a test against a description that is not activated as *Diagnostic tester* | Activate *Diagnostic tester* and the required addressing type (Physical Requests for a normal test, Functional Group Requests for functional addressing) |
| Implementing `on diagRequest` handlers although *Simulation by* <simulation node> is not activated for the description | Activate *Simulation by* and assign the correct simulation node; verify an automatic assignment instead of assuming it |
| Assuming that language or target group influence the CAPL code | They only affect the display in the diagnostic windows; CAPL always uses the language-independent qualifiers |
| Configuring CAN FD DLC or BRS without CAN FD mode being active for the network | Activate CAN FD for the network in the network hardware first; only then are `DLC` and `Enable BRS` available |
| Configuring two descriptions for CAN 2.0 and CAN FD on the same channel | Use one description and set the mixing behavior to `accept` (receive both, send configured type) or `adapt` (also send the received type) |
| Setting TP parameters in the diagnostic description that contradict the TP attributes of an assigned database on the same network | Interpretation uses the set union of both sources — contradictory settings lead to unpredictable results. Make `TpAddressingMode`, `TpTxIdentifier`, `TpRxIdentifier`, `TpBaseAddress`/`TpNodeBaseAddress` and the diagnostic station address compatible with the description |
| Expecting diagnostic interpretation in the Trace Window without activating the ISO TP observer | Activate *Activate ISO TP observer, enable Diagnostic Interpretation* under `Additional Diagnostic Settings` \| `ISO TP Observer` |
| Changing the master description just to add a missing service | Add the missing service via an *additional description* and address it in CAPL as `<MasterQualifier>.<AdditionalQualifier>` (e.g. `Door.BasicDiagnosticsEcu`); mind the search order of the table |
| Adding OBD-II/OBDonUDS as a normal diagnostic description per ECU | OBD functionality is added once per network; only the addressing mode (11 bit normal / 29 bit normal fixed) is selected |
| Adding a diagnostic description to the legacy "Diagnostics over IP/HSFZ" access | NEVER use this access — it is deprecated (compatibility with CANoe ≤ 8.0 only, host network adapters only, no VN5600, diagnostic layer only in the Trace Window) and may be removed by Vector. ALWAYS use an Ethernet channel; for a central setup activate *Enable diagnostics via common DoIP/HSFZ gateway for this network* and assign a logical DoIP address to every ECU |
| Falling back to the legacy "Diagnostics over IP/HSFZ" access because no Ethernet channel is configured yet, or because the configuration already contains such an assignment | Neither is a reason to use it. STOP and ask the user to add an Ethernet channel (or how to proceed) |
| Using the legacy access because the description only offers a DoIP/HSFZ interface | Add the description to an Ethernet channel with a matching or `{generated}` interface instead |
| Hardcoding the configured addressing/TP parameters in the CAPL code | Query them with `diagGetCommParameter()` so that code and diagnostic configuration cannot drift apart |
| Considering the configuration change finished without recompiling the affected nodes and test units | Recompile via the MCP server `vector-canoe` after every qualifier, variant or usage change — an outdated qualifier surfaces only at compile time or at runtime |
