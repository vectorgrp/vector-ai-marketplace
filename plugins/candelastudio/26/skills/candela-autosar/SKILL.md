---
name: candela-autosar
description: AUTOSAR view of a CANdela document (CDD) for the embedded developer. Use when the user asks about the DEXT (AUTOSAR Diagnostic Extract) export or import, SWC sync from ARXML or a SYS-EX, Dcm, Dem or FiM elements and ECUC parameters (DcmDspData, DiagnosticDataIdentifier, SwcServiceDependency, SHORT-NAME), the AUTOSAR Attributes that drive code generation, AUTOSAR version or platform (Classic, Adaptive). Writes Attribute values only; structural CDD changes go to candela-author, scheduled or pipeline runs to candela-server-automation, test-side questions to candela-tester, SOVD content to candela-sovd.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANdela for the AUTOSAR embedded developer

The user integrates Dcm, Dem and FiM and the application SWCs of one ECU. They start from the artefact that is wrong (a DEXT element, a Configurator message, a missing port mapping) and want the CDD object or Attribute that causes it. Translate their AUTOSAR and ECUC terms with [glossary.md](references/glossary.md) before every read.

Three facts frame every answer:

- A DEXT is one contribution set for **one Variant**, built from three feeds: Attributes, native CANdela properties (Events, debounce, operation cycles), and heuristics for undefined values. Only Qualifiers travel; the CANdela Name is not exported.
- Export and SWC sync find an Attribute by its **Qualifier**, case sensitive. Read the Qualifier from the document every time; spellings differ between documents.
- `read_cdd` shows the Attribute's Name and effective value, with no mark for default or override. The Name can differ from the Qualifier: `Service Relevant for Autosar` is the Name of `ServiceRelevantForAutosar` in the shipped `Door.cdd`; `DefaultAttributeDefinitions` lists each Qualifier with its Name.

**Write permission: Attribute values only**, through `Attributes:` entries in `write_cdd`. For any other change (add a DID, change a data type, activate a service, rename a Qualifier) name the finding and the exact change, and hand over to `candela-author`.

Every MCP recipe starts with `use_candela`. Copy the calls below as written, with `<cdd>` the user's document. An error without a code, or an answer that ignores your filter: [Known server behavior](#known-server-behavior-26061). Read narrow: one entity type and a `regex` on the Qualifier or Attribute you need.

**Open point**: the exported Variant, an object or a value that the request does not name and the document does not settle. Read every candidate, state what you found for each, write nothing for that point, and end the answer with one precise question per open point.

**Before you answer**, go through the recipe's "The answer contains" list item by item, and quote what the read-back returned (bytes, values, `Shared with:` lines) instead of writing "verified".

## Recipe 1: Is this CDD ready for AUTOSAR?

Trigger: "can I export a DEXT from this", "which AUTOSAR version".

1. `use_candela`, then `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]`.
2. Read the ECU Attributes "AUTOSAR Type" and "AUTOSAR Version":
   `read_cdd {"fileName":"<cdd>","regex":"AUTOSAR (Type|Version)","entityTypes":["Metadata"],"depths":["Data","Attributes"],"filterStrategy":"SlimHierarchy","limitLines":40}`
   ```
       Attributes: 
         - Name: AUTOSAR Type
           Value: Classic
         - Name: AUTOSAR Version
           Value: 21-11
   ```
   `Metadata` needs depth `Data` too; with `Attributes` alone the answer is `Not read because a depth was not requested`. An empty version means the newest version the installed export knows.
3. List the AUTOSAR definitions: `DefaultAttributeDefinitions` with regex `Category Qualifier: Autosar$` and again with `Category Qualifier: DEXT$` (see [examples.md](references/examples.md) 3). Raise `limitLines` until nothing is cut.
4. Compare the Qualifiers against [dext-attributes.md](references/dext-attributes.md).

The answer contains:
- platform (AUTOSAR Type) and version, with the Variant read;
- every Attribute definition the user's task needs that the document lacks.

## Recipe 2: Why is this element missing or wrong in the DEXT?

