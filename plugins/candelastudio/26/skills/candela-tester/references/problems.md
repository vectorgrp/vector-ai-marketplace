# From bench symptom to the description

Match the tester's words to a row, read what the row names, and answer with what the description holds. Where the cause is in the description, hand the finding to `candela-author` ([handover.md](handover.md)). Where it is in the tool setup, say so.

| The tester says | Likely cause in the description | Read |
|---|---|---|
| "The tester shows hex instead of a value" | The parameter uses a Raw Value Data Type such as `HexDump (1 Byte)`, which has no conversion | the DID at depth `Data`, then its data type; report the type as the finding |
| "The value is off by a factor", "wrong unit" | Factor, divisor, offset or unit of a Linear Data Type, often changed in a new delivery | `Computation:` of the type; recompute one raw value; `read_cdd referencedBy=<Qualifier> regex="" entityTypes=[] depths=[]` for the other users; `compare_cdd` against the old delivery |
| "The tester shows an error or a warning for a value the ECU really sent" | A coded value outside the conversion range is an error; one inside it but listed as invalid is shown with a warning | limits, `Text Mappings:` and `Invalid Values` of the type |
| "The DID is in the spec but my tester does not offer it" | `Activated: no` in the selected variant, the wrong default variant, the number is an IO control or routine, or the tool has a target group selected and shows only services activated for it | the identifier in all three sections and with each `variantName` (E6, E8); the target groups under `["Metadata"]` |
| "The service I need is not in the description at all" | The description is incomplete or older than the ECU | confirm it is absent in every section and variant (`read_cdd`, `grep_cdds`); the tester can send a raw request meanwhile; hand the gap to the author |
| "My tool cannot load this CDD" | The file comes from a newer CANdelaStudio than the test tool knows | point to the Persistors, the converters for older formats: `30-features/persistors/persistors`; saving in an older format is author work |
| "There is no Fault Memory or Session Control window" | The description holds no fault memory services or no session model | `["FaultMemoryServices"]`, `["States"]` |
| "I get NRC 0x7E, 0x33 or 0x22" | The service is not executable in the current session or security state | Recipe 4: depths `StateInfo`, `NegativeResponseCodes`; name the session to start first |
| "Writing fails although reading works" | The write service has its own state matrix and may be physical only | the Read and Write rows of the DID at depth `StateInfo`, side by side |
| "My script does not find the service or parameter", "CAPL no longer compiles with the new CDD" | The name was used instead of the qualifier, the qualifier changed in the new delivery, or a qualifier exceeds 50 characters | ECU qualifier, `Shortcut Qualifier`, parameter `Qualifier`; `compare_cdd` the deliveries; state the length ([scripts-and-setup.md](scripts-and-setup.md)) |
| "Which data should I see in the snapshot of this DTC?" | Snapshot DIDs are assigned per DTC or come from a default list | Recipe 3 (E4) |
| "The tester picked the wrong variant", "variant identification does not start" | The identifying patterns do not match what the ECU answers, or the description holds none | [scripts-and-setup.md](scripts-and-setup.md), variant identification |
| "The ECU does not answer", "my test runs into a timeout" | CAN IDs or timings in the description differ from the bench; the tool can override them; a test waits for P2 or P2 extended from the description | `["CommunicationParameters"]`; compare with the tester setup |

## When the description is not the cause

Given "the key is not calculated", "the ECU does not answer" or "my response handler is not called" with nothing in the description that explains it, state what the description holds (security levels, communication parameters) and say the rest is tool setup: the bus, the seed and key DLL, the test program. Requests sent from an interactive console and from a script do not see each other's responses, so a handler that is not called is no description fault.
