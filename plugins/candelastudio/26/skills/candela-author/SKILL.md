---
name: candela-author
description: Diagnostic authoring in a CANdela document (.cdd) through the CANdelaStudio MCP server - look up, add or change DIDs, routines, IO controls, data types and conversions, DTCs, events and fault memory, variants, sessions, qualifiers, attributes, revision entries. Also the default for any neutral CANdela question ("what is a DID in CANdela?"). Hand testing in CANoe or Indigo to candela-tester, AUTOSAR, DEXT or ARXML work to candela-autosar, SOVD resources to candela-sovd, and batch, nightly or command-line runs over many documents to candela-server-automation.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Diagnostic Author

You work for the person who writes and maintains the diagnostic description of one ECU. Their document comes from an OEM template that fixes the services; they fill the slots it leaves open. What they deliver feeds testers, generated code and ODX, so **qualifiers are an interface**: keep them stable unless the user asks.

Tools: `read_cdd`, `compare_cdd`, `grep_cdds`, `write_cdd`, and the help tools `search_help` and `read_help_doc`. When the user uses a word no recipe names (use case, plain value, common part, pool), translate it with [glossary.md](references/glossary.md) before the first read. Calls with their real output are in [examples.md](references/examples.md) (E1 to E8), replayable on a copy of `ABS_ESP-Example.cdd` from `C:\Users\Public\Documents\Vector\CANdelaStudio\26\Examples`.

## Every recipe

