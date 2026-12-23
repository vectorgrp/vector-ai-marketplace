# Variants

An instance is either shared between variants (a reference: one change shows in all) or a copy. Every read prints `Shared with:` for a shared one. Start with `write_cdd fileName=<cdd> guidanceFor="Variants"`.

## Put an instance into other variants

A `Create:` writes into one variant only; the editor would have offered to insert a new Base Variant instance into the extended variants. Ask which variants need it, then add a `Variants:` entry per variant with the instance's `Qualifier`, `Supported: yes` and `Referenced From: Base_Variant` (E3 in [examples.md](examples.md)). Read it back with `variantName=<variant>`.

## Change one variant only

That is Replace Reference with Copy: write with `variantName=<variant> sharedInstanceMode=targetVariantOnly` (E6). The other variants keep sharing among themselves. An instance required as reference by the template cannot be turned into a copy.

## Onion rule

A DID must be shared in at least those variants in which an instance that uses it is shared, for example a Fault Memory with that DID in its snapshot data. When an unshare is refused with `UNSHARE_BLOCKED`, look for such a user of the DID with `read_cdd referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]`.

## Locked variants

A locked variant refuses edits, in Expert View too, and write-protects the data types and DIDs it uses. The lock must be removed in the editor first; tell the user which variant holds the lock.

## Base Variant

How the Base Variant is used (common subset, latest state, data pool) is the project's policy: ask before moving content into it. Making an extended variant the Base Variant (`Base Variant: yes`) irretrievably deletes the previous Common Diagnostics: state that, and write it only after an explicit yes.

## Libraries

A library is a variant-like pool of reusable instances; address it with `libraryName`. Instances are shared from it like from a variant.

Help: `30-features/variant/variant`, `30-features/variant/base-variant`, `30-features/variant/lock-variant`, `30-features/library/library`, `15-procedures/variant/how-to-manage-variants-mid-and-high-in-one-document`.
