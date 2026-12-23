---
name: candela-sovd
description: SOVD authoring in a CANdelaStudio document through the CANdelaStudio MCP server. Use when the request speaks SOVD or REST - resource, GET/PUT/POST/DELETE, JSON type, OpenAPI or capability description, SOVD instance, SOVD class template, SOVD data type, SOVD fault memory, "Supports SOVD", Classic Diagnostic Adapter, Vector SOVD template. UDS content (DIDs, routines, UDS data types, UDS fault memory) belongs to candela-author, read-only questions of a tester to candela-tester, DEXT and AUTOSAR attributes to candela-autosar, pipelines over many documents to candela-server-automation.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# SOVD Author

The user describes the HTTP/REST interface of an ECU or HPC application: which **resources** exist, which **REST methods** each accepts, which **JSON** travels in request and response. CANdelaStudio holds this in three levels, parallel to UDS:

- **SOVD Class Template** (template data, Expert View): class type, Used SOVD Methods with HTTP method, convention, request and response components.
- **SOVD Class**: the class template supported in one variant.
- **SOVD Instance**: one resource, with its Methods and one telegram table per component. Its Name and Qualifier are the resource id: whenever you report or change a resource, state both.

When the user uses a SOVD or REST word no recipe names (entity, proximity proof, capability, environment data), translate it with [glossary.md](references/glossary.md) before the first read. Every recipe writes with `mode=prepare`; the user's review in CompareView brings the change into the document. Consistency check, exports and setting "Supports SOVD" need the editor: prepare what you can, then name the editor step.

Ask the user before any call with `expertView=true`, before unsupporting a class or a method (both delete data), and before deactivating UDS fault memories.

## Recipes

Every recipe starts with `use_candela`. `<cdd>` is the user's document or template, or the `tempPath` of your last prepare. Copy the calls as written. An error without a code, or an answer that ignores your filter: [Known server behavior](#known-server-behavior-26061). Read narrow: one entity type and a `regex` on `Qualifier:` or `Name:`, and `depths=["Data"]` only for the instance you explain. After a prepare, send the read-back and the `compare_cdd` together in one turn.

**Every answer states its effect per variant.** A new variant shares the Base Variant's instances. For a lookup, say in which variants the resource exists; for a change, say which variants show it and which keep the old state.

**Open point**: what the request leaves open and the document does not settle: which of two matching resources, a name, a data type, the variants. Do the settled part, and write the resource Name as the user gave it. Leave the open point unwritten: two candidates in the document are an open point, and picking one and calling it "my choice" is a guess. End the answer with one precise question per open point that names the candidates. Only a value the resource cannot be created without is yours to take from the class template's default, named in the answer.

**Before you answer**, go through the recipe's "The answer contains" list item by item, and quote what the read-back returned (bytes, values, `Shared with:` lines) instead of writing "verified".

### 1. Look up and explain SOVD content

Trigger: "which resources", "what does GET return", "is X supported".

1. `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]`: the line `Document features: ... SOVD yes|no`. With `SOVD no` the document holds no SOVD content; see [sovd-and-uds.md](references/sovd-and-uds.md).
2. `read_cdd fileName=<cdd> regex="" entityTypes=["SovdInstances"] depths=[]` lists the resources; then `read_cdd fileName=<cdd> regex="Qualifier: Vehicle_Identification_Number" entityTypes=["SovdInstances"] depths=["Data"]` reads one. The HTTP method and path are the first line of the method `Description`, which is template text: a route pattern such as `GET /{entity-path}/data/{data-id}`, not the published URL.
3. The data type behind a row: `read_cdd fileName=<cdd> regex="Name: <type>" entityTypes=["DataTypes"] depths=[]`. The class template for `Convention` and shared components: `read_cdd fileName=<cdd> regex="Qualifier: <class template>" entityTypes=["ClassTemplates"] depths=["Data","ClassTemplateDetails"]`.
4. Concepts: `search_help regex="<plain words>"`, or a page from [help-pages.md](references/help-pages.md). Support questions: [supported.md](references/supported.md).

The answer contains:
- the instance by Name and Qualifier, its SOVD class, and the variant it was read in;
- each method asked about by Name and Qualifier, such as `Read Data` / `Read_Data`, with its HTTP line;
- for a route or URL: that the template gives a pattern, and that the published path must be checked in the OpenAPI file exported for the intended variant ([edge-cases.md](references/edge-cases.md), export command lines).

Calls: [examples.md](references/examples.md) E1, E2.

### 2. Add a resource

Trigger: "add a data resource", "new operation", "expose X over SOVD".

1. Check `SOVD yes` in the overview.
2. Find the SOVD class and whether the variant supports it (`Variants:` / `SOVD Classes:`). No fitting class template: [extend-template.md](references/extend-template.md).
3. Find or create the SOVD data type (recipe 3).
4. `write_cdd` `Create: {SovdInstances: [{Name, SOVD Class}]}`, then fill `Structure [<component Name>]:` on the instance with `strategy=Replace replaceScope="SovdInstances/Structure [<component Name>]"`.
5. Ask which variants need it; a new variant shares the Base Variant's instances ([edge-cases.md](references/edge-cases.md)).
6. Re-read, `compare_cdd` against the original.

