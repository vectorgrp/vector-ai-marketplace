# Edge cases a tester runs into

## Byte and bit positions are derived

`read_cdd` prints parameters in telegram order without byte or bit positions (E2). Positions follow from the bit lengths of the data types.

- A variable-length parameter shifts everything behind it: give positions behind it as relative to its end, not as fixed bytes.
- Inside a bitfield, byte order and the document option "Display most significant bit on top" decide the bit numbering. State a bit position only together with that caveat, and point to `30-features/common-properties/bit-and-byte-positions` and `30-features/document/bit-ordering`.

Mark every position you state as derived.

## Invalid values: CDD and ODX testers disagree

A tester fed from a CDD checks the coded value, one fed from ODX checks the physical value. A coded value outside the conversion range is an error; one inside the range but listed as invalid is shown with a warning (`30-features/data-type/invalid-values`). A text table value without text, such as raw 3 of `Direction of rotation (2 Bit)` in E3, is an error.

## Snapshot and extended data look different in the tester

Test tools receive a generated communication view: a multiplexer on the DTC and text tables named like `DTCSnapshotRecordNumbers All, except FF`, which the document does not contain under that name (`30-features/fault-memory/communication-view`). A DID that is deactivated for requests can still arrive in snapshot data, as a "Fault Memory only" DID.

## A DTC missing in the description can hide an ECU fault

A DTC inspector that reads all supported DTCs falls back to the description's DTC list for the texts; a DTC the description lacks shows without meaning. Check with Recipe 3 before blaming the ECU.

## Constants and NRC lists

A tester does not let the user change a constant in a request and warns when a response carries another value. For NRCs a tester only displays the code: an NRC list at a service documents what to expect, it cannot make a tester flag an NRC as not allowed.

## IO control with a Control Enable Mask Record

Some tools' IO control windows do not support the mask; the console must be used. CANoe sets the mask bits to 0 by default, which tells the ECU not to apply the value (`30-features/data-objects/uds-control-enable-mask-record`).

## Jobs are not run by test tools

Jobs in a CDD are not executed by Indigo or vFlash, and not directly by CANoe (`30-features/job/jobs-in-test-systems`).

## Script function by size

In CAPL, `diagSetParameter` and `diagGetParameter` serve parameters up to 4 bytes; a longer one, or any raw access, needs the `...Raw` functions with a byte array. The bit length of the data type decides which.

## What the tool setting changes

The target group filters the interactive console only, not scripts. A renamed variant breaks vTESTstudio diagnostic commands bound to it; vTESTstudio offers a refactoring for a variant that can no longer be found.

## Search many descriptions

Trigger: "which ECU has this parameter?", a vehicle project with one description per ECU.

1. `grep_cdds` over the descriptions with a name or qualifier fragment such as `Voltage`. It matches names, qualifiers and texts across all variants, not identifiers: `F190|61840` returned "No matches found", while `Voltage` matched.
2. For each file with a hit, `read_cdd` with the matching entity type and `regex "Name: .*Voltage"` to get the identifier, service and bytes (Recipe 1).
3. To find an identifier by number, run `read_cdd` with `regex "Id: 0x...."` on each file, over `["Dids","Iocontrols","Routines"]`.

Done when each hit is named with its file, ECU qualifier, variant and identifier.

Running this every night or over hundreds of files in CI belongs to the `candela-server-automation` skill.
