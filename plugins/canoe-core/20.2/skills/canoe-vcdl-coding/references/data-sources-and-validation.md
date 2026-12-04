# Data Sources, Validation, and Import

A vCDL file only reaches CANoe's distributed-object model when it is loaded as a **data source**. Validating a file against the data model is the vCDL equivalent of compiling: it is the only way to catch errors and the only way a change takes effect. This file covers the import/validate lifecycle — discovering data sources, the validate → fix → re-validate → import loop, the remove-before-edit rule, and how to encode Windows paths in tool calls. For the file layout you are validating, see `file-structure.md`; for the mistakes that surface as validation errors, see the `## Common Mistakes` section in the relevant reference file.

## Where data sources live

vCDL files are loaded under the configuration node:

```
Simulation/CommunicationSetup/DataSources
```

This node is the data-source manager. It holds vCDL files, vCODM files, and other communication-model files. Every loaded vCDL file is one data source under this node. Importing or validating a vCDL file is always an operation against this node.

## The tool shape

All actions go through the generic configuration interface with these MCP tools:

- `CANoe_Configuration_GetMetadata(path)` — list the children of a branch node.
- `CANoe_Configuration_GetDetails(path)` — return a node's own properties (supports a `*` wildcard to fan out across all children in one call).
- `CANoe_Configuration_Execute(path, functionName, parameters)` — perform an action; explicit paths only, no wildcards.

`parameters` is typed as a **string** in the MCP tool schema — pass it as a JSON-encoded string, not a JSON object. Passing an object instead of a string will produce a parse warning from the tool layer (even if the server happens to accept it). The pseudocode examples in this file show the JSON content for readability; always serialize it to a string in the actual tool call. See the Windows-path warning below for the encoding rules. Always discover IDs, paths, and function names from prior tool output — never guess them.

## Discovering data sources

- Call `CANoe_Configuration_GetMetadata("Simulation/CommunicationSetup/DataSources")` to list all loaded data sources.
- Call `CANoe_Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/<Name>")` to get details for a specific data source (including its file path and the `id` needed for `Remove`).
- Use the wildcard form `CANoe_Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/*")` to get details for every loaded data source in one call — prefer this over looping with individual calls when you need to inspect all loaded files.

## Validating and importing: `ValidateAndImport`

Call `CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "ValidateAndImport", ...)` with parameters `filePath` and `validateOnly`. Behavior:

- It **always validates first**, against the data model.
- It imports only if validation succeeds **and** `validateOnly` is `false`.
- It returns all validation `issues` (errors, warnings, infos), so read them even on success.
- On success, the change is applied to the data model immediately.

So `validateOnly: true` is a dry run (validate, never import) and `validateOnly: false` is "validate, then import if clean."

Two facts about `issues`, grounded in CANoe's documented import model (`ValidateAndImport` wraps the documented `DataSource.Import()` plus its `ImportStatus`/`ImportIssues`):

- **Severity matters.** Issues are returned grouped by severity — as `errors`, `warnings`, and `infos` arrays inside `issues`. Only an **error** blocks a successful load; a data source can load successfully *with* warnings (green status + warnings). Read warnings/infos anyway.
- **Issues are transient.** CANoe does **not** persist import issues when the configuration is saved, and the Communication Setup notifications disappear once the window is closed/reopened. So act on the `issues` returned by each call **immediately**; capture them if you need a record.

## The validate → fix → re-validate → import loop

No vCDL change is "done" until it validates. Run this loop after every edit:

1. **Validate only.** Call `ValidateAndImport` with `validateOnly: true`.

   ```
   CANoe_Configuration_Execute(
     "Simulation/CommunicationSetup/DataSources",
     "ValidateAndImport",
     {"filePath": "C:\\dev\\model\\Interface.vcdl", "validateOnly": true}
   )
   ```

2. **If `success: false`,** read the `issues`, fix the vCDL file (applying the remove-before-edit rule below), then return to step 1. Repeat until validation is clean. The validator is authoritative — believe its error messages over your assumptions.
3. **Only when `success: true`** from the validate-only call, import for real with `validateOnly: false`:

   ```
   CANoe_Configuration_Execute(
     "Simulation/CommunicationSetup/DataSources",
     "ValidateAndImport",
     {"filePath": "C:\\dev\\model\\Interface.vcdl", "validateOnly": false}
   )
   ```

4. Check the result `success` and review `issues` (warnings can survive a successful import).

Validating before importing keeps a broken file from replacing a working data source.

## Remove before you edit (exact-path rule)

> Why this rule exists: it is a constraint of editing the file with an **external (non-CANoe) file tool** while CANoe still holds it, not a documented CANoe limitation. CANoe itself *can* re-import a loaded source in place — the Data Sources window's context menu offers **Reload** (and Open-for-editing / Delete). When you edit through this skill's file tools, prefer the remove → edit → re-import loop below; a human editing in the GUI can simply use Reload.

