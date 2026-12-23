# Problems, rejects, rules the tools do not check

## As the user says it

| User says | Cause | What to do |
|---|---|---|
| "I changed the DID and it changed in every variant." | The instance is shared. | Read `Shared with:` first, ask "all variants or only this one", write with `writeThrough` or `targetVariantOnly` (E6). |
| "My new DID is missing in the A sample." | A `Create:` writes into one variant only. | Share it into each variant that needs it: `Variants:` with `Referenced From` (E3). |
| "It is greyed out, I cannot edit or delete it." | Template authorization (required, primary or secondary properties not modifiable), or a locked variant. | `read_cdd fileName=<cdd> regex="Qualifier: <Qualifier>" entityTypes=["Dids"] depths=["Authorization"]` (or the entity type of the locked object) and name the flag. Expert View lifts the flags; ask before using it. A variant lock must be removed in the editor. |
| "I added a text and the other texts are gone." | `Text Mappings:` is replaced as a whole block. | Read the type uncapped, send every row (E4). |
| "I renamed it, but code and CAPL use the old name." | Qualifier and Shortcut Qualifier are separate fields. | Offer the qualifier rename as a second call: [rename-delete.md](rename-delete.md). |
| "I cannot delete this data type." | It is still referenced. | `read_cdd referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`, then retype or remove those rows. |
| "The identifier is refused." | In use in the variant, or outside the values the class template allows. | Pick a free one, or omit `Id` for the next free value. |
| "Where is this used?" | References are not shown at the object. | `read_cdd referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]` (E7, E8). |
| "The new DTC is in all variants." / "The new DTC is missing in the other variants." | A create in a fault memory with `Shared with:` writes through to every sharing variant; one without it keeps the DTC in the variant written. | Read `Shared with:` of the fault memory first and say which variants get the DTC; for one variant only in a shared fault memory, ask before unsharing it (E5). |
| "Do I edit the .cdd or the .cddt?" | Template data lives in both, editable in Expert View only. | Edit the document; a new template arrives through Template Data Upgrade. |
| "The search finds nothing." | `grep_cdds` matches stored names and texts. | Search for the name or text, then `read_cdd` the hit. |

## Reject codes

| Code | In author words |
|---|---|
| `INVALID_REQUEST` naming `sharedInstanceMode` | The entity is shared; ask the user which variants, then pass the mode. |
| `LOCKED_BY_RIGHTS` | The template forbids this in Standard View. |
| `DELETE_BLOCKED_REFERENCED` | Something still uses it; list the referrers. |
| `UNSHARE_BLOCKED` | Probably the onion rule: an instance that uses this DID is shared more widely ([variants.md](variants.md)). |
| `INVALID_VALUE` | The value is taken or not allowed, for example an identifier. |
| `UNKNOWN_KEY` | The key is not in the grammar; check `guidanceFor`. A modify is the section key at top level, with no wrapper. |

## Rules to keep yourself

The tools accept writes the consistency check would flag later.

- Bit-sized or unaligned data objects go into a bit field. A 1-bit row at the top level of a telegram table was accepted by `write_cdd`.
- A DID used only in snapshot data is a deactivated DID instance. `Create:` does not take `Activated`; set it in a second call.
- Some documents demand that every DTC is a reference into the DTC Pool; a create then needs `Pool: reference`.
- Text tables with ranges or repeated texts need an inverse value, or the reverse conversion is ambiguous.
- Snapshot data are not part of a DTC: copying a DTC leaves them behind.
- Constant and default values belong to the data object (`Constant Value`, `Default Value`), not to the data type.
