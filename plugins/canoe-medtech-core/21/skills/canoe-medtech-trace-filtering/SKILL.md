---
name: canoe-medtech-trace-filtering
description: 'Skill for configuring the filters of Trace windows in CANoe MedTech through the CANoe MedTech MCP Server. Always read this skill before editing filters. Do not mistake with Protocol Monitor, which offers high level overview of communication for specific protocols.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Trace Filtering

In CANoe MedTech, a Trace is connected to a bus network in the Measurement Setup. It captures all traffic on that bus. The user can then display the traffic from this trace node in a Trace Window. The Trace Window has powerful filtering capabilities that you can control through the CANoe MedTech MCP Server, you cannot read the events in the trace through the MCP Server.

The user can have multiple Trace Windows. Always find them first via the Configuration tree with the `Configuration_GetMetadata("Analysis/Windows/Trace")` call. Then you can get the details of a trace window with `Configuration_GetDetails("Analysis/Windows/Trace/<TraceWindow>")` to get the specifics, such as the filters. If no Trace windows exist, inform the user and tell them to create one first.

To set or show markers in a Trace window, use the `canoe-medtech-analysis-window-marker` skill.

The data flows like this:
```
Event source -> Measurement Setup Filters -> Predefined Filter -> Analysis Filter -> Trace window
```

If active Measurement Setup Filters were found in the `Configuration_GetDetails` call, those filters can't be edited through the MCP interface. Always say in your response: There are filters in the Measurement Setup that sit upstream and may suppress events before they reach the Trace window.

There are two stages of filtering in the Trace Window: The **predefined filters** and the **analysis filters**. To edit the filters, call `Configuration_GetFunctions("Analysis/Windows/Trace/<TraceWindow>")` to get the available functions and their parameters. Execute the Functions through the `Configuration_Execute(...)` call.

## Predefined Filters

Always use predefined filters when possible. These are built-in depending on the configuration. You get the available predefined filters and their current state with the `Configuration_GetDetails("Analysis/Windows/Trace/<TraceWindow>")` call. They are organized in a tree structure with categories and subcategories. Each filter has three states:
- `captureAndShow`: Show matched events and capture them
- `captureOnly`: Record matched events but hide them in the Trace window
- `off`: Ignore matched events completely (not captured, not shown)

A parent's state overrides all children. A child at `captureAndShow` with a parent at `captureOnly` is silently suppressed. Ensure the entire parent chain up to the root is `captureAndShow`.


Identify the relevant predefined filter category by the **type of event**, not by name similarity to the target entity. A category whose name resembles the target signal/message/variable is irrelevant unless its event type matches. Never match a bus-event-type category to a system-variable predefined-condition.
Each symbol maps to a specific predefined filter category by its `symbolKind` (as returned by `Symbols_SearchSymbol`). Examples:
  - `frame`, `signal` or `pdu` -> bus-type category matching the network (e.g. `CAN events` or `LIN events`) + its `Frames` child.
  - `sysvar` -> `System variables` category; `diag-*` -> `Diagnostics` category.
  - Other condition types or symbol kinds -> the matching top-level category from the predefined filter list.

You can change the state with the `SetPredefinedFilters` function, which takes a list of filters to change their state. Each filter has a name, a parentName that should be set if it is a child filter, and the desired state. The MCP Server only allows setting state to `captureAndShow` and `captureOnly`, the `off` state is not settable (use `captureOnly` for hiding events).

## Analysis Filters

When no predefined filter is available, you can use analysis filters to create custom filtering logic. These filters are grouped in filter groups, which can be active or inactive. The available filter groups are returned by the `Configuration_GetDetails("Analysis/Windows/Trace/<TraceWindow>")` call.

Active filter groups are combined with **OR** so that events are kept that match any active filter group. If no filter group is active, all events are kept. Filter groups consist of a list of filters which are combined through **AND**, so events must pass all filters in the group. Filters have one of two types:
- `stop`: Block events that match any of the filter's conditions.
- `pass`: Only keep events that match at least one of the filter's conditions.

This means an empty active stop filter passes everything and an empty active pass filter blocks everything. Filters can also be active or inactive.

Each filter consists of conditions. There are multiple condition types, which define their own parameters.

Functions to edit Analysis Filters:
- `SetAnalysisFilterGroupsActiveState`: Activate or deactivate existing filter groups.
- `AddAnalysisFilterGroup`: Add a new filter group with the specified filters.
- `RemoveAnalysisFilterGroup`: Remove an existing filter group (only those created via MCP).

Before adding new analysis filter groups, get details for the filter conditions through these functions:
1. `GetAvailableAnalysisFilterConditionTypes`: Which types are available (no parameters)
2. `GetAnalysisFilterConditionTypeParameters`: Get the required and optional parameters for a specific condition type

Condition types define their own parameters which are used for filtering, always check the details for the specific condition type. They can additionally support a `valueFilter` with value-based conditions, when `supportsValueFilter` is true. The value filter is a boolean composition `and` or `or` of conditions with a value and a relation (e.g. `equals`, `is greater than`, `Interval`, etc.) and an upperValue for the `Interval` relation. The upperValue is required and must be numeric for `Interval`.

Messages/frames, PDUs, signals, system variables, diagnostic objects etc. are all filtered with the `symbol` condition type. Find its `SymbolName` and `symbolKind` with the `canoe-medtech-symbol-lookup` skill and pass them unchanged (always the concrete kind of the search result, never `*`). Namespaces (e.g. `sysvar-namespace`) and nodes cannot be used as filter conditions, use the contained symbols instead. Only use a `valueFilter` for symbols whose events carry a value (signals, system variables); for other symbols (e.g. frames) the server returns an error.

The values that you want to filter usually come from the network description. Use `Configuration_GetMetadata("Simulation/Networks")` and `Configuration_GetDetails` on databases. Read files on the disk if necessary.

An example for the parameters when adding a filter group is available at `add_filter_group.json` (symbol names are illustrative, always use the names that `canoe-medtech-symbol-lookup` returns).

Structure the group to match intent: put independent events that should each pass (OR) as multiple conditions in one filter; put requirements that must all hold (AND) as multiple filters in one group.

Always check for existing analysis filter groups that may fit the purpose already and activate those if it makes sense. Filter groups created via MCP are marked with the "createdViaMCP" property set to "true". If there is an existing filter group fit for your purpose, remove and then add one with that name again instead of creating an additional one. You can only call `RemoveAnalysisFilterGroup` for filter groups that were created through the MCP interface.

## Tips

First establish the user's goal, then classify existing active groups as conflicts against it:
 - **Show only X**: any group that passes events beyond X is a conflict.
 - **Add visibility for X**: existing groups are generally not conflicts.
 - **Block X**: any group that passes X is a conflict (OR logic defeats the block).

Be careful about the combination of filters:
 - Filter Groups are ORed, so one active filter group that passes everything will make everything pass.
 - A group that passes nothing is **never** a conflict, as the groups are ORed and you do not need to deactivate it.

Call `Configuration_GetDetails` after a change to confirm the new state.

Before executing any changes, reflect on the active filters and the user's intent. Explain the currently active measurement, predefined and analysis filters and how they interact to produce the current Trace window content. Then explain how your proposed changes will affect the filtering and the resulting Trace content.

Suggested Format for outputting filter state:
- **Predefined Filters**: table `Category` | `State` — top-level categories + children differing from parent.
- **Analysis Filter Groups**: table `Name` | `Active` | `Type` | `Conditions`.


For SOME/IP-filters, ask the user if he wants to have both SOME/IP-Service-Discovery and normal SOME/IP filters for each service. He might not care about the Service Discovery messages for example.