A file cannot be re-imported while it is still loaded as that same data source. So before you edit a vCDL file with any non-CANoe file tool, you must check whether **that exact file** is currently loaded — and remove only that one if so.

The check is by **exact normalized absolute path**, not by name, not by substring:

1. List the loaded files: `CANoe_Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/*")` and compare each entry's `file` field against your target path, using exact normalized full-path equality.
2. Decide:
   - **Exact path match found** → `Remove` that data source first (see below), then edit the file, then re-import it.
   - **No exact path match** → edit and import directly. Do **not** remove any other data source, no matter how many are loaded.

"File must not already be loaded" means the exact same absolute path only.

```
// WRONG: removing a different file that happens to be loaded
// Loaded: C:\model\Interface.vcdl   Target to import: C:\model\NewInterface.vcdl
// These are different files. Removing Interface.vcdl is incorrect.
Remove(Interface.vcdl's id)   // do not do this

// RIGHT: NewInterface.vcdl is not loaded, so just import it
CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport",
        {"filePath": "C:\\model\\NewInterface.vcdl", "validateOnly": false})
```

Never edit a file while it is still loaded as a data source.

## Remove workflow

Call `CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "Remove", ...)` with parameter `dataSourceId`.

1. List data sources: `CANoe_Configuration_GetMetadata("Simulation/CommunicationSetup/DataSources")`.
2. Resolve the target by **exact match only** — exact normalized full path, or exact item name when only a name was given. If there is no exact match, stop and report it; do not remove a different item as a fallback. If several items match the same name and you cannot disambiguate, stop and ask.
3. Get the ID: `CANoe_Configuration_GetDetails("Simulation/CommunicationSetup/DataSources/<ExactName>")` → read `id`.
4. Remove:

   ```
   CANoe_Configuration_Execute(
     "Simulation/CommunicationSetup/DataSources",
     "Remove",
     {"dataSourceId": "<id>"}
   )
   ```

5. **Verify removal.** Call `CANoe_Configuration_GetMetadata("Simulation/CommunicationSetup/DataSources")` again and confirm the removed item is no longer in the list before you continue.

## Windows path JSON encoding (CRITICAL)

The `parameters` argument is a **JSON-encoded string**, so every backslash in a Windows path must be **doubled**. A single backslash starts a JSON escape sequence and produces invalid JSON, which is rejected.

```
// WRONG: single backslashes — invalid JSON, rejected
{"filePath": "C:\dev\sources\file.vcdl", "validateOnly": false}

// RIGHT: doubled backslashes — each "\\" is one real backslash
{"filePath": "C:\\dev\\sources\\file.vcdl", "validateOnly": false}
```

Each `\\` in the string represents one `\` in the actual path. This applies to every path you pass in `parameters`, including `filePath` for `ValidateAndImport`.

## Split / multi-file models

`ValidateAndImport` accepts exactly one `filePath` — it is the only import function exposed by the MCP server. You do not need to add every file in an import chain separately: importing the root file pulls in all its `import`-ed dependencies automatically.

If the model has a diamond dependency (files A and B both import a shared file C, and both A and B need to be independent data-source roots), the fix must happen at the **vCDL level**: introduce a single root file that imports A and B, and add only that root as a data source. See `file-structure.md` for the diamond rule.

## Interactive vs. automation paths

The same lifecycle exists in two forms:

- **Interactive (documented UI):** Communication Setup (opened from the *Simulation* ribbon) → **Data Sources** → **Load Data Source**, pick the `.vcdl`, **Finish**; a green tick marks success; save the configuration. Context-menu **Reload** re-imports an edited file in place.
- **Automation (this skill):** the `CANoe_Configuration_GetMetadata`/`CANoe_Configuration_GetDetails`/`CANoe_Configuration_Execute` calls plus `ValidateAndImport`/`Remove` described above.

> The node path `Simulation/CommunicationSetup/DataSources`, the string `id`, and `ValidateAndImport`/`validateOnly` are the **automation tool's** surface — discover them at runtime from tool output, do not assume they match the documented COM object model (which exposes `Application.Configuration.CommunicationSetup.DataSourceSetup.DataSources` with `Import()`, `ImportStatus`, `ImportIssues`, and `Remove(index|file)`). Treat the tool's paths/ids as authoritative for the tool; treat the COM names as the documented underlying behavior.

## Putting it together

A normal edit of an already-loaded vCDL file is:

1. `CANoe_Configuration_GetDetails(".../DataSources/*")` → find whether the exact target path is loaded.
2. If loaded: `Remove(<id>)`, then verify it is gone.
3. Edit the file with your file tool.
4. `ValidateAndImport(filePath, validateOnly: true)` → fix and re-validate until `success: true`.
5. `ValidateAndImport(filePath, validateOnly: false)` → import.
6. Save the configuration to persist the change.

If you are unsure why validation fails on a construct, attribute, or encoding, do not invent syntax: query the CANoe documentation search MCP tool with a natural-language query (e.g. `distributed objects`), then validate a minimal example with `validateOnly: true` and read the error messages.

## Common Mistakes

### Editing a file that is still loaded as a data source

```
// WRONG — editing the file while it is still loaded; CANoe may ignore or reject the change
Edit("C:/Model.vcdl", ...)
CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "ValidateAndImport",
        {"filePath": "C:/Model.vcdl", "validateOnly": false})