Trigger: an AUTOSAR or ECUC name plus "missing", "wrong", "not generated".

1. `use_candela`. When the user quotes a symptom ("X is missing in the DEXT", a Configurator message), look it up first in the table "Problems as the developer phrases them" of [problems.md](references/problems.md); a matching row names the cause and the object to read.
2. Translate the element to one CANdela object.
3. Read that one object with its Attributes, for example `read_cdd fileName=<cdd> regex="ASR|Autosar|Instance Type|RequirementsId" entityTypes=["Dids"] depths=["Data","Attributes"]` (output in [examples.md](references/examples.md) 2). To find which Attribute drives the element, and at which object, use [dext-attributes.md](references/dext-attributes.md).
4. When no row of problems.md matched, check in this order: the Variant that was exported, activation of the service, "Service Relevant for Autosar", the `ASR_*` reference Attributes.
5. `search_help` with the DEXT element name; read the hit with `read_help_doc`.

The answer contains:
- the one CANdela object or Attribute that causes it, by Qualifier, and the Variant exported;
- the change that fixes it, and who makes it (Attribute value here, anything else candela-author), then: export the DEXT of that Variant again;
- one help page.

## Recipe 3: Set a generation Attribute

Trigger: "set", "exclude from DEXT", "change P2", "combine the DID", "big endian".

1. `use_candela`; `write_cdd fileName=<cdd> guidanceFor=<section>` for the section (`DIDs`, `Routines`, `IO Controls`, `Document Metadata`, `State Groups`, ...).
2. The DEXT is generated for one variant: read and write with `variantName=<exported variant>`. A write without it lands in the Base Variant and does not reach a variant's own copy.
   - Current value: `read_cdd fileName=<cdd> variantName=B_Sample regex="Qualifier: Switches" entityTypes=["IOControls"] depths=["Attributes"]`.
   - "What is excluded today": read the variant's instances with `depths=["Attributes"]` and list the services whose `ServiceRelevantForAutosar` is `0` or `false` and the instances with `Activated: no`. The export skips both.
3. `write_cdd` in prepare mode (the default) with one `Attributes:` entry:
   `write_cdd {"fileName":"<cdd>","yamlPatch":"DIDs:\n  - Qualifier: Odometer\n    Attributes:\n      - Name: ASR3 Legacy Combine DID\n        Value: 1\n"}`
   ```
   affectedQualifiers: Odometer
   sectionCounts: DIDs=1
   tempPath: C:\Users\...\Temp\CANdelaStudioMcp\55288-1\Door.cdd
   message: Applied to Base Variant.
   Modified DIDs: Odometer.
   ```
   `ServiceRelevantForAutosar` sits at a service, under the instance's `Services:`; `ASR3 Legacy Combine Routine` and `ASR3 Legacy Combine DID` sit at the instance. Both in one call, with `variantName=B_Sample`:
   ```yaml
   IO Controls:
     - Qualifier: Switches
       Services:
         - Qualifier: Read
           Attributes: [{Name: ServiceRelevantForAutosar, Value: false}]
         - Qualifier: Reset
           Attributes: [{Name: ServiceRelevantForAutosar, Value: false}]
         - Qualifier: Control
           Attributes: [{Name: ServiceRelevantForAutosar, Value: false}]
   Routines:
     - Qualifier: ECU_Check
       Attributes:
         - Name: ASR3 Legacy Combine Routine
           Value: 1
   ```
   `Applied to Variant 'B Sample' (qualifier: B_Sample). Modified IO Controls: Switches; Routines: ECU_Check.` An `Attributes:` row names the Attribute under `Name:`, by its Name or by its Qualifier; both match. A `Qualifier:` key in the row gives `errorCode: PARSE_ERROR`, `each 'Attributes' entry needs a plain 'Name'`.
4. `read_cdd` the `tempPath` and confirm the value.
5. Ask the user, then run one `write_cdd` with `mode=review` at the end, which opens the comparison for their acceptance.

