# Everyday problems and their error codes

Find the user's words or the error code, explain the cause in SOVD terms, then fix.

| The user says | Cause | Fix |
|---|---|---|
| "My data type does not exist, but it is in the list." `UNRESOLVED_REFERENCE` "no data type named 'HexDump (2 Byte)' in the document" or "no data type named 'SOVD String' in the document" | UDS and SOVD data types are two collections; a UDS type in an SOVD row (or the reverse) is refused without naming that reason. | Use or create a type with `Plane: SOVD`; list them with `read_cdd fileName=<cdd> regex="Plane: SOVD" entityTypes=["DataTypes"] depths=[]`. |
| "Add SOVD to my UDS document." `SOVD_NOT_SUPPORTED` "this document does not support SOVD, ..." | The document property "Supports SOVD" is off; `write_cdd` cannot set it. | The user sets it in the editor, or starts from the Vector SOVD template. A UDS ECU behind an adapter needs no SOVD content: [sovd-and-uds.md](sovd-and-uds.md). |
| "I cannot create the instance, the class is unknown." "no SOVD Class 'Live Data' in variant 'Base Variant'; establish class support first with 'Variants' / 'SOVD Classes'" | The variant does not support the class, or the class template is a singleton whose instance has no class. | Support the class in the variant (`Variants:` / `SOVD Classes:`); a singleton's instance appears with it. |
| "There is no table for my parameters." "'ALKConfig' has no 'Structure [Data]' telegram table" | The class template defines no component for the method. | Add components in Expert View, after asking: [extend-template.md](extend-template.md). |
| "I removed the PUT and now data is missing." | Unsupporting deletes the method and every telegram table no other method uses. | Before writing, read the class template's `Shared Proxy Comps:` / `Components:`. `Write_Data` and `Read_Data` share `Data`, so unsupporting `Write_Data` keeps the rows. |
| "It says Required: no, but I cannot remove the method." `INVALID_REQUEST` "'Read_Data' is a required method of ... and cannot be unsupported" | The class template's `Convention: required` decides, not the method's own `Required` flag. | Read `Convention` on the class template row. |
| "I unticked the class and its instances are gone." | Unsupporting an SOVD class removes it with its instances in that variant; `write_cdd` only answers "Modified Variants: ...". | Before unsupporting, list the class's instances and name them to the user. |
| "I cannot set the unit" / "make it 64 bit" / "limit it to 60..100". `NOT_WRITABLE_FIELD` "'Unit' is not writable on a SOVD data type ...", `UNKNOWN_KEY` "unknown field 'Minimum' in 'Create: Data Types'", `NOT_WRITABLE_FIELD` "'Lower Limit' is not writable on a SOVD data type ..." | The kind is fixed at creation; a changed `SOVD Kind` on a Modify is dropped silently. `write_cdd` writes Name, Qualifier, Description, Attributes, enum texts and members only. | Other kind: create a second type and retype the rows. Unit: in the editor. Range: state it in the Description; for whole numbers an `enum_int` with one `Text Mappings` row `Start: 60`, `End: 100` reads back, but it is an enumeration, not a minimum and maximum. A default belongs to the row: `Default Value: 85`. |
| "I added one enum value and the others are gone." | A Modify of `Text Mappings:` replaces the whole set. | Read the type uncapped, send every row. |
| "Which HTTP method and path is this?" | No HTTP method field on the instance; it is the first line of the method `Description`, template text. The path prefix comes from the ECU qualifier and the ECU attributes `SOVD_Entity_Type`, `SOVD_Parent_Entity_Path`. | Answer from the description and say it is template text. |
| "The name is taken." `NAME_COLLISION` | Instance names collide across all SOVD classes of the variant, not only within the class. | Another name, or `conflictPolicy=copy-rename` (made `Copy_of_Supply_Voltage`). |
| "The snapshot does not find my resource." `PARSE_ERROR`, `UNRESOLVED_QUALIFIER`, `QUALIFIER_COLLISION` | Wrong snapshot row form or wrong block heading. | [fault-memory.md](fault-memory.md). |
| "The export is blocked." | Editor consistency check: a required method deactivated; UDS and SOVD fault memories in one variant (SOVD-FMT-001). The MCP tools do not run the check. | Check these by reading; resolve SOVD-FMT-001 as in [fault-memory.md](fault-memory.md). Then run the editor's check (below). |
| `AMBIGUOUS_QUALIFIER` "more than one 'Data Types' entry with Qualifier 'SOVD_String' in scope" | A classic and an SOVD data type share the qualifier. | Address by Name, or rename one. `referencedBy` on that qualifier finds nothing. |
| `An error occurred invoking 'read_cdd'.`, no code | A `referencedBy` call misses `regex=""`, `entityTypes=[]` or `depths=[]`. | Add all three and call again. |
| `LOCKED_BY_RIGHTS` | Template data or `Requirement` needs Expert View. | Ask the user, then repeat with `expertView=true`. |
| `INVALID_REQUEST` "'Supply_Voltage' is shared with A_Sample, so this edit has no default ..." | The instance is shared between variants. | Ask which variants the edit is for, then set `sharedInstanceMode`. |

## The consistency check before an export

The MCP tools do not run it, and `candelastudio-se run-check` did not report SOVD-FMT-001 for a file the editor's check rejects. Give the user the desktop command line; they run it in a Windows command prompt (`cmd.exe`). A POSIX shell such as Git Bash rewrites the `/` switches to paths, and the editor opens with its window:

```
CANdelaStudio.exe /i <cdd> /check 1 /e odx220 /g <log> /q 1
```

Take the verdict from the log: the exit code is the same with and without an error. An error line starts with `E:`, as in [fault-memory.md](fault-memory.md).
