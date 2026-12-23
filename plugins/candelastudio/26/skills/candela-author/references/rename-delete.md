# Rename, renumber, delete

## Rename

Changing a Name can regenerate its Qualifier according to the document's naming rule. Generated code uses the Qualifier, and CAPL and ODX use the service's Shortcut Qualifier.

1. Read the object in the requested variant and record its Qualifier and the owners returned by `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`. For a DID also record its ID, service bytes, Shortcut Qualifier and Shortcut Name. If the read shows `Shared with:`, resolve the variant scope as in [variants.md](variants.md).
2. For a display-only rename, address the row by its current Qualifier and put `Keep Qualifiers: [<current qualifier>]` at the **top level of the first prepare patch**, alongside the section containing the new `Name`. See E7 in [examples.md](examples.md).
3. Read the prepared `tempPath` using the original Qualifier. Verify the new Name, the recorded identifiers, and the same referrer chains. Compare the whole original and prepared documents to check the affected variants. Then read the DID by its Qualifier in every other variant and tell the user which variants show the new name and which keep the old one: a DID renamed in Base Variant without `Shared with:` keeps its old name in A, B and C Sample (E7). A snapshot reference can show the new display text while still pointing to the same DID. If an identifier or reference changed unexpectedly, discard that preview and retry from the original.

The answer contains:
- the new Name and the unchanged Qualifier, ID, service bytes, Shortcut Qualifier and Shortcut Name;
- the referrers, the same before and after;
- the name each variant shows, and the offer to rename the others too;
- the `tempPath` to review.

If the user also requests a Qualifier change, prepare it separately on the verified preview with `matchBy=Name`, address the row by its new Name, and send the requested Qualifier. Query referrers by that Qualifier and verify their owners. A change to a DID service's shortcut fields needs its own explicit request.

## Renumber

A new DID identifier must be free in the variant and allowed by the class template, else `INVALID_VALUE`. For a DTC the code is its identity: changing it makes a different DTC, so check with the user that this is what they mean.

## Delete

1. List the referrers with `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`. Report the number of referring rows, their owning entities and the variant of each (E8). Take the count from this list: it names each row once, with the variant it is stored in. A read of another variant also prints the Base Variant's DIDs, so adding up per-variant reads counts the same rows again. A data type that is still referenced refuses deletion with `DELETE_BLOCKED_REFERENCED`. Tell the user the order: migrate each referring row to another data type, or remove it, and only then delete. A referring row that needs a replacement (a DID row typed with the data type) is an open point: touch it after the user said what replaces it. A referrer that only lists the object the user asked to remove (the snapshot data entry of that DID) goes with it: remove the entry, then delete, and name the removed entry in the answer.
2. Read `Shared with:`. A shared instance disappears from every variant that shares it; ask which variants should lose it. See `write_cdd fileName=<cdd> guidanceFor=<section>` for the delete keys.
3. Instances that are required by the template, or required as reference, cannot be deleted in Standard View (`read_cdd fileName=<cdd> regex="Qualifier: <Qualifier>" entityTypes=["Dids"] depths=["Authorization"]`).

The answer contains, for an impact question without a delete:
- the number of referring rows, from the `referencedBy` list;
- their owning entities and the variant of each;
- the order: migrate or remove those rows, then delete.

After a delete, it also contains the re-read showing the entity gone from exactly the variants the user named.

## Cleanup

Unused data types and copies that could be references: compare candidates with `compare_cdd`, list referrers with `read_cdd fileName=<cdd> referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`, and propose the cleanup as a list before writing anything. For a candidate that is still referenced, give its row count and the order from Delete step 1: migrate the rows, then delete.
