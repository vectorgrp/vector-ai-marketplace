# Edge cases

## Resource id

The instance is the resource identifier; there is no numeric one. The template's method descriptions say `data-id = SOVD Instance name` and `operation-id`, `configuration-id`, `category` `= SOVD Instance qualifier`. ASAM SOVD V1.0.0 (5.2.2) has an `id` as path segment and a human-readable `name` (`x-sovd-name`). State both Name and Qualifier when reporting a resource, and warn that renaming either may change the interface. An id must be URL-safe; a Name such as `Supply Voltage` has a space.

A resource is read and written as a whole (ASAM 4.3), so which data objects share one instance is part of the interface.

## Variants and sharing

- A new variant shares every SOVD instance of the Base Variant (`Shared with: Base_Variant`). An edit then needs `sharedInstanceMode`, as for a DID.
- `Requirement` is an Expert View edit in the Base Variant; "required" pastes the instance as a reference into every variant that lacks it. Standard rights give `LOCKED_BY_RIGHTS`.
- "Proximity Proof Required" exists for class type Operation only; elsewhere `NOT_WRITABLE_FIELD`.

## Singletons

A singleton instance (Log, Fault Memory) has the Name and Qualifier of its class template, and the editor locks its name; keep it. Removing and re-adding the class in a variant gives a fresh, empty instance: its data is lost.

## Data types with twins

A classic and an SOVD data type may share Name and Qualifier. Then the qualifier addresses neither (`AMBIGUOUS_QUALIFIER`), and `read_cdd referencedBy=SOVD_String regex="" entityTypes=[] depths=[]` answers "Nothing references 'SOVD_String'." while the SOVD type is in use. Without the twin, `referencedBy` lists SOVD referrers as "Also used outside any telegram table: ..." by row qualifier, without their instances.

## Data objects

The "Is optional" flag of a data object exists in the editor since 25 but is neither read nor written by `write_cdd` ("'Optional' is not writable on a data object"). Set it in the editor.

## File format

Saving to an older format loses SOVD content: below 23 all of it, below 24 free-text class types, below 25 the class type Operation and optional data objects; below 26 the SOVD fault memory.

## Export command lines

The MCP tools do not export. Name the command with the user's file as `-i`; pipelines over many documents belong to `candela-server-automation`. Server Edition 26 dry runs, on the `Vector_SOVD_25.cddt` template of an earlier 26 build:

```
candelastudio-se export-sovd --dry-run -i Vector_SOVD_25.cddt --variant-qualifier Base_Variant -o sovd_dry.json
```
exit 0, no file written. Without `--variant-qualifier`: "--variant-qualifier is required", exit 1.

```
candelastudio-se export-dext --dry-run -i Vector_SOVD_25.cddt --include-sovd-data true -o dext_dry.arxml
```
exit 0. `--include-sovd-data` takes a value: without `true` the line fails with "--output-file is required", exit 1.

Options: `candelastudio-se export-sovd --help`. The OpenAPI resource paths come from the ECU qualifier and the ECU attributes `SOVD_Entity_Type` and `SOVD_Parent_Entity_Path`. A route read from the template is therefore only a pattern: the published path of a resource is the one in the OpenAPI file exported for the intended variant. DEXT content questions belong to `candela-autosar`.
