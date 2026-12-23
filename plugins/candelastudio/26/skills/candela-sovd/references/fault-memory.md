# SOVD fault memory: faults, events, snapshot data

New in CANdelaStudio 26. A fault memory over SOVD is an SOVD instance of class type Fault Memory (`Spec: sovdFaultMemory`, singleton) with generated, fixed methods. Its DTCs are local: no DTC pool. In SOVD words each DTC is one fault of the `faults` collection (ASAM SOVD V1.0.0, 7.5).

## One fault memory type per variant

A variant must not hold active UDS and active SOVD fault memories (consistency rule SOVD-FMT-001, error). The Vector SOVD 26 template ships its one UDS fault memory service, `PrimaryFaultMemory`, with `Activated: no`, next to the SOVD fault memory. The conflict appears when someone activates a UDS fault memory, or brings SOVD into a UDS document whose fault memories are active. Read `Activated:` of every fault memory service before you answer: `read_cdd fileName=<cdd> regex="" entityTypes=["FaultMemoryServices"] depths=[]`. The MCP tools accept such a write without a word: a prepare with `Fault Memory Services: [{Qualifier: PrimaryFaultMemory, Activated: yes}]` on the 26 template answered `Modified Fault Memory Services: PrimaryFaultMemory.` On a document from an earlier template with two active UDS fault memories, the editor's consistency check logged:

```
E: SOVD-FMT-001 Variant 'Base_Variant' contains both UDS Fault Memories 'PrimaryFaultMemory, User_Defined_Fault_Memory_1' and SOVD Fault Memories 'SOVD_Fault_Memory'. One variant must contain only one type.
```

Tell the user, ask, and on a yes deactivate the UDS ones in the same session; in that document this cleared the error:

```yaml
Fault Memory Services: [{Qualifier: PrimaryFaultMemory, Activated: no}, {Qualifier: User_Defined_Fault_Memory_1, Activated: no}]
```

Fault identifiers must be unique across the SOVD fault memories of a variant (SOVD-FID-001, warning). `write_cdd` accepts one DTC number in two fault memories when it comes in two patches; only one patch with both is refused (`QUALIFIER_COLLISION`). Check by reading.

## Steps

1. `use_candela`; `write_cdd fileName=<cdd> guidanceFor="Fault Memory"` for the grammar.
2. Check for the SOVD fault memory: `read_cdd fileName=<cdd> regex="Spec: sovdFaultMemory" entityTypes=["SovdInstances"] depths=[]`. The 26 template has it, as instance `Fault Memory`. Without one, ask for Expert View, then create the class template (`Spec: sovdFaultMemory`, `Singleton: true`) and support it in the variant; the singleton instance appears with the class.
3. Create the DTCs in a block headed by the SOVD fault memory instance's Name, with `DTC Hex` and `Error Text`. While the variant has a UDS primary fault memory, active or not, the header `Fault Memory:` addresses that one; if the SOVD instance is named `Fault Memory`, rename it first, for example to `SOVD Fault Memory` (E7).
4. Create events in `Events:`, each with `DTC:` and a debounce algorithm. `Failed Threshold` of `TimeBased` is in milliseconds.
5. Read the snapshot records first; the 26 template brings 0x01 and 0x02. Create a new one with `Protocol: sovd` on the row `Fault Memory Instance: <instance Name>`.
6. Reference snapshot data. A row is a mapping with a `Path`, never a bare Name or Qualifier:
   `Path: qpath:/<variant qualifier>/<SOVD class qualifier>/<instance qualifier>`.
   Only data instances qualify (identData, currentData, storedData, sysInfo or non-standard). Common data sits on the fault memory row; DTC-specific data needs `Individual SOVD Snapshot Data Source: specific`.
7. Read `Activated:` of the UDS fault memory services; resolve SOVD-FMT-001 as above, after asking.
8. Re-read: `read_cdd fileName=<cdd> regex="Fault Memory Instance: SOVD Fault Memory" entityTypes=["DTCs"] depths=["Data"]`.

Done when the read-back shows each DTC with `DTC Spec: SovdDtc`, its `Mapped Events`, its snapshot records with `To Store: yes`, the snapshot paths, and the UDS fault memories are deactivated or the user decided otherwise. Full calls: [examples.md](examples.md) E7.

## Pitfalls

- A block headed `Fault Memory:` addresses the UDS primary memory, also when it is deactivated and also when the SOVD instance is named `Fault Memory`: the DTC is created there with `DTC Spec: 24bit`. Head the block with the SOVD instance's own Name.
- `QUALIFIER_COLLISION` "Number '1' already exists in 'Snapshot Records' of this Fault Memory": the record exists; change it under a Modify section.
- `PARSE_ERROR` "each 'Common SOVD Snapshot Data' entry must be a mapping": a bare name was sent.
- `UNRESOLVED_QUALIFIER` "no SOVD instance with Path 'Supply_Voltage' a snapshot data set can reference in this variant ...": a qualifier was sent as Path; use the `qpath:` form.
- The read prints `Fault Memory Kind: primary` for a UDS fault memory and no kind for the SOVD one.
- Saving down from 26 drops the SOVD fault memory.