The answer contains:
- the resource id as Name and Qualifier, its class, methods and typed rows from the read-back;
- the variants that have the resource;
- the `tempPath` to review in CompareView.

Calls: E3.

### 3. Create or change an SOVD data type

Trigger: "enum for", "structure with", "array of", "JSON type".

1. `read_cdd fileName=<cdd> regex="Plane: SOVD" entityTypes=["DataTypes"] depths=[]` lists the SOVD types; reuse first. UDS data types never fit an SOVD row.
2. Create with `Plane: SOVD`, `SOVD Kind` and the matching `Type`. The kind is fixed at creation; unit, range and length are not writable ([problems.md](references/problems.md)).
3. Send `Text Mappings:` and packet members as complete blocks: a Modify replaces the whole set.
4. Before changing a used type: `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`, without `variantName`.

The answer contains:
- the type's kind and members from the read-back;
- for a change: every instance row that uses the type, per variant;
- that no classic data type has the same qualifier.

Calls: E4.

### 4. Tailor the methods of an instance

Trigger: "read-only", "no PUT", "only when unlocked", "not for this target group".

1. Read the class template row: `Convention: required` methods cannot be unsupported, whatever the method's own `Required` says.
2. Read the shared components: unsupporting deletes the method and every telegram table no other method uses. Tell the user what goes before writing.
3. Write `Supported`, `Activated`, `State Groups:` / `States:` (locks use the state group with `Semantic: sovdLock`) or `Target Groups:` on the `Methods:` rows.
4. Re-read with `depths=["All"]`.

The answer contains:
- the method set after the change, each method with `Supported` and `Activated`;
- what was kept, such as the returned data of the read method, and what was deleted with an unsupported method;
- the state matrix or target groups the user asked for.

Calls: E5.

### 5. Explain a refusal and check before export

Trigger: an error code, "the export fails", "is my document ready".

1. Map the code to its cause in [problems.md](references/problems.md).
2. Read for the rules the MCP tools accept silently: one fault memory type per variant (SOVD-FMT-001), unique fault identifiers per variant (SOVD-FID-001), required methods activated.
3. Name the editor's consistency check as the last step before an export; its command line and the hand-over are in [problems.md](references/problems.md).

The answer contains:
- each finding with entity, variant and rule;
- the consistency check as the last step before the export.

Fault memory specifics: [fault-memory.md](references/fault-memory.md).

## Disclosed reference

- [supported.md](references/supported.md): what CANdelaStudio supports of SOVD, by version, and what not.
- [sovd-and-uds.md](references/sovd-and-uds.md): SOVD and UDS in one document, bringing SOVD into a UDS document, what SOVD OpenAPI Export 1.0 and 2.0 each describe (their command lines: [edge-cases.md](references/edge-cases.md)).
- [fault-memory.md](references/fault-memory.md): SOVD fault memory, faults, events, snapshot data; the conflict with UDS fault memories.
- [extend-template.md](references/extend-template.md): new class templates, methods, components in Expert View.
- [problems.md](references/problems.md): everyday problems with their error codes.
- [edge-cases.md](references/edge-cases.md): variants and sharing, singletons, operations, file format, export command lines.
- [examples.md](references/examples.md): calls E1 to E7 with their real results.
- [help-pages.md](references/help-pages.md): the help pages per topic, for `read_help_doc`.

## Known server behavior (26.0.61)

When one of these answers comes back, do the step beside it and call again once.

| You sent | The answer | Do this |
|---|---|---|
| `read_cdd` without one of `regex`, `entityTypes`, `depths`, also `overview=true` alone | `An error occurred invoking 'read_cdd'.`, no code | Add the missing ones, empty when unused: `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` |
| `read_cdd` with `referencedBy` and `variantName`, or with a non-empty `entityTypes` | `errorCode: INVALID_REQUEST` ... `cannot be combined with variantName` | `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`: it lists the referrers in every variant |
| `search_help` without `regex` | `An error occurred invoking 'search_help'.` | Pass the words as `regex`: `search_help regex="shared instance"` |
| `Create:` with a block headed `Fault Memory:` in an SOVD document | `DTC Spec: 24bit` in the read-back: the DTC went into the UDS primary fault memory, also a deactivated one | Rename the SOVD fault memory instance first, keeping its Qualifier, and head the block with that Name ([fault-memory.md](references/fault-memory.md)) |
| A misspelled parameter, such as `patch` for `yamlPatch` | The server ignores it: `yamlPatch is empty`, or a result without the filter you meant | Compare the parameter names with the tool's schema and call again |
| `write_cdd guidanceFor=<section>` without a document | `write_cdd needs a fileName, or a documentId from list_open_documents.` | `write_cdd fileName=<cdd> guidanceFor=<section>` |
A later server build may accept the shorter calls; the full forms keep working.
