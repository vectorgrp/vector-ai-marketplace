---
name: canalyzer-j1939-filter-syntax
description: Syntax rules for creating Protocol Monitor filters for J1939 via CreateFilter. Use when building or validating J1939 filters (PGN, Source/Destination Address, Name as node fallback, OR/AND combinators) to avoid silent failures or wrong results.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# J1939 Filter Syntax Rules

**CRITICAL**: These rules are **MANDATORY** when creating filters via `CreateFilter`. Violating them will cause filters to fail silently or return wrong results. These filter logic is **ONLY** applicable for J1939.

`CreateFilter` returning `true` only means the query was parsed. It does not prove that the filter matches the intended objects.

## Rule 1: Only Use Values Returned by the Tools

- **ALWAYS** take every filter value from the output of `ProtocolMonitor_GetJ1939Overview` (or `ProtocolMonitor_GetInformationsOfPgn`): PGNs as shown there (e.g. `0xF004`), node names exactly as shown (e.g. `Engine`), addresses as the `SA`/`DA` numbers shown.
- **NEVER** use values from your own knowledge, such as PGN names (e.g. `EEC1`) or SPN names. The tools do not return them, and filters built from them do not match.

## Rule 2: Use the Specific Property for the Object

| Object | Property | Example |
|---|---|---|
| Parameter group | `"PGN"` | `"PGN"=0xF004` |
| Source address | `"Source Address"` | `"Source Address"=0` |
| Destination address | `"Destination Address"` | `"Destination Address"=255` |
| Node (fallback only) | `"Name"` | `"Name"="Engine"` |

- **ALWAYS** filter a PGN with `"PGN"`.
- **WRONG**: `"Name"="0xF004"` (`"Name"` does not match PGNs).
- **WRONG**: `"Node"="Engine"` or `"SA"=0` (not valid properties; `CreateFilter` returns `false`).
- Use `"Name"` only as a fallback to filter by node name when no specific property fits.

## Rule 3: Quotation Marks Around Property Names and Text Values

- **ALWAYS** use quotation marks around property names and around text values such as node names.
- **CORRECT**: `"Name"="Engine"` or `"PGN"=0xF004`
- **WRONG**: `Name=Engine` or `"Name"=Engine`

## Rule 4: Multiple Values Require OR / AND Operators (uppercase only)

- **ALWAYS** use uppercase `OR` or `AND` to combine multiple values.
- **CORRECT**: `"PGN"=0xF004 OR "PGN"=0xF003` or `"Name"="Engine" AND "PGN"=0xF004`
- **WRONG**: `"PGN"=0xF004 or "PGN"=0xF003` (lowercase is rejected)
- **WRONG**: `"PGN"="0xF004, 0xF003"` (comma-separated values don't work)

**Verify every filter against these rules before using it.**