// RIGHT — remove first, then edit, then re-import
CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "Remove", {"dataSourceId": <id>})
Edit("C:/Model.vcdl", ...)
CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "ValidateAndImport",
        {"filePath": "C:/Model.vcdl", "validateOnly": false})
```

Never write to a vCDL file while that exact file is loaded as a CANoe data source. Remove the data source first (matched by exact normalized absolute path), then edit, then re-import. Only the same file path blocks you — a different loaded file is not a reason to remove it.

### Not re-validating / re-importing after a change

```
// WRONG — change written to disk but never validated or imported; data model unchanged
Edit("C:/Model.vcdl", ...)

// RIGHT — validate first, fix any issues, then import
Edit("C:/Model.vcdl", ...)
CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "ValidateAndImport",
        {"filePath": "C:/Model.vcdl", "validateOnly": true})
// fix issues if any, then:
CANoe_Configuration_Execute("Simulation/CommunicationSetup/DataSources", "ValidateAndImport",
        {"filePath": "C:/Model.vcdl", "validateOnly": false})
```

A vCDL edit is not "done" until it validates against the data model and is re-imported. Validation is the vCDL equivalent of compiling: it is the only way to catch errors and the only way the change reaches the distributed-object model. Use the write → `ValidateAndImport` (`validateOnly: true`) → fix → re-validate → import loop on every change, no exceptions.

### Single backslashes in a Windows import path

```
// WRONG (single backslashes — invalid JSON)
{"filePath": "D:\dev\sources\Model.vCDL", "validateOnly": false}

// RIGHT (each \\ is one real backslash)
{"filePath": "D:\\dev\\sources\\Model.vCDL", "validateOnly": false}
```

When you import a file through `CANoe_Configuration_Execute`, the `parameters` argument is a JSON-encoded string. Backslashes in a Windows path must be doubled, or the JSON is invalid and is rejected. Inside the `.vcdl` file itself, `import` paths use forward slashes (`/`) and are relative to the current file.

### Removing a data source that is not the target file

```
// WRONG: removing a different loaded file because something is loaded
// Loaded: C:\model\Interface.vcdl   Target: C:\model\NewInterface.vcdl
Remove(Interface.vcdl's id)   // incorrect — these are different files

// RIGHT: NewInterface.vcdl is not loaded, so import directly without removing anything
CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport",
        {"filePath": "C:\\model\\NewInterface.vcdl", "validateOnly": false})
```

The exact-path rule means only the identical absolute path is a conflict. The presence of any other loaded data source is never a reason to remove it before an import.

### Skipping the removal verification step

```
// WRONG — remove issued but not confirmed; subsequent import may still see the old source
CANoe_Configuration_Execute(".../DataSources", "Remove", {"dataSourceId": "<id>"})
Edit("C:/Model.vcdl", ...)
CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport", {"filePath": "C:/Model.vcdl", "validateOnly": false})

// RIGHT — verify the item is gone before editing
CANoe_Configuration_Execute(".../DataSources", "Remove", {"dataSourceId": "<id>"})
CANoe_Configuration_GetMetadata("Simulation/CommunicationSetup/DataSources")  // confirm item absent
Edit("C:/Model.vcdl", ...)
CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport", {"filePath": "C:/Model.vcdl", "validateOnly": false})
```

After calling `Remove`, always call `CANoe_Configuration_GetMetadata` and confirm the removed item no longer appears in the list before proceeding with the edit and re-import.

### Treating warnings as success without reading them

```
// WRONG — assuming success: true with no issues means everything is clean
result = CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport", {"filePath": "...", "validateOnly": false})
// result.success == true, issues not inspected

// RIGHT — always read the issues array even when success is true
result = CANoe_Configuration_Execute(".../DataSources", "ValidateAndImport", {"filePath": "...", "validateOnly": false})
// inspect result.issues for Warning and Information entries and act on them
```

`success: true` means no Error-severity issues blocked the import, but Warning and Information entries may still indicate problems with the model. Always read the full `issues` array and address warnings before considering the change complete.
