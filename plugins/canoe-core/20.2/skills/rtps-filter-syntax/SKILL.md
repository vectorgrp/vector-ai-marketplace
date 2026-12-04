---
name: rtps-filter-syntax
description: Syntax rules for creating Protocol Monitor filters for RTPS via CreateFilter. Use when building or validating RTPS filters (Name/Participant/Topic properties, OR/AND combinators) to avoid silent failures or wrong results.
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# RTPS Filter Syntax Rules

**CRITICAL**: These rules are **MANDATORY** when creating filters via `CreateFilter`. Violating them will cause filters to fail silently or return wrong results. These filter logic is **ONLY** applicable for RTPS.

## Rule 1: Quotation Marks Are MANDATORY

- **ALWAYS** use quotation marks around both property names AND values.
- **CORRECT**: `"Name"="TopicName"`
- **WRONG**: `Name=TopicName` or `Name="TopicName"` or `"Name"=TopicName`

## Rule 2: Use `"Name"` as the Property, Not the RTPS Object Type (Topic, Participant, etc.)

- **ALWAYS** use the property name to create a filter for a RTPS object.
- **CORRECT**: `"Name"="TopicName"` or `"Name"="ParticipantName"`
- **WRONG**: `"Topic"="TopicName"` or `"Participant"="ParticipantName"`

## Rule 3: Multiple Values Require OR / AND Operators (uppercase only)

- **ALWAYS** use uppercase `OR` or `AND` to combine multiple values.
- **CORRECT**: `"Name"="TopicName1" OR "Name"="TopicName2"`
- **WRONG**: `"Name"="TopicName1" and "Name"="TopicName2"` (lowercase does not work)
- **WRONG**: `"Name"="TopicName1, TopicName2"` (comma-separated values don't work)

**Verify every filter against these rules before using it.**