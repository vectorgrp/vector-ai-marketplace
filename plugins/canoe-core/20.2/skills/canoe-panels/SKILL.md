---
name: canoe-panels
description: 'Extract information to panels within a loaded configuration. Use this skill whenever the user asks something panel related.'
argument-hint: 'What panels are in this configuration?'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Panels Skill

## Clarification of the panels term in CANoe

When the user asks about panels, he typically wants only information to the panels. Only return information to application panels and node and network panels if explicitly asked.

### Interpreting Panel data

Panels have a hierarchical structure: `Panels/<PanelName>/Controls/<ControlName>/Symbols/<SymbolName>`.

**Panel references:** A panel can reference other panels (e.g. a PanelControlButton opens another panel). Each panel has two properties:
- `References` (count) + `ReferencesList` — panels this panel opens/references.
- `IsReferencedBy` (count) + `IsReferencedByList` — panels that reference this panel.

To find referenced panels, use `CANoe_Configuration_GetDetails("Panels/*")` and look at `References` / `IsReferencedBy` counts.

**Terminology:** A "referenced panel" is a panel that is **referenced by** another panel (i.e. `IsReferencedBy > 0`). The panel that **does the referencing** (has `References > 0`) is the "referencing panel", NOT the "referenced panel". For example, if MainPanel references NM Panel CAN1, then NM Panel CAN1 is the referenced panel and MainPanel is the referencing panel.

**Answering "which panels are referenced?":** List ONLY panels where `IsReferencedBy > 0`. Do NOT list panels where `References > 0` — those are referencing panels, not referenced panels. Example: if MainPanel has `References: 2` and NM Panel CAN1 has `IsReferencedBy: 1`, then NM Panel CAN1 is a referenced panel and MainPanel is NOT.

**Symbol bindings on controls:** Each control can have symbol bindings under `Symbols`. Use `CANoe_Configuration_GetDetails("Panels/<PanelName>/Controls/*/Symbols/*")` to get all symbols with their types in one call. Each symbol has:
- `SymbolType` — the kind of symbol (e.g. `Signal`, `SysVar`, `SysVarMember`, `EnvVar`, `DistributedObject`, `FunctionBusPort`, `DiagnosticParameter`).
- `name` — the short symbol name (e.g. `CarSpeedEuropean`, `Variable.MemberPath`).
- `LongName` — the fully qualified name. For system variables this includes the namespace (e.g. `CruiseControl::CCTargetSpeed`). For signals it includes the network and message (e.g. `ComfortBus::Message.Signal`). For diagnostic parameters it uses `::` between qualifiers and `/` within the parameter path (e.g. `WorstCaseEcu::Base_Variant::WorstCaseDID_Read::RDBI_PR::WorstCaseDID/WorstCaseDIDData/ParameterName`) — note: the first qualifier is the ECU name, not a namespace.
- `BoundProperty` — which control property is bound (e.g. `Value`).

## Presentation rules

- The `SymbolType` field is ALWAYS returned in symbol details. You do NOT need to cross-reference databases, system variables, or network definitions to determine whether a symbol is a signal or a system variable — the type is explicitly provided in the query result. Do NOT add a `Namespace` column — the concept of a namespace does not apply to all symbol types (e.g. DiagnosticParameter uses an ECU qualifier, not a namespace). Use `LongName` to show the full qualified name.
