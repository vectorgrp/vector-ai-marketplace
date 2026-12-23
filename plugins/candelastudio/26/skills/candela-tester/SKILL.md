---
name: candela-tester
description: Answers a diagnostic tester's questions about a CANdela diagnostic description (CDD) through the CANdelaStudio MCP server, read only. Use when someone testing an ECU with CANoe, Indigo, CAPL, vTESTstudio or VDS asks about a DID, RID, routine or IO control by number, what the bytes of a response mean, a conversion, raw versus physical value, a DTC with its snapshot or freeze frame, CAN IDs and P2/S3 timings (communication parameters), which session or security level a service needs, an NRC, the names a test script needs, the variant, or what changed between two deliveries. Changing the description goes to candela-author, AUTOSAR/DEXT questions to candela-autosar, batch or CI runs to candela-server-automation.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANdela for diagnostic testers

The tester applies a diagnostic description and does not write it. They think **wire first** (SID, identifier, data bytes), call everything with a value a **parameter**, and see every value in several faces: raw bytes, physical value after the conversion, symbolic text. Answer in those words; translate to CANdela terms only to make the call. When the tester uses a word no recipe names (target group, use case, logical link, actuator test), translate it with [glossary.md](references/glossary.md) before the call: it maps the tester's words to CANdela terms and `read_cdd` handles.

This skill **reads**. When a finding shows the description is wrong or incomplete, state the finding with its evidence and hand it to the `candela-author` skill: [handover.md](references/handover.md).

The MCP server reads CDD documents. A tester who has only an ODX or PDX file needs the CDD it came from.

## Start of every recipe

1. Call `use_candela`; it holds the call grammar.
2. For an unknown file, `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` names the variants. A DID, DTC or service can differ per variant: when the tester names their ECU variant, pass it as `variantName`.

Copy the calls below as written, with `<cdd>` the tester's file. An error without a code, or an answer that ignores your filter: [Known server behavior](#known-server-behavior-26061). Read narrow: one `regex` on `Id:`, `DTC Hex:` or `Name:`, and `depths=["Data"]` only for the entity you decode.

**Open point**: when the tester's words fit more than one object, variant or interface and the description does not settle which, answer for each candidate, name what tells them apart, and ask which one they mean.

**Before you answer**, go through the recipe's "The answer contains" list item by item, and quote what the read-back returned (bytes, values, `Shared with:` lines) instead of writing "verified".

## Recipe 1: look up an identifier

Trigger: a hex number or a name with "DID", "RID", "routine", "IO control" or "service".

1. Read all three sections at once: `read_cdd fileName=<cdd> regex="Id: 0x0110\\b" entityTypes=["Dids","Iocontrols","Routines"] depths=[]`, or `regex="Name: .*Speed"`. An IO control is read with `22` too, yet it is not under DIDs, and one number can be both a DID and a routine.
2. If nothing matches, repeat with each `variantName`.

The answer contains:
- kind (DID, IO control, routine), Name, `Activated`, the variant read (`Activated: no` means the identifier exists in the description but a tester cannot request it in that variant), and which other variants have the same object (its `Shared with:` line);
- each service with its request and response bytes, such as `Read (22 F1 90) -> (62 F1 90 [DataRecord])`.

Example E1, E8 in [examples.md](references/examples.md).

## Recipe 2: decode a response

Trigger: "what do the bytes mean", "byte 3", "how is this converted", "raw", "unit".

1. `read_cdd fileName=<cdd> regex="Id: 0x010A" entityTypes=["Dids"] depths=["Data"]`; the rows under `Structure [...]` are the parameters in telegram order.
2. Read each data type they use: `read_cdd fileName=<cdd> regex="Name: Voltage \\(1 Byte\\)" entityTypes=["DataTypes"] depths=["Data"]`.
3. List the parameters with bit length, running offset after the response header, conversion (`Computation:` or `Text Mappings:`) and unit. Convert the tester's raw value if one was given.

The answer contains:
- every parameter with its position, marked as derived: the output holds no byte positions, they follow from order and bit lengths;
- each parameter's conversion and unit, and the tester's value converted if one was given.

Before stating a bit position inside a bitfield, or anything behind a variable-length parameter, read [edge-cases.md](references/edge-cases.md). Example E2, E3.

## Recipe 3: explain a DTC

Trigger: a DTC number (hex or SAE form), "snapshot", "freeze frame", "environment data", "extended data", "status bit".

1. `read_cdd fileName=<cdd> regex="DTC Hex: 0x402011" entityTypes=["Dtcs"] depths=["Data"]`, or `regex="SAE: C0020"`, `regex="Error Text: .*Pump"`. With `depths=[]` the error text is missing.
2. For status bits: `read_cdd fileName=<cdd> regex="" entityTypes=["FaultMemoryServices"] depths=["Data"]`.

The answer contains:
- error text, set and reset conditions;
- snapshot records with their snapshot DIDs, and extended data records.

Example E4.

## Recipe 4: preconditions of a service

Trigger: "which session", "security", "unlock", an NRC, "why is it rejected", "reading works but writing fails".

