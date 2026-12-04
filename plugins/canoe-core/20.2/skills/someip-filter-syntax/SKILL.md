---
name: someip-filter-syntax
description: 'Syntax rules for creating Protocol Monitor filters for SOME/IP via CreateFilter. Use when building or validating SOME/IP filters (Service/Event IDs, Consumer/Provider Nodes, OR/AND combinators) to avoid silent failures or wrong results.'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# SOME/IP Filter Syntax Rules

**CRITICAL**: These rules are **MANDATORY** when creating filters via `CreateFilter`. Violating them will cause filters to fail silently or return wrong results. These filter logic is **ONLY** applicable for SOME/IP.

## Rule 1: Quotation Marks Are MANDATORY

- **ALWAYS** use quotation marks around both property names AND values.
- **CORRECT**: `"Service"="sif_xyz"`
- **WRONG**: `Service=sif_xyz` or `Service="sif_xyz"` or `"Service"=sif_xyz`

## Rule 2: IDs Are NUMERIC — NEVER Mix Names and IDs

- **ALWAYS** treat IDs as numeric values, never as strings.
- **CORRECT**: `"Service ID"=123` or `"Event ID"=456`
- **WRONG**: `"Service"="123"`

## Rule 3: Node Property Names MUST Use Plural Form

- **ALWAYS** use `"Consumer Nodes"` or `"Provider Nodes"` (with trailing "s").
- **CORRECT**: `"Consumer Nodes"="NodeName"` or `"Provider Nodes"="NodeName"`
- **WRONG**: `"Source Node"`, `"Destination Node"`, `"Consumer Node"`, `"Provider Node"`

## Rule 4: Multiple Values Require OR / AND Operators (uppercase only)

- **ALWAYS** use uppercase `OR` or `AND` to combine multiple values.
- **CORRECT**: `"Service"="Service1" OR "Service"="Service2"`
- **WRONG**: `"Service"="Service1" and "Service"="Service2"` (lowercase does not work)
- **WRONG**: `"Service"="Service1, Service2"` (comma-separated values don't work)

## Rule 5: Prefer Simple Service-Based Filters

- Start with service-based filters. They provide the most relevant results for most tasks.
- **CORRECT**: `"Service"="sif_xyz"`
- **AVOID UNLESS NECESSARY**: Complex multi-property filters unless explicitly requested.

**Verify every filter against these rules before using it.**