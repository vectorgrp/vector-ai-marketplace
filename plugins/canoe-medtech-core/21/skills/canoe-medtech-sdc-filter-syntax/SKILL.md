---
name: canoe-medtech-sdc-filter-syntax
description: Syntax rules for creating Protocol Monitor filters for SDC via CreateFilter. Use when building or validating SDC filters (Name of providers/consumers, Operation Handle, SDC Service ID, OR/AND combinators) to avoid silent failures or wrong results.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# SDC Filter Syntax Rules

**CRITICAL**: These rules are **MANDATORY** when creating filters via `CreateFilter`. Violating them will cause filters to fail silently or return wrong results. These filter logic is **ONLY** applicable for SDC.

`CreateFilter` returning `true` only means the query was parsed. It does not prove that the filter matches the intended objects; an empty Protocol Monitor view is the typical silent failure.

## Rule 1: Only Use Values Returned by the Tools

- **ALWAYS** take every filter value exactly as shown in the output of `ProtocolMonitor_GetSdcInformation` or `ProtocolMonitor_GetSdcErrors`.
- For `"Name"`, use the text after the object label in the tree, e.g. after `Provider:`, `Consumer:` or `Discovery Proxy:`.
- Providers are named by their EPR address (`urn:uuid:...`), **not** by their `Distributed Object` or `Friendly Name`.
- **NEVER** use names from your own knowledge or guessed from the user's wording.

## Rule 2: Use a Supported Property

| Object | Property | Example |
|---|---|---|
| Provider | `"Name"` | `"Name"="urn:uuid:8b1e4c2a-6f3d-4e19-9a7c-2d5b8e0f1a31"` |
| Consumer / Discovery Proxy | `"Name"` | `"Name"="ICU::CentralStation"` |
| Operation | `"Operation Handle"` | `"Operation Handle"="op.set_rate"` |
| Service | `"SDC Service ID"` | `"SDC Service ID"="HighPriorityServices"` |

- **WRONG**: `"Name"="ICU::Bed1PumpA"` for a provider (Distributed Object name; the view stays empty).
- **WRONG**: `"Provider"="..."`, `"Consumer"="..."` or other object types as property (accepted, but the view stays empty).
- **WRONG**: `"Friendly Name"="..."` (not a valid property; `CreateFilter` returns `false`).
- **WRONG**: `"Subscription Status"="Expired"` (accepted, but the view stays empty). Filtering by status is not supported; use `ProtocolMonitor_GetSdcInformation` to find such subscriptions instead.

## Rule 3: Quotation Marks Are MANDATORY

- **ALWAYS** use quotation marks around both property names AND values.
- **CORRECT**: `"Name"="ICU::CentralStation"`
- **WRONG**: `Name=ICU::CentralStation` or `Name="ICU::CentralStation"` or `"Name"=ICU::CentralStation`

## Rule 4: Multiple Values Require OR / AND Operators (uppercase only)

- **ALWAYS** use uppercase `OR` or `AND` to combine multiple values.
- **CORRECT**: `"Operation Handle"="op.set_rate" OR "Operation Handle"="op.set_mode"`
- **WRONG**: `"Operation Handle"="op.set_rate" or "Operation Handle"="op.set_mode"` (lowercase does not work)
- **WRONG**: `"Operation Handle"="op.set_rate, op.set_mode"` (comma-separated values don't work)

**Verify every filter against these rules before using it.**