The `ASR_SWC_*_Ref` Attributes belong to the SWC sync. When the user asks to write one by hand, say that the sync overwrites it and that the parts must be separated by single blanks, and write only after they confirm. Errors such as `no such attribute` are in [problems.md](references/problems.md).

The answer contains:
- the exported variant written, and that the Base Variant and the other variants keep their values;
- the Attribute by Name, its old and new value, from the re-read of the `tempPath` in the exported variant;
- what changes in the DEXT, one line per object written: "<service> is left out of the <variant> DEXT" for `ServiceRelevantForAutosar: false`; "<routine or DID> exports as one byte-array data element that the SWC unpacks" for a combine;
- whether the user accepted or declined the review.

## Recipe 4: Show the SWC mapping state

Trigger: "which DIDs are mapped to ports", "is the sync up to date", "no service data mapping".

1. `use_candela`.
2. `read_cdd {"fileName":"<cdd>","regex":"(CRCR|RCR):","entityTypes":["Dids","Routines","Iocontrols","Events","Dtcs"],"depths":["Data","Attributes"],"filterStrategy":"SlimHierarchy","limitLines":60}` lists the linked objects. A regex cannot find empty values.
3. List all instances of the same types, such as `read_cdd fileName=<cdd> regex="" entityTypes=["Dids"] depths=[]`, and subtract.

The answer contains:
- the count and list of linked objects, each with its reference as stored;
- the unlinked objects of the same types.

## Recipe 5: Run one SWC sync

Trigger: "sync this ARXML into my CDD". The sync overwrites matched objects, also in locked Variants, with no undo.

1. Recipe 1 on the CDD.
2. Read the variant qualifier: an unknown `variantName` in `read_cdd` answers with `Available Variants: - Base Variant (qualifier: Base_Variant)`.
3. Build one call with `-o` to a new file and check it with `--dry-run` (example in [examples.md](references/examples.md) 7). The dry run checks options and that files exist, nothing inside them.
4. Ask the user which executable and licence they have, and run the real call only after they confirm.
5. `compare_cdd` the input against the output, and read the log for skipped elements.

The answer contains:
- the one command with `-o` to a new file, and its dry-run result;
- after the real run: the lists of updated, created and skipped elements.

## Further material

- [recipes.md](references/recipes.md): export one DEXT, import one DEXT, a missing Attribute definition, the round trip with DaVinci Developer, reading an instance reference, Dem properties, AUTOSAR Adaptive.
- [dext-attributes.md](references/dext-attributes.md): which Attribute drives which DEXT element, at which object.
- [problems.md](references/problems.md): everyday problems and edge cases.
- [examples.md](references/examples.md): all executed calls with their real output.
- [help-pages.md](references/help-pages.md): the help pages worth reading, for `read_help_doc`.

Outside every skill: RTE builds and port mapping inside DaVinci Configurator. Say what CANdelaStudio contributes (the DEXT content and the reference Attributes) and stop there.

## Known server behavior (26.0.61)

When one of these answers comes back, do the step beside it and call again once.

| You sent | The answer | Do this |
|---|---|---|
| `read_cdd` without one of `regex`, `entityTypes`, `depths`, also `overview=true` alone | `An error occurred invoking 'read_cdd'.`, no code | Add the missing ones, empty when unused: `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` |
| `read_cdd` with `referencedBy` and `variantName`, or with a non-empty `entityTypes` | `errorCode: INVALID_REQUEST` ... `cannot be combined with variantName` | `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`: it lists the referrers in every variant |
| `search_help` without `regex` | `An error occurred invoking 'search_help'.` | Pass the words as `regex`: `search_help regex="shared instance"` |
| A misspelled parameter, such as `patch` for `yamlPatch` | The server ignores it: `yamlPatch is empty`, or a result without the filter you meant | Compare the parameter names with the tool's schema and call again |
| `write_cdd guidanceFor=<section>` without a document | `write_cdd needs a fileName, or a documentId from list_open_documents.` | `write_cdd fileName=<cdd> guidanceFor=<section>` |
A later server build may accept the shorter calls; the full forms keep working.
