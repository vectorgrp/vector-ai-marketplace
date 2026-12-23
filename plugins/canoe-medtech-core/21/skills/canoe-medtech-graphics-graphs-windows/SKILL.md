---
name: canoe-medtech-graphics-graphs-windows
description: 'Configure CANoe MedTech Graphics (old) and Graphs – YT (new) windows - add or hide signals, common axes, YT/XY and display modes - and evaluate the signal course shown in them: when a value is reached or crossed, minimum/maximum, value at a given time. Use when the user wants to plot or visually track signals, or asks about a signal''s course in the last measurement. For an event, message or text in the Trace, use canoe-medtech-trace-search.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Graphic / Graph Window Configuration

CANoe MedTech has two window families for plotting symbols: the old **Graphics** window and the new **Graphs – YT** window. Both are configured the same way structurally (find the node, read its details, call its functions), but they differ in capability and in the shape of their item tree, and several functions carry **the same name on both windows but take different parameters**. Read the whole skill before making changes — picking the wrong window or the wrong function name is hard to notice from the tool output alone.

## Terminology

- **Signal**: any symbol that can be plotted — bus signal, system variable, distributed-object member, diagnostic parameter, etc. Used generically in this skill and in the tool descriptions.
- **YT vs. XY**: YT plots signals against time (the default). XY plots signals against one designated symbol used as the X-axis instead of time. The **old** window can freely switch between the two at any time via `SetGraphicsMode` (API values of `graphicMode`: `"time"` for YT, `"xy"` for XY; existing symbols are kept, nothing needs to be re-added). The **new** window has no XY mode at all, so it is always YT there — there's nothing to switch, and no in-place conversion between windows either (see [migration](#offering-a-migration-from-the-old-to-the-new-window)).
- **Joint vs. separate Y-axis display**: In "joint" ("all") mode, every signal's curve is drawn in one shared graph, each with its own Y-axis, all Y-axes shown side by side. In "separate" mode, each signal (or each segment, in the new window) gets its own graph, stacked above one another.
- **Common axis (group)**: Symbols can be collected into a named group with a shared Y-axis (`isCommonAxis`), so the group renders one axis (named after the group) instead of one axis per member.
- **Segment** (new window only): A container that holds symbols/groups and is rendered as one graph. Multiple segments are stacked above each other. Putting several signals in the *same* segment shows them together in one graph; splitting them across segments produces the stacked "separate" look — segments are therefore the new window's mechanism for mixing joint and separate views in one window.

## Ambiguous naming: "graphics window" / "Grafikfenster"

Users commonly say "graphics window", "graph window", or German "Grafikfenster"/"Graphenfenster" without meaning the **old** window specifically — colloquially this phrasing covers both window types. Do not treat this wording as a request for the old window. Instead:

- Treat an unqualified request to "plot"/"graph"/"show over time" as a generic YT request and run the normal [decision procedure](#decision-procedure-which-window-to-use--create) below — which defaults to the new **Graphs – YT** window, gently steering the user there.
- Only route to the old **Graphics** window when the request is unambiguous about it: XY is needed, an existing old window already contains requested signals (see the decision procedure), or the user explicitly names the old window (e.g. "the Graphics window", "use the old graphic window").
- If the user explicitly asks to keep using, extend, or create an old-style **Graphics** window, honor that — the old window remains fully supported and must not be refused or discouraged beyond the one-line migration hint described further below.

## The two windows at a glance

| Aspect | Old **Graphics** window | New **Graphs – YT** window |
|---|---|---|
| MCP node key / `windowType` for `AddAndOpenWindow` | `Graphics` | `Graphs – YT` (en dash, see the [decision procedure](#decision-procedure-which-window-to-use--create)) |
| YT | yes | yes |
| XY | yes | **no** |
| Joint / separate display | `SetYAxisViewMode` (`all`/`separate`, plus `single`, which a newly created window starts in but is irrelevant over MCP since nothing is "selected" — set `all` or `separate` explicitly) | via segment layout (see above) |
| Grouping onto a common axis | `CreateGroup` | `CreateGroup` (different parameter shape — same function *name*, not interchangeable payloads; check `GetFunctions`) |
| Moving symbols between groups | `MoveSymbols` (bulk) | `MoveSymbols` (bulk) |
| Per-item show/hide (legend checkbox) | `SetItemsActiveState` (targets symbols/groups, bulk) | `SetItemsActiveState` (targets symbols/groups/**segments**, bulk) |
| Markers | yes, see `canoe-medtech-analysis-window-marker` skill | yes, see `canoe-medtech-analysis-window-marker` skill |
| Searching the course for a value condition | `SearchCondition` (one symbol; offsets are ignored) | `SearchCondition` (several symbols by name part or exact name in double quotes, optionally restricted to a segment/group; returns all symbols matching at the found time; time and value include the X/Y offsets as displayed) — different relations and parameters, check `GetFunctions`. Both start at the measurement cursor (set it with `SetWindowSynchronizationTime`) and move it to the match (`SetWindowSynchronizationTime` is on `Analysis/Windows` and needs window synchronization, see [Searching](#searching-the-course-of-signals-searchcondition)) |
| Reading values at a time | `GetSymbolValuesAtTime` (symbols by `SymbolName`/`groupName`; offsets are ignored) | `GetSymbolValuesAtTime` (symbols by `segmentName`/`groupName`/`symbolName`; time and value include the X/Y offsets as displayed, returned as `xOffset`/`yOffset`; also returns the initial value if the window shows it). Both: outside a running measurement only, last sample at or before the time (sample-and-hold, see `valueTimeInSeconds`), value as displayed (`valueType` raw/physical), all symbols if `symbols` is empty; a match time of `SearchCondition` can be passed directly |
| X/Y offsets of a symbol | not available | `xOffset`/`yOffset` in `GetDetails`, only if not 0 |

## Decision procedure: which window to use / create

Per the current implementation state, follow this order:

1. **XY requested?** → always use the old **Graphics** window (the new window has no XY mode).
2. **YT requested?** → default to the new **Graphs – YT** window.
3. Before creating any new window, check whether a suitable one already exists:
   - Enumerate existing windows of the required variant (YT → both window types can hold YT content, but prefer the new type when it needs to be freshly created; XY → old window only) using `Configuration_GetStructure` to find the type node keys under `Analysis/Windows`, then `GetMetadata` to list instances, then `GetDetails("Analysis/Windows/<Type>/<Name>")` for each candidate's content.
   - A window is a plausible match when it has the same variant (YT/XY) **and** already contains some of the signals the user wants to see — use judgement for "some" (e.g. significant overlap). An empty window only counts if it is of the type the request defaults to: a new Graphs – YT window for YT, an old Graphics window for XY. An empty old window is never a match for YT.
   - If one or more candidates match, **ask the user** whether to reuse/extend one of them or create a new window anyway. If several candidates qualify, present them structured (name, variant, contained signals) so the user can pick.
   - Only create a new window (`AddAndOpenWindow` on `Analysis/Windows`) when no candidate exists or the user explicitly wants a new one. Take the `windowType` value **verbatim** from the allowed values in `GetFunctions("Analysis/Windows")`: `Graphics` for the old window, `Graphs – YT` for the new one — with an en dash (–); a plain hyphen does not match.
4. Never delete or silently empty an existing window as a side effect. If a requested removal would leave a window with no signals, ask first whether it should stay open empty or be deleted (`DeleteWindow`, only possible outside a running measurement).

## Reading a window's content

Use `Configuration_GetFunctions("Analysis/Windows/<Type>/<Name>")` to discover the exact functions/parameters, and `Configuration_GetDetails(...)` for the current content. Shapes returned by `GetDetails`:

**Old Graphics window**
- `graphicMode`: `"time"` or `"xy"`; when `"xy"`, `xSymbol` names the symbol used as the X-axis.
- `yAxisView`: `"all"`, `"separate"`, or `"single"`.
- `items`: a flat list mixing bare symbols (`type: "symbol"`, `name`, `active`, `isXSymbol` if it's the X-axis) and groups (`type: "group"`, `name`, `active`, `isCommonAxis`, nested `items`).

**New Graphs – YT window**
- `segments`: list of `{type: "segment", name, active, items}`. Each segment's `items` mixes bare symbols and groups (`type: "group"`, `name`, `active`, `isCommonAxis`, nested symbol `items`), same shape as the old window's groups.

## Functions reference

Exact parameter names, types, and per-parameter descriptions are always available live via `Configuration_GetFunctions("Analysis/Windows/<Type>/<Name>")` on the concrete window instance — treat that as the source of truth for the call shape instead of hardcoding it here. This section only captures behavior that isn't obvious from a single function's own description.

**Both windows**
- `SetItemsActiveState` — cannot target the whole window itself this way; use the generic `SetActive` for that. See [active-state cascading](#active-state-cascading-setitemsactivestate) below for how (de)activating a group/segment affects its children.
- `CreateAndShowMarker` / `ShowMarker` — see the `canoe-medtech-analysis-window-marker` skill.
- The same function name can still take a different shape on each window (e.g. `CreateGroup` additionally needs a `targetSegmentName` on the new window, while only the old window takes a `sourceGroupName` per symbol) — always check `GetFunctions` on the concrete window rather than assuming a shape carries over from the other window type.

**Old Graphics window only**
- `SetGraphicsMode` — the symbol used as the X-axis (for `"xy"` mode) must already be present in the window; add it with `AddSymbols` first if needed.

**New Graphs – YT window only**
- `CreateSegment` — adds a new, initially empty segment/graph; add symbols into it with `AddSymbols` (`targetSegmentName`) or move existing ones there with `MoveSymbols`.
- `SetItemsActiveState` can additionally target whole **segments** (leave `groupName`/`symbolName` empty), unlike the old window.
- The **measurement range display** (UI only, no MCP function) shows the value curve of the entire measurement, but only after the measurement — point the user to it when they want to see the whole course at a glance.

### Active-state cascading (`SetItemsActiveState`)

The two windows propagate a group/segment-level `active` change to their children differently, and this is **not** uniform even within the new window:

- **Old window, groups**: setting a group's `active` does **not** touch its members' own `active` flags — `GetDetails` still reports each symbol's previous individual state after the group was (de)activated. The symbols are nonetheless not shown while the parent group is inactive, purely because the group itself is inactive (visibility is the AND of all ancestors' `active` and the item's own `active`).
- **New window, groups**: setting a group's `active` **does** cascade — all member symbols are set to the same `active` value as a side effect (both when activating and when deactivating). Because of this cascade, a group can never end up in a genuine "mixed" state through `SetItemsActiveState` alone — but if a caller later flips an individual symbol's `active` directly, the group ends up with mixed children. The group's own `active` flag (as returned by `GetDetails`) is `true` only while **all** its members are active: deactivating one member makes the group report `false`, reactivating all members makes it report `true` again. There is no separate "mixed" state exposed by `GetDetails`, and a group reporting `false` does not mean its members are hidden — look at the individual symbols' own `active` values if you need the true per-symbol visibility.
- **New window, segments**: behave like groups in the **old** window, i.e. **no cascade** — (de)activating a segment leaves its groups'/symbols' own `active` values untouched in `GetDetails`, even though they are effectively hidden while the segment is inactive.

Practical consequence: after deactivating a group/segment, do not assume its children's `active` values in a subsequent `GetDetails` reflect what's visible on screen — check the closest ancestor's `active` too. And when asked to "activate this group/segment and its members", remember only the new window's **groups** do that automatically; for old-window groups and new-window segments, activate the children explicitly as well if the user wants their individual state changed too (not just visibility restored).

### Side effects not reported by the functions

- **Old window**: a group with fewer than 2 members dissolves (after `MoveSymbols`, `RemoveItems`, or `CreateGroup` taking members from another group); if the group was inactive, its last member becomes visible again. `SetGraphicsMode("xy")` moves the X symbol to the top and out of its group; while in XY mode, the X symbol cannot be removed, moved or grouped — switch back to `time` mode first.
- **New window**: a group without members is deleted; removing the last segment creates a new, empty "Segment 1".
- **Both**: frames and struct system variables are expanded into their signals/members; members that cannot be plotted are added inactive. A symbol added after a measurement gets no values from that measurement — it shows values (and can be searched/read) only from the next measurement on.

Check `GetDetails` afterwards and mention such changes to the user when they matter.

## Use-case procedures

### Configure a YT display
1. Resolve/create the target window per the decision procedure above (prefer the new Graphs – YT window).
2. Resolve each requested signal via the `Symbols_SearchSymbol` tool (see the `canoe-medtech-symbol-lookup` skill) to get its canonical `symbolName` + `symbolKind`.
3. `AddSymbols` with those signals — on the new window with a `targetSegmentName` from `GetDetails` (a new window has "Segment 1").
4. Apply the requested display mode:
   - Old window: `SetYAxisViewMode("separate")` for stacked graphs, `"all"` for joint.
   - New window: put signals that should share one graph into the same segment (default segment, or `CreateSegment` + `AddSymbols`/`MoveSymbols`); put signals that should be stacked into separate segments.
5. If the user wants shared axes for some signals, group them (`CreateGroup`, same name on both windows but different parameters) with `isCommonAxis: true`.

### Configure an XY display
1. Always use the old Graphics window (create via `AddAndOpenWindow` with window type `Graphics` if none suitable exists).
2. Resolve and `AddSymbols` all needed signals, including the one meant to be the X-axis.
3. Call `SetGraphicsMode("xy", SymbolName=<X signal>, groupName=<required if the X signal is in a group>)`.

### Show/hide or remove signals
- To toggle visibility (checkbox) without removing: use `SetItemsActiveState` on either window; pass one entry per item to change, each with its own `active` value, to flip several items in one call.
- Always use the symbol and group names as returned by `GetDetails` rather than relying on any previous assumptions about their names or structure. **Always** pass the group (and, in the new window, the segment) a symbol is located in, as returned by `GetDetails` — otherwise the symbol is not found. For a symbol that is not in a group, leave `groupName` empty.
- If not instructed otherwise, prefer hiding signals over removing them, as this preserves the user's configuration and allows for easy reactivation later.
- To remove on explicit user request: `RemoveItems`. If this would leave the window with zero signals, ask first whether the empty window should stay or be deleted.
- Removing a group or segment removes all signals nested under it — mention this before doing it if it's not obvious from the user's request.

### Configure a common axis
1. Ensure all intended members are already added (`AddSymbols`).
2. Old window: `CreateGroup(groupName, isCommonAxis: true, symbols)`.
3. New window: `CreateGroup(groupName, targetSegmentName, isCommonAxis: true, symbols)` — `CreateGroup` does not move symbols: all of them must already be direct children of `targetSegmentName` (not in a group), so move them there with `MoveSymbols` first if needed.

## Trace or graphics window?

Questions about recorded values ("when does X exceed 3000?", "find X == 5") can be answered in the Trace (`canoe-medtech-trace-search`, result: an event) or in a Graphics/Graphs window (`canoe-medtech-graphics-graphs-windows`, result: a time in the signal course). Decide in this order:

| Request | Window |
| --- | --- |
| The user names it ("in the Trace", "in the graph", "the curve") | as named |
| Value at a given time ("what was X at 34.5 s?") | graphics window only — if the symbol is in none, offer to add it (values only after the next measurement) |
| Crossing a value (`crossesUp`/`crossesDown`), minimum, maximum | graphics window only — same as above |
| Text, a message or frame, "which event" | Trace |
| Several conditions that must hold on the same event (and/or) | Trace |
| The symbol is in no graphics window (check `GetDetails`) | Trace |
| Still unclear | ask once: "In the Trace (events) or in the graphics window (signal course)?" and keep the answer for follow-up questions |

If the other window fits, switch to its skill.

## Searching the course of signals (`SearchCondition`)

Answers questions like "when does EngineSpeed exceed 3000?" from the data shown in the window. Both windows offer `SearchCondition`, but with different relations and parameters — check `GetFunctions`.

- **Start and continuation**: the search starts at the measurement cursor and moves it to the match; call again for the next match. To start from a given time, set the cursor with `SetWindowSynchronizationTime` on `Analysis/Windows` — this needs window synchronization: check `Window Synchronization` in `GetDetails("Analysis/Windows")` and, if it is `disabled`, ask the user before enabling it with `SetWindowSynchronization` (it affects all analysis windows). `wrapped: true` means the search continued at the other end of the data — once it passes the original start time again, there is no further match.
- **Old window**: one symbol (name/group from `GetDetails`), `time` graphics mode only, offsets are ignored.
- **New window**: `symbolName` matches like the UI search — part of the `GetDetails` name, or the exact name in double quotes — optionally restricted by `segmentName`/`groupName`. Time and value include the X/Y offsets as displayed (non-zero ones returned as `xOffset`/`yOffset`). `matches` lists every symbol matching at the found time — report all of them, the next search starts after this time.
- **Timeout (new window, 60 s)**: with one symbol, continue from the returned time via `SetWindowSynchronizationTime`. With several symbols no time is returned: search them one by one from the same start time (reset the cursor before each call) and take the first match in search direction — matches with `wrapped: true` come after all others.

## Reading values at a time (`GetSymbolValuesAtTime`)

Answers questions like "what was EngineSpeed at 34.5 s?" from the last measurement (outside a running measurement only — ask the user to stop it, never stop it yourself).

- **No window named**: find the windows offering the function via `Search` (searchMode `Functions`, regexPattern `^GetSymbolValuesAtTime$`), pick one whose `GetDetails` contains the symbol and name the window used. If none contains it, offer to add it — values are available only after the next measurement.
- **Status**: `beforeFirstSample` (no value yet at that time), `noData` (no values at all), `inactive` (offer `SetItemsActiveState`, don't activate unasked).
- **Answer**: value with unit or symbolic text; mention `valueTimeInSeconds` if it differs noticeably from the requested time.

## Offering a migration from the old to the new window

Because XY has no equivalent on the new window, only offer this for **YT** old-window content — never for XY windows, and never insist if the user declines once.

Mention the possibility briefly (one line) when it's relevant, e.g. the user is about to extend an old YT window further. Do not bring it up repeatedly in the same conversation.

If the user agrees to migrate:
1. `AddAndOpenWindow` with the new window's type to create the target window (ask for/derive a name).
2. Read the source old window's `items` via `GetDetails` and collect the contained symbol names. Also note the window's `yAxisView`, each item's `active` state and its group membership (including `isCommonAxis`), so they can be restored in steps 4 and 5.
3. Resolve **every** symbol's current `symbolKind` through the `Symbols_SearchSymbol` tool (see the `canoe-medtech-symbol-lookup` skill) — never reuse a kind guessed from the old window's plain name. Search for the end of the name (e.g. `EngineState::OnOff`), as the full name of a bus signal is not found.
4. `AddSymbols` all of them with the `symbolName` and `symbolKind` returned by the lookup in step 3 (not the `GetDetails` names, which can differ for bus signals). If the old window's `yAxisView` was `separate`, put each top-level item (symbol or group) into its own segment (`CreateSegment`, then `AddSymbols` with `targetSegmentName`); otherwise put all of them into one segment. Symbols the lookup cannot resolve are reported to the user, not dropped silently.
5. Restore the state noted in step 2: recreate groups with `CreateGroup` (with `targetSegmentName`; the members must already be direct children of that segment) and set previously hidden items inactive with `SetItemsActiveState` (passing the segment and group they sit in). Check the result with `GetDetails` and tell the user about anything that could not be carried over (e.g. unresolved symbols).
6. Leave the old window untouched unless the user explicitly asks to delete it.

## Common mistakes to avoid

- Inventing `symbolKind` instead of resolving it via the `Symbols_SearchSymbol` tool — `AddSymbols` will fail to find the symbol.
- Using names from previous assumptions rather than the ones returned by `GetDetails` — always rely on the names as returned by `GetDetails` for both symbols and groups.
- Assuming deactivating a group/segment also updates its children's own `active` flag in `GetDetails` — it only does so for **groups in the new window**; old-window groups and new-window segments leave children's `active` unchanged (they're just hidden by the inactive ancestor). Don't rely on a child's `active` value alone to judge visibility — check ancestors too.
- Assuming `CreateGroup` takes the same parameters on both windows — the new window's version additionally requires `targetSegmentName`, and only the old window's version takes a `sourceGroupName` per symbol.
- Forgetting that removing a group/segment removes its members — confirm with the user first when this isn't the explicit intent.
- Creating a new window without first checking for a matching existing one — always check, and ask before reusing/modifying a found candidate.