1. `read_cdd fileName=<cdd> regex="Id: 0x0100" entityTypes=["Routines"] depths=["Data","StateInfo","NegativeResponseCodes"]` (or `["Dids"]` for a DID). Under each service, `State Group: Session` and `State Group: SecurityAccess` list `Executable: yes/no` per state.
2. Resolve NRC names: `read_cdd fileName=<cdd> regex="Code: 0x33" entityTypes=["ProtocolServices"] depths=["Data"]`.
3. Take the session and seed/key requests from `read_cdd fileName=<cdd> regex="" entityTypes=["OtherServices"] depths=[]`.
4. For the request bytes, copy the whole telegram from the service line, every bracketed parameter included. `Start (31 01 01 00 [Control Options (Start)])` is five bytes or more: `31 01 01 00` and then the Control Options value from its data type, or the placeholder `[Control Options (Start)]` when the tester must choose it. The four header bytes alone are not a complete request.

The answer contains:
- the states in which the service runs, per state group;
- the requests that bring the ECU there (session, seed and key);
- the complete request with its parameters;
- for a DID: read and write side by side, as they have separate state matrices.

Example E5.

## Recipe 5: what changed

Trigger: two files, two variants, "new version", "since the last delivery".

1. `compare_cdd fileNameA=<old cdd> fileNameB=<new cdd>`, or on two variants of one (`entityTypeA/B="Variants"`, `qualifierA/B`). Read the count line first.
2. A conversion lives in a shared Data Type, so one change moves every DID that uses it. If one data type repeats under many DIDs, compare `entityTypeA/B="DataTypes"` with its qualifier on both sides, then find every parameter it moves: `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`, without `variantName` (E7).
3. Compare the entity the tester cares about.

The answer contains:
- the count line, and that the differences you list are all of them;
- each difference once, with its effect on bytes, physical values or script names, and the names next to it that did not change.

Example E6, E7.

## Recipe 6: CAN IDs and timings for the tester

Trigger: "which CAN ID", "P2", "S3", "timeout", "the tester does not reach the ECU", "communication parameters", "ComParams".

1. Interfaces in use: `read_cdd fileName=<cdd> regex="^  - Qualifier: |Supported: true" entityTypes=["CommunicationParameters"] depths=[] filterStrategy=SlimHierarchy limitLines=30`. In the ABS example two are `Supported: true`: CAN and DoIP. Ask which one the bench uses when the user did not say.
2. Values, in the tester's variant: `read_cdd fileName=<cdd> variantName=C_Sample regex="Qualifier: (ReqCanId|ResCanId|ReqCanIdFunc|P2Client|P2ExClient|S3Client|P2Server|P2ExServer|S3Server)$" entityTypes=["CommunicationParameters"] depths=["Data"]`. `Value:` lines come only with `depths=["Data"]`; the unit is in the Description at `depths=["Attributes"]` (`[Unit: milliseconds]`). Output in E10.
3. The tester sets the client values: P2Client, P2*Client (`P2ExClient`), S3Client. P2Server, P2*Server and S3Server are what the ECU promises.
4. Service deviations: `read_cdd fileName=<cdd> variantName=C_Sample regex="Interface: " entityTypes=["Dids","Routines","IOControls","FaultMemoryServices","OtherServices"] depths=["ComParamOverrides"]`. `No matches in: ...` means no service overrides a parameter.
5. The session states carry their own timing for the ECU software: `read_cdd fileName=<cdd> regex="P2Time|P2ExTime" entityTypes=["States"] depths=["Attributes"]` (ABS: 50 and 5000). Name it when it differs from P2Server.

The answer contains:
- the interface read and the other supported ones;
- physical request, response and functional request CAN ID with the CAN-ID type, read in the tester's variant;
- the client timings the tester sets, with unit, and the server values beside them;
- the service-override check and its result;
- what else can differ on the bench: the session timing of step 5, and the tester tool's own communication settings, which override the description's.

## Further reference

- A symptom from the bench ("shows hex", "NRC 0x7E", "not offered", "timeout", "cannot load the CDD"): [problems.md](references/problems.md).
- Positions, invalid values, snapshot display, constants, IO control masks, jobs: [edge-cases.md](references/edge-cases.md).
- Names for CAPL, VDS or vTESTstudio; tool setup data (ECU qualifier, target groups, CAN IDs, timings); variant identification: [scripts-and-setup.md](references/scripts-and-setup.md).
- Which ECU has a parameter, across many descriptions, and what `grep_cdds` finds: [edge-cases.md, section "Search many descriptions"](references/edge-cases.md#search-many-descriptions).
- All executed examples with real output: [examples.md](references/examples.md).
- Help pages for the tester's topics, opened with `read_help_doc`: [help-pages.md](references/help-pages.md).

## Known server behavior (26.0.61)

When one of these answers comes back, do the step beside it and call again once.

| You sent | The answer | Do this |
|---|---|---|
| `read_cdd` without one of `regex`, `entityTypes`, `depths`, also `overview=true` alone | `An error occurred invoking 'read_cdd'.`, no code | Add the missing ones, empty when unused: `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` |
| `read_cdd` with `referencedBy` and `variantName`, or with a non-empty `entityTypes` | `errorCode: INVALID_REQUEST` ... `cannot be combined with variantName` | `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`: it lists the referrers in every variant |
| `search_help` without `regex` | `An error occurred invoking 'search_help'.` | Pass the words as `regex`: `search_help regex="shared instance"` |
| A misspelled parameter, such as `variantname` for `variantName` | The server ignores it: the answer starts `Scope: Base Variant` instead of your variant | Compare the parameter names with the tool's schema and call again |
A later server build may accept the shorter calls; the full forms keep working.