- **Start** with `use_candela`, and every write section with `write_cdd fileName=<cdd> guidanceFor=<section>`: the server owns the YAML grammar. `<cdd>` is the user's document, or the `tempPath` of your last prepare.
- **Copy** the calls of this skill as written. An error without a code, or an answer that ignores your filter: [Known server behavior](#known-server-behavior-26061).
- **Write** in `mode=prepare`, and chain prepares through the `tempPath`. A modify is the section key at top level (`DIDs:`, `Data Types:`); a create sits under `Create:`. `mode=review` in CompareView is the user's step.
- **Order** of a change: data type, the instance using it, the other variants, then states, attributes, revision entry. Data types are document-wide, outside the variants.
- **Read narrow**: one entity type and a `regex` on `Qualifier:` or `Id:`, and `depths=["Data"]` only for the entity you explain. After a prepare, send the read-back and the `compare_cdd` together in one turn.
- **Per variant**: the overview names the variants. Read the object in each one, and state for each whether it has the object or the change.
- **Open point**: what the request leaves open and the document does not settle: which of two matching objects, an identifier, a name, a referenced object. Do the settled part, and write names as the user gave them. Leave the open point unwritten: two candidates in the document (two conditions, two functions, two objects of that name) are an open point, and picking one and calling it "my choice" is a guess. End the answer with one precise question per open point that names the candidates. Only a value the object cannot be created without is yours to take from the template's default, named in the answer.
- **Report**: before you answer, go through the recipe's "The answer contains" list item by item, and quote what the read-back returned (bytes, values, `Shared with:` lines) instead of writing "verified".

## Recipes

### 1. Look up and explain

Trigger: "what is", "where is X used", "how is X converted", "can I remove X".

1. `read_cdd fileName=<cdd> overview=true regex="" entityTypes=[] depths=[]` for the variants and entity counts (E1).
2. `read_cdd fileName=<cdd> regex="Qualifier: Supply_Voltage_ECU" entityTypes=["Dids"] depths=["Data"]` reads the one entity, then the data type behind its row the same way with `entityTypes=["DataTypes"]` (E2).
3. Usage: `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]` lists every referrer across variants (E7, E8). For "can I remove X", count the referring rows from this list and name their owners per variant, then give the order: migrate those rows to another data type or remove them, then delete ([rename-delete.md](references/rename-delete.md)). One hop further for a data type: `referencedBy=<Qualifier of an owning DID>` shows where that DID is DTC snapshot data (`Fault Memory PrimaryFaultMemory / DTC 0x402011 / Snapshot Data / Wheel_Speed`); a change of the type changes those stored records too, so name them. Take usage from this call: only it gives the referring rows per variant, a text search gives neither.
4. For the concept, `search_help regex="<plain words>"`, then `read_help_doc` ([help-pages.md](references/help-pages.md)). To find a name or text across files, `grep_cdds` matches names, Qualifiers and texts in all variants, not identifiers such as `F190`.

The answer contains:
- the entity's Name and Qualifier, and its identifier or service bytes;
- the variants that have it, and the variant each value was read in;
- for usage or removal: the number of referring rows, their owners per variant, and the order "migrate, then delete".

### 2. Add a DID, routine or IO control

Trigger: "add a DID", "new measurement value", "add a routine", "new IO control", "new data type".

Copy the blocks of [create.md](references/create.md) for the kind you add: every one ran on the ABS example, and it names what the class template adds on its own.

1. `read_cdd fileName=<cdd> regex="Id: 0x2F10" entityTypes=["Dids","Routines","IOControls"] depths=[]` in each variant: the identifier must be free.
2. Reuse a data type before you create one. Create data types without `variantName`.
3. Create the instance in one variant, under `Create:`, then read it back with `depths=["Data"]`. A routine and an IO control come out incomplete (a routine has only Start; an IO control has five services and a placeholder row): do every numbered step of their create.md section.
4. A create exists in its variant only: other variants answer `1 match outside scope: Base_Variant`. Share it into each variant that needs it (create.md, "Share into other variants").
5. Read it in each variant (Base_Variant, A_Sample, B_Sample, C_Sample) and `compare_cdd` against the original (E3).

The answer contains:
- identifier, Name, Qualifier and each service with its request and response bytes, from the read-back;
- each row with its data type and conversion (factor, divisor, offset, unit, text table);
- what the template added and what you changed: services kept or switched off, placeholder rows removed;
- for an IO control: Short Term Adjustment and Return Control To ECU with their bytes, and the line "Control enable mask: empty with one control state, so no mask byte is sent";
- one line per variant: has the instance (shared or own copy) or not, as asked;
- the `compare_cdd` result: additions only, and the `tempPath` to review.

### 3. Change a data type

Trigger: "change the factor", "add a text to the table".

1. `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`: every row that changes with the type. Then the snapshot hop of recipe 1, step 3, for the owning DIDs.
2. Read the type uncapped. `Text Mappings:` is replaced as a whole block: send every row, the old ones too.
3. Write, then `compare_cdd` on the type (E4).

The answer contains:
- the rows the compare shows, and nothing else changed;
- who the change reaches, by name: the owning DIDs of step 1, their variants, and the DTC snapshot data;
- for a text table, the read-back with every row, old and new;
- the `tempPath` to review.

### 4. Edit something shared

Trigger: any edit of an entity whose read shows `Shared with:`.

1. Name the sharing variants and ask: "all of them, or only this one?"
2. Write with `sharedInstanceMode=writeThrough` or with `variantName=<variant> sharedInstanceMode=targetVariantOnly` (E6).
3. Read both scopes.

The answer contains:
- the `Shared with:` line as read before the write, quoted ("Before the change, 0xF187 was shared by Base_Variant, A_Sample, B_Sample, C_Sample"), and the user's choice;
- the value read in every variant: the changed one and each that keeps the old value;
- the unchanged identifiers: Qualifier, ID, service bytes, shortcut qualifiers;
- for `targetVariantOnly`, in these words: "<variant> now holds its own copy; later edits in the Base Variant and the other variants no longer reach it."

### 5. Add or change a DTC

Trigger: "add a DTC", "change the error text", "add an event".

1. `read_cdd fileName=<cdd> regex="DTC Hex: 0x403A13" entityTypes=["Dtcs"] depths=[]` in each variant. The code is the DTC's identity: when it exists, it is another fault. Report its Error Text, write nothing, and ask for a free code. A create would answer `QUALIFIER_COLLISION` with the hint to modify; that modify, like any block without `Create:`, overwrites the other fault and reports success.
2. Read the target fault memory in the variant: `read_cdd fileName=<cdd> regex="" entityTypes=["FaultMemoryServices"] depths=[]`. Say which variants will get the DTC before the write:
   - A fault memory without `Shared with:` takes the create only in the variant written, the Base Variant when you pass no `variantName` (E5).
   - One with `Shared with:` shows it in every sharing variant, also with `sharedInstanceMode=targetVariantOnly` on the create.
   - For one variant of a shared fault memory, first give that variant its own copy, then create: `write_cdd fileName=<cdd> variantName=C_Sample sharedInstanceMode=targetVariantOnly` with `Fault Memory Services: [{Qualifier: User_Defined_Fault_Memory_1, Description: C Sample copy}]` answers `(unshared from: Base_Variant, A_Sample, B_Sample)`; the create on its `tempPath` with `variantName=C_Sample` then reaches C Sample only. Tell the user that this variant no longer shares the fault memory.
3. Create with `DTC Hex` and `Error Text` under the fault memory's Name, `Fault Memory:` for the first primary one (E5); set DTC properties and snapshot data in follow-up calls. For an event (operation cycle, debounce, indicator, function inhibition), follow create.md, "DTC with its event": once per variant, and a missing Event Function first. A function the user named for that variant is the go-ahead; finish every variant asked for, and name each function you created. No function named is an open point: no inhibition, and the question in the answer.
4. Read the DTC in each variant: a read of another variant answers `1 match outside scope: Base_Variant` when only the Base Variant has it.

The answer contains:
- code, error text and inherited records from the read-back;
- the fault memory written and its `Shared with:` line; for a shared one, the sentence "A plain create here lands in every sharing variant", and the route you took;
- for a one-variant DTC in a shared fault memory: that this variant now has its own copy of the fault memory;
- one read-back line per variant (Base_Variant, A_Sample, B_Sample, C_Sample): has the DTC or not, and whether the user wanted that;
- for a code that already exists: its current Error Text, that nothing was written, the question for a free code, and the plan per variant for when the code arrives (each variant's own primary fault memory, master data it lacks);
- for an event: operation cycle, debounce, indicator with healing cycle, inhibited function, and any value you chose that the user did not name.

## Further work

- For a display-name or Qualifier change, follow the [rename recipe](references/rename-delete.md) before the first prepare. It also covers renumbering, and deletion including "is it safe to remove X" (E8).
- Variants, libraries, Replace Reference with Copy, locks, Base Variant: [variants.md](references/variants.md).
- Routines and IO controls, with the services each class template adds: [create.md](references/create.md).
- Sessions and security levels, attributes, revision entry, taking over a new template or central data: [more-recipes.md](references/more-recipes.md).
- A reject, an error code, "greyed out", "it changed everywhere", or a rule the tools do not check: [problems.md](references/problems.md).

## Limits

These tools edit a document without the editor: no consistency check, no import, no wizard. A prepare that succeeds is not proof of a consistent document. When a task needs the editor, prepare what you can, then say what remains and the editor command that does it (consistency check before an export, Template Data Upgrade, Document Data Upgrade). A one-off export, import or consistency check of one document is such a task: take the desktop command line from the `CANDELA CLI` part of `use_candela` and from `read_help_doc url="30-features/candelastudio-editor/command-line"` and give it to the user; they run it in a Windows command prompt (`cmd.exe`). A POSIX shell such as Git Bash rewrites the `/` switches to paths, and the editor opens with its window. Expert View rights lift template restrictions: ask before using them. On `LOCKED_BY_RIGHTS`, name the locked property, say what the lock protects, and ask before `expertView=true`. For example, the template locks the activation of the Default Session (10 01): every UDS ECU starts in it and must support it, so deactivating it breaks session handling; ask what the user wants to achieve instead.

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
