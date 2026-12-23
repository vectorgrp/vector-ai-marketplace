# Names for scripts, tool setup, variant identification

## Names a test script needs

Scripts address the ECU, the service and the parameter by **qualifier**, never by name: a qualifier is language independent and has no spaces, a name is language dependent.

1. ECU qualifier: `read_cdd` `entityTypes ["Metadata"]`, `depths ["Data"]`, line `Qualifier:` under `ECU:` (E9: `ABS_ESP`). The test tool can overwrite it; ask what the tester's configuration shows.
2. Service qualifier: `Shortcut Qualifier:` under the service (E1: `Vehicle_Identification_Read`).
3. Parameter qualifier: `Qualifier:` of the row under `Structure [...]`, at depth `Data` (E9: `VIN`, type `ASCII [17]`).
4. Variant qualifier, if the script selects one: from `overview=true`.

Done when the tester has all qualifiers for the call, each with its length and the parameter's bit length.

How they fit together, in the CAPL form the CANoe help shows as `diagRequest Door.SerialNumber_Read req;`: for the example ECU, `diagRequest ABS_ESP.Vehicle_Identification_Read req;`. In VDS the service qualifier goes into `Ecu.CreateRequest`, which returns null for an unknown qualifier; a vTESTstudio diagnostic service command takes the service qualifier and is bound to ECU and variant. Supply the names and this pattern; let the tester confirm them in the tool's symbol list, which is the authority for the exact path of nested parameters.

Checks before handing names over:

- CAPL accepts at most 50 characters per path element; state any qualifier longer than that.
- A parameter longer than 4 bytes needs the `...Raw` CAPL functions or the string form ([edge-cases.md](edge-cases.md)).
- After a new delivery, `compare_cdd` shows renamed qualifiers; each one breaks the scripts that use it.

## Tool setup data

What a tester configures from the description, and where it is:

| Setting | Read |
|---|---|
| ECU qualifier, target groups, languages | `["Metadata"]`, depth `Data` (E9: Development, Manufacturing, Service; en-US) |
| Variants, default variant | `overview=true` |
| CAN IDs, P2 and S3 timings, tester present | `["CommunicationParameters"]` |
| Sessions and security levels | `["States"]` |

CANoe and Indigo can override the description's communication parameters. When the ECU does not answer, compare both.

## Variant identification

Trigger: "which variant is my ECU", "the tester picked the wrong variant", "variant identification does not start".

1. List the variants with `overview=true`.
2. Read each with `entityTypes ["Variants"]`, its `variantName`, `depths ["Data"]`: the identifying patterns and the DID they point to.
3. Compare two variants with `compare_cdd` on `"entityTypeA": "Variants"` (E6: A sample identifies by software version 0.0.1, C sample by 1.0.0).

Done when the answer names the identifying DID, the expected value per variant, and which variant the tester's ECU answer matches. A description with no identifying patterns cannot start automatic identification; the tester then selects the variant by hand. See `30-features/variant/variant-identification`.
