# Author glossary

The author speaks CANdela, so most rows are definitions plus the handle. The terms that surprise even authors come first.

| Author says | CANdela term | Meaning | MCP handle |
|---|---|---|---|
| use case, folder | Diagnostic Class, Class Template | A use case such as Measurements; the class is its per-variant folder | `Diagnostic Class Template:` on a create; `entityTypes` ClassTemplates |
| conversion, formula | Data Type | Length plus raw-to-physical conversion, document-wide | section `Data Types:` |
| linear, scaling | Linear Data Type | `Computation: Factor / Divisor * x + Offset`; the divisor sets the decimal places | `Type: Linear Data Type`, `Factor`, `Divisor`, `Offset`, `Unit` |
| enum, state table | Text Table | Raw values or ranges mapped to texts; ranges or repeated texts need an inverse value | `Text Mappings:` rows `Start`, `End`, `Assigned Text` |
| plain value, string | Raw Value (Identity) | No conversion | `Type:` token, see `guidanceFor="Data Types"` |
| DID | Diagnostic Instance of a DID class template | The DID list is a view on these instances | section `DIDs:`, key `Id` |
| instance | Diagnostic Instance | Container for services and data inside a class | `entityTypes` Dids, IOControls, Routines, FaultMemoryServices, OtherServices |
| service name for testers | Shortcut Qualifier | Variant-unique service name used in CAPL and ODX | `Services:` rows, `Shortcut Qualifier` |
| layout, byte positions | Telegram Table | Ordered rows of a request or response; position follows from row order | `Structure [Data]:` rows; `replaceScope='DIDs/Structure [Data]'` to add, drop, reorder |
| parameter, signal | Data Object | One named row of a telegram table | row keys `Type`, `Name`, `Constant Value`, `Default Value` |
| bits, flags | Bit field | Wrapper row for bit-sized or unaligned data objects | row marked `# bit field`, nested `Rows:` |
| identifier, code name | Qualifier | Restricted-character identifier; variable name in generated code; the address of every patch entry | `Qualifier:`; rename with `matchBy=name` |
| sample, variant | Variant | A feature or development state of the ECU | `variantName`; empty is the Base Variant |
| common part | Base Variant (Common Diagnostics) | The first variant; how it is used is project policy | `variantName` empty |
| shared, linked | Reference | One instance in several variants; a change shows in all | `Shared with:` line; `Referenced From`; `sharedInstanceMode=writeThrough` |
| copy, own version | Replace Reference with Copy | Breaks the sharing for one variant | `sharedInstanceMode=targetVariantOnly` |
| pool, template library | Library | Variant-like pool of reusable instances | `libraryName`; `entityTypes` Libraries |
| trouble code | DTC, Error Text, DTC Properties | The code, its text, template-defined extra fields | section `Fault Memory:`, `DTC Hex`, `Error Text`, `Record Items:` |
| central DTC list | DTC Pool | List that variants reference | `DtcPool:` (read only); `Pool: reference` on a create |
| freeze frame | Snapshot Record, Snapshot Data | Records and the DIDs stored in them | `Snapshot Records:`, `Common/Individual UDS Snapshot Data:` |
| counters, statistics | Extended Data Record | Statistics records of a DTC | `Extended Data Record:` |
| session, security level | State Group, State | Session and security model; services depend on states | `entityTypes` States; section `State Groups:`; depth `StateInfo` |
| property value | Attribute | A value at an object, read by later tools | depth `Attributes`; `Attributes:` Name/Value rows |
| property definition | Default Attribute | The attribute's definition in the template | depth `Attributes` |
| greyed out, read only | Authorization | Template flags that limit Standard View | depth `Authorization`; reject `LOCKED_BY_RIGHTS` |
| admin view | Expert View | View that ignores the authorization flags | `expertView` |
| change log | Revision History, Author | Release entries and their author records | `entityTypes` RevisionHistory; `Modified` from `get_local_time` |
