# Data Sources and Build Validation

A vCDL file only reaches CANoe's distributed-object model when it is declared as a **datasource** in `venvironment.yaml` and the environment is built — via the `Configuration_Build` MCP tool, which drives `environment-make` underneath. Building the environment is the vCDL equivalent of compiling: it is the only way to catch errors and the only way a change takes effect. This file covers the datasource lifecycle in SE — declaring `datasources:` entries and the edit → build → fix → rebuild loop — and calls out what this looks like compared to a live, loaded application: no loaded state to track and no separate validate-only step. For the file layout you are validating, see `file-structure.md`; for the mistakes that surface as build errors, see the `## Common Mistakes` section in the relevant reference file.

## Where data sources live

vCDL files are declared under the top-level `datasources:` key in `venvironment.yaml`, alongside `can-networks:`, `simulation-nodes:`, and `scenarios:`. There is no separate application holding a live data-source list to query — the list in `venvironment.yaml` *is* the data source list, and it takes effect on the next build.

```yaml
datasources:
  - file-path: path/to/my.vcdl
```

`file-path` (required) names a `.vcdl` or `.vcodm` file (case-insensitive extension), either as a single string or as a list of strings when one entry needs to pull in several files:

```yaml
datasources:
  - file-path:
      - path/to/my.vcodm
      - ${path_in_variable}
      - path/${name_in_variable}
```

Two optional keys refine an entry:

- `defines` — a list of preprocessor defines passed to the VCDL importer (same shape as the CAPL/.NET/Python defines elsewhere in `venvironment.yaml`), e.g. `["A", "B=42"]`.
- `when` — a scenario condition (the same `when:` mechanism used by `can-networks:` and other sections), e.g. `SCENARIO_NAME == "my_scenario_name"`. An entry whose `when` evaluates false is skipped for that scenario.

```yaml
datasources:
  - file-path: path/to/my.vcdl
    defines:
      - A
      - B=42
    when: SCENARIO_NAME == "my_scenario_name"
```

(Source: `venvironment.yaml` schema, `datasources` section.)

A single `datasources:` entry can itself list several files, but every listed file is still its own root, exactly like a separate entry. Each root is compiled together with the files it imports, and the roots are then merged; the merge fails with `Namespace with duplicate name found: <Name>` if two roots contain the same namespace. That happens when two roots declare the same namespace, and also when two roots import the same file (the diamond rule). Several roots are fine only when no namespace is shared between them. Otherwise list a single root file that imports the others. See `file-structure.md`.

## Building and reading errors

There is no dedicated "validate only" action for datasources: `Configuration_Build` always builds the whole environment, and every file listed under `datasources:` is parsed as part of that build, alongside the CAPL/.NET/Python nodes. A `.vcdl`/`.vcodm` parse error makes the build answer `outcome: "BuildFailed"` with a `buildFailures` entry for the `env:` target; the file/line is in that entry's `stderrFile`. See the `canoe-medtech-se-coding` agent's Validation section for the full edit → build → fix loop; this file does not repeat that mechanism.

## No live state: edit directly, no remove step

CANoe SE keeps no running application with a data source "loaded" between edits — every build reads every file fresh from disk. Edit the `.vcdl`/`.vcodm` file directly, then rebuild. There is no remove action, no id to track, and no risk of a stale in-memory copy shadowing your edit.

## Datasource paths

Datasource `file-path` values are plain YAML strings, relative to `venvironment.yaml`. Use forward slashes, e.g. `datasources/Model.vcdl`.

## Putting it together

A normal edit of an already-declared vCDL file is:

1. Confirm the file is listed under `datasources:` in `venvironment.yaml` (add an entry if it is new).
2. Edit the `.vcdl`/`.vcodm` file directly — no removal step needed.
3. Once per session, before the first build: load the `canoe-medtech-se-tests` skill, call `Project_Open({projectDir})` (leave out the optional `workspaceDir`: it defaults to `<projectDir>/.vector/mcp`, and one that is or contains the project folder is rejected), then `Configuration_Create({environment: <env: handle>, testUnits: [], edition, scenario?})` (`Build` without a configuration is rejected with `NoConfiguration`; don't re-open the project between edits).
4. Build: `Configuration_Build({})`, poll `Job_Wait({job, waitSeconds})` until `status` is `Ended`, and read `build.outcome`; on `BuildFailed`, open each `buildFailures` entry's `stderrFile` for the errors with file and line (`message` is only a one-line summary).
5. Fix and rebuild until `outcome: "Built"`. The built environment artifact is the change — there is no separate "import" or "save configuration" step.

## Common Mistakes

### Forgetting to rebuild after a change

```
// WRONG — change written to disk but never built; the environment artifact is unchanged
Edit("datasources/Model.vcdl", ...)

// RIGHT — rebuild, fix any errors, rebuild again until clean
Edit("datasources/Model.vcdl", ...)
Configuration_Build({})
// fix issues if any, then rebuild
```

A vCDL edit is not "done" until the environment builds cleanly. Building is the only way the change reaches the built artifact — there is no partial or incremental "import" separate from a full build.

### Carrying over a remove-before-edit habit from a live application

```
// UNNECESSARY — there is no live data source to remove in SE
Remove(<data source id>)
Edit("datasources/Model.vcdl", ...)
Configuration_Build({})

// RIGHT — just edit and rebuild
Edit("datasources/Model.vcdl", ...)
Configuration_Build({})
```

SE has no remove action and no in-memory data-source list to conflict with an on-disk edit. Skip straight to editing the file and rebuilding.

### Absolute or backslash datasource paths

```yaml
# WRONG — absolute Windows path; it breaks when the project moves and on Linux
datasources:
  - file-path: C:\dev\sources\Model.vcdl

# RIGHT — relative to venvironment.yaml, with forward slashes
datasources:
  - file-path: datasources/Model.vcdl
```

CANoe SE also runs on Linux, where a backslash is not a path separator. Keep `file-path` relative to `venvironment.yaml` and use forward slashes.

### Listing two roots that contain the same namespace

```yaml
# WRONG — both files declare `namespace WaterTank` (or both import the same file)
datasources:
  - file-path: datasources/WaterTank.vcdl
  - file-path: datasources/Alarms.vcdl

# RIGHT — Alarms.vcdl starts with `import "WaterTank.vcdl";` and is the only root
datasources:
  - file-path: datasources/Alarms.vcdl
```

The build fails at the vCODM merge step with `Namespace with duplicate name found: WaterTank`, followed by `LibraryFormatError` and `canoe-comco-merger` exiting with code 30. Putting both files in one entry's `file-path` list does not help, because each listed file is still its own root. Make one root `import` the other file (or add a root file that imports both) and list only that root. Alternatively, keep the new artifacts in the file that already declares the namespace, or use a new namespace.
