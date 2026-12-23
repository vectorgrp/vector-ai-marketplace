# Handing a finding to the author

This skill does not change the description. When the tester asks for a change ("set the divisor to 10", "activate the yaw rate DID in the A sample", "add DID 0xF1A0"), or a finding shows the description is wrong or incomplete, write a handover note and pass it to the `candela-author` skill.

The note holds:

- **Finding**: what is wrong, in the tester's words and in CANdela terms, such as "Wheel voltage shows 12.5 V for raw 0xC8, the ECU specification says 20 V; Data Type `Voltage_1_Byte` has `Computation: 1 / 16 * x + 0`".
- **Evidence**: the `read_cdd` or `compare_cdd` call and the lines of its output that show it, and the ECU's actual bytes if the tester has them.
- **Reach**: every place the change touches, from `read_cdd referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]` on the data type or object (E7: 16 parameters in 7 DIDs share `Voltage_1_Byte`), and the variants affected.
- **Wanted state**: what the tester expects, if they know it.

Done when the author can act on the note without asking the tester again.

Other handovers:

- DEXT, ARXML, `DcmDspData` and other AUTOSAR questions: `candela-autosar`.
- Exports, conversions or comparisons in batch or CI: `candela-server-automation`.
- A neutral question about CANdela itself ("what is a DID in CANdela?"): `candela-author`.
