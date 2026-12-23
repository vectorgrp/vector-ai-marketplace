---
name: canoe-medtech-panels
description: 'Extract information to panels within a loaded configuration and create panels, e.g. a panel for a message. Use this skill whenever the user asks something panel related.'
argument-hint: 'What panels are in this configuration?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Panels Skill

## Clarification of the panels term in CANoe MedTech

When the user asks about panels, he typically wants only information to the panels. Only return information to application panels and node and network panels if explicitly asked.

## Interpreting Panel data

Panels have a hierarchical structure: `Panels/<PanelName>/Controls/<ControlName>/BindableProperties/<BindableProperty>`. If a path from this skill is not found, read the node's metadata and use the sub-nodes it actually offers instead of concluding that the data does not exist.

### Panel references

A panel can reference other panels (e.g. a PanelControlButton opens another panel). Each panel has two properties:
- `References` (count) + `ReferencesList` — panels this panel opens/references.
- `IsReferencedBy` (count) + `IsReferencedByList` — panels that reference this panel.

To find referenced panels, use `Configuration_GetDetails("Panels/*")` and look at `References` / `IsReferencedBy` counts.

**Answering "which panels are referenced?":** List ONLY panels where `IsReferencedBy > 0`. Do NOT list panels where `References > 0` — those are REFERENCING panels, not REFERENCED panels. Example: if MainPanel has `References: 2` and NM Panel CAN1 has `IsReferencedBy: 1`, then NM Panel CAN1 is a referenced panel and MainPanel is NOT.

### Symbol bindings on controls

Symbol bindings are listed under `BindableProperties`, with one entry for every bindable property of the control, whether it is bound or not. Use `Configuration_GetDetails("Panels/<PanelName>/Controls/*/BindableProperties/*")` to get all bindings of a panel in one call. Each entry has:
- `PropertyName` — the control property (e.g. `Value`).
- `kind` — the symbol kind, using the same values as the symbol access tools.
- `symbolName` — the fully qualified symbol name (e.g. `NamespaceA::Variable.MemberPath`). Pass `kind` and `symbolName` unchanged to `SearchSymbol`, `GetSymbolValue` or `SetSymbolValue`; do not rebuild or shorten the name.
- `Message` — present instead of `symbolName` when the bound symbol is not available in the current configuration (e.g. `Attached symbol 'CruiseControl::CCTargetSpeed' is not available.`). The binding still exists; the name in the message is for display only and must not be passed to the symbol access tools.

An entry with only `PropertyName` (no `kind`, `symbolName` or `Message`) is an unbound property.

To name a symbol to bind, use `canoe-medtech-symbol-lookup`. Never invent a `symbolName`. For its type, direction or encoding, follow its hand-off.

### Presentation rules

- The `kind` field is ALWAYS returned in symbol details when a symbol is bound to a control. You do NOT need to cross-reference databases, system variables, or network definitions to determine whether a symbol is a signal or a system variable — the type is explicitly provided in the query result. Do NOT add a `Namespace` column — the concept of a namespace does not apply to all symbol types (e.g. DiagnosticParameter uses an ECU qualifier, not a namespace). Use `symbolName` to show the full qualified name.
- Report bindings whose symbol is not available (entries with `Message`) as bound but not available, never as unbound.

## Creating panels

NEVER build panels yourself (no writing of `.xvp` files). This leads to inconsistencies and incomplete panel files.

### Creating a panel for a message

There exists a dedicated function to create a panel for a message (frame, german: "Botschaft"). Use the `CreatePanelForMessage` function of the `Panels` node.

- If the user only names the message, find the other values with `canoe-medtech-symbol-lookup` using kind `frame`. If several results match, ask the user which one to use.


