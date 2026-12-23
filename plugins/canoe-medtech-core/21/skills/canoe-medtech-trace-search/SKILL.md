---
name: canoe-medtech-trace-search
description: 'Search a CANoe MedTech Trace window by text or by a symbol value condition and report the matched event or message. Not for the course of a signal in a graphics window (value crossed, minimum/maximum, value at a given time) - use canoe-medtech-graphics-graphs-windows for that.'
argument-hint: 'What to find (e.g. "find event where EngineSpeed == 0x07FF", "search for BrakeStatus in Trace1", "Find event where EngPower exceeds 0x2200?", "find messages with Ignition == On", "find events with EngineSpeed over 3000 and EngineTemperature under 70")'
license: MIT
metadata:
  author: Vector Informatik GmbH
---
# CANoe MedTech Trace Search

Find an event in a CANoe MedTech Trace window and report it. The Trace offers several search types; pick the one
that matches what the user described.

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

## Which search to use

| The user gives you | Use | Section |
| --- | --- | --- |
| A string to look for - a message or signal name, a column value, any text visible in the Trace | **Text search** | [Text search](#text-search) |
| A symbol plus a comparison - "EngineSpeed == 0x7FF", "where does the speed exceed 3000" | **Condition search** | [Condition search](#condition-search) |
| Several such comparisons at once - "EngineSpeed over 3000 and EngineTemperature under 70" | **Condition search**, one entry per comparison | [Combining conditions](#combining-conditions) |

If the request fits both readings, prefer the condition search when a relation (`==`, `>`, "exceeds",
"above", "equals") is present, and the text search otherwise. When it is genuinely unclear, ask.

## How the configuration is reached

The CANoe MedTech configuration is one navigable tree behind a handful of meta tools - there is **no** separate tool
per function:

- `GetMetadata(path)` / `GetDetails(path)` - list a node's children / read a node.
- `GetFunctions(path)` - the functions a node offers, **with their parameter schema**.
- `Execute(path, name, params)` - invoke one of those functions.

Always take parameter names from `GetFunctions`, not from this document. Tool names carry the feature group
but no product prefix (`Configuration_Execute`, …); follow the live tool list if it differs.

## Pick the Trace window

`GetMetadata("Analysis/Windows/Trace")` lists the Trace windows. One window: use it. Several: ask the user
which one. None at all: create one with `Execute("Analysis/Windows", "AddAndOpenWindow", { … })` - the Trace
window type key comes from `GetFunctions("Analysis/Windows")`.

Run the search: it fails with *"Trace window
'<name>' is not open, therefore the search cannot run"* when the window is not on a desktop. Only then open it with
`Execute("DesktopManagement", "OpenWindow", { name: "<window name>" })` and run the search again.

Never report "no matches" for a search that returned an error - a failed search has no result at all.

The window's own node is `Analysis/Windows/Trace/<window name>` - that is where both searches live.

## Search options

Both searches take options (the text search more of them; both take direction and keep-selection).
The tool keeps no options between calls: every option the **call** leaves out goes back to its default.

So carrying the user's choices forward is **your** job. Once the user has set an option in this conversation,
keep sending it in every call that follows - even when their next request doesn't mention it - until they say
otherwise. The user should never have to repeat it. This applies to **every** option, direction included:
after "search upward for X", the next "search for Y" goes upward too.

A new conversation starts from the defaults again: send only what the user asks for in it.

## Text search

`Execute("Analysis/Windows/Trace/<window name>", "SearchText", { … })`.

Only the search text is required. Every option (direction, match case, whole word, sublines, consider marker,
keep selection) is optional and has a fixed default, the same one the Trace window itself starts with:
downward, sublines included, and off for match case, whole word, consider marker and keep selection. Pass
only what the user asked for in this conversation - see [Search options](#search-options) - and let the rest
default; do not guess values.

## Condition search

Two steps: resolve the symbol, then search.

1. **Resolve the symbol** with the Symbols tools - see the `canoe-medtech-symbol-lookup` skill for how to search symbols and
   pick between several hits. What matters here: pass the symbol's fully qualified name in the unified YAML
   notation, and its kind, through to the search **unchanged**. Never assemble a symbol name yourself and
   never read database files to construct one.
2. `Execute("Analysis/Windows/Trace/<window name>", "SearchCondition", { … })`. The comparisons go into
   `conditions`, a list with one entry per comparison, each carrying:
   - the symbol's name and kind, unchanged from step 1;
   - the relation - one of `==`, `!=`, `<`, `<=`, `>`, `>=`;
   - the value - see [Values](#values) below.

   Next to the list: `composition` when there is more than one condition - see
   [Combining conditions](#combining-conditions) - and optionally direction and keep-selection - see
   [Search options](#search-options).

A single comparison is a list of one. Resolve **every** symbol in step 1 before searching; never reuse one
symbol's name for another signal.

### Combining conditions

`composition` joins the whole list: `"and"` needs every condition to hold, `"or"` any one of them.

**Send `composition` explicitly whenever the list has more than one entry.** Its default is `"or"`.
Left out, "EngineSpeed over 3000, VehicleSpeed under 10" becomes an OR search and reports events
where only one of the two holds.

One relation applies to the entire search. There are **no parentheses and no nesting**, so AND and OR cannot
be mixed: `A AND B OR C` cannot be expressed. If the user asks for something that needs mixing, say so and
offer to split it into separate searches instead of quietly dropping half the request.

Two conditions on the same symbol are fine and are the way to express a range -
`EngineSpeed > 2900` and `EngineSpeed < 3000` with `composition: "and"`.

All conditions are evaluated on the same event. With `"and"`, every symbol must therefore be carried by the same
message. Conditions on signals from different messages can never match together, and the search reports
"no matches" even when each condition holds on its own. Check this after resolving the symbols. If the symbols
sit in different messages, tell the user before searching, and offer `"or"` or separate searches instead. With
`"or"`, different messages are fine: the matched event shows which message, and so which condition, matched.

### Values

Everything in this section applies per condition: each entry in `conditions` carries its own value and its
own `valueType`.

A value is either a number - decimal or hexadecimal, e.g. `0x07FF` - or one of the names the symbol defines
for its values, e.g. `On` or `Gear_2`.

The same number can mean two things, and `valueType` says which:

- `raw` - the value exactly as it is transmitted on the bus;
- `physical` - that value put through the signal's conversion from the database,
  `physical = raw * factor + offset`.

The two are the same number only when the factor is 1 and the offset is 0. Otherwise `raw: 160` and
`physical: 160` find different events, so getting this wrong gives a wrong answer rather than an error.

**A bare number is raw.** Decimal or hexadecimal, it makes no difference: if the user says nothing about the
domain and attaches no unit, they mean the raw value. "EngineSpeed over 750", "EngPower > 0x2200" - raw, both
of them. That is the Trace window's own default, and it is what the search does when `valueType` is left out.

Only something in the request itself moves it to physical:

| The request | Domain | Send |
| --- | --- | --- |
| A bare number, nothing said about it | raw | nothing - omit `valueType` |
| Says raw explicitly | raw | `valueType: raw` |
| Carries a unit - "above 80 km/h", "over 90 °C" | physical | `valueType: physical` |
| Says physical, converted or scaled - in whatever language | physical | `valueType: physical` |
| Is a name the symbol defines - `On`, `Off`, `Idle`, `Gear_2` | physical | nothing - omit `valueType` |

So `valueType` is worth sending in two situations: the user asked for physical values, by a unit or by the
word, or they said raw in so many words. Everywhere else, leave it out - and note that sending `raw` when
they said raw is not the same as leaving it out. It holds the search to what they asked for, so a name like
`Gear_2` given as "raw" comes back as an error instead of quietly being searched as physical.

A name is the one case where sending `raw` is actively wrong. A database signal publishes its names only in
the physical domain, so `valueType: raw` with `Gear_2` is rejected as *"not supported by the data type"*.
Left out, the search finds the name and moves to physical by itself - which is why names need nothing from
you even though they are physical.

Pass the **number alone** - `80`, not `80 km/h`. Any trailing text is rejected.

**The answer does not say which domain was used.** It does not need to - you decided it: without `valueType`
the search compares raw values, with `valueType: physical` the converted ones, and a name is resolved in the
physical domain. Nothing silently overrides that, so keep track of it yourself and say which one you used
when it matters to the result.

A value outside the signal's normal range is **not** refused. Searching recorded data is not the same as
configuring a signal - one reason to search at all is to find values that should never have been on the bus.
So "no matches" is a real answer - report it as one.

But an empty result on a **scaled signal** has a common and easily missed cause: without `valueType` the
search compared the raw value. `EngTemp > 90` on a signal with `phys = raw * 2 - 50` looks for a raw 90,
which is 130 °C - so nothing is found. When a search finds nothing and
the user's number reads like a physical one, say so and offer to search again with `valueType: physical`.
**Do not retry on your own**, and never present a physical result as the answer to a search the user asked
for in raw terms.

What is still refused is a value the signal's data type cannot hold - a fraction on an integer-coded signal,
or a number too large for its type.


## Report

Both searches run to completion and return their outcome in the same call: the matched event, or that there
was no match. There is no separate result call and no polling. The matched event is selected in the Trace
window.

## When a search fails

The searches explain themselves - read the message and act on it instead of guessing:

- *"is not open, therefore the search cannot run"* → open the window (see above) and search again;
- *"not available while measurement is running"* → ask the user to stop or pause the measurement;
- *"Could not find symbol"* → the name was not in the notation the search accepts; go back to the symbol
  search;
- *"Value '…' is not supported by the data type of symbol '…'"* → the value is not a number the type can hold,
  or not a name the symbol defines. If the message goes on with *"Use a number the type accepts, or one of the
  names the symbol defines: …"*, pick the name the user meant, or ask;
- *"has no physical representation"* → the symbol only has raw values; drop `valueType` or set it to `raw`;
- *"At least one condition is required"* → `conditions` was empty; put the comparison into the list.

An error names the condition it failed on. The whole search is refused in that case - nothing is searched
until every condition is accepted.
