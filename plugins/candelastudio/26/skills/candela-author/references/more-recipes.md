# Sessions, attributes, revision, template takeover

Each recipe starts with `use_candela` and `write_cdd fileName=<cdd> guidanceFor=<section>`.

## A new session or security level

The editor's wizard creates three things together; `write_cdd` needs one write each:

1. The instance and the state, in the Base Variant: `Create:` under `Other Services` with `Diagnostic Class: Sessions` (address the class by `Diagnostic Class`), `Name` and `Id`, and under `State Groups:` the group `Qualifier: Session` with the new state in `States:`. With `Id: 0x40`: `Created Other Services: EOL_Session; State Groups: EOL.`, service `Start (10 40)`.
2. The other variants do not have the instance yet (`No matches in: Other Services (scope: Variant 'A Sample'; 1 match outside scope: Base_Variant)`). Share it as in [create.md](create.md): `Variants:` with `Other Services: [{Qualifier: EOL_Session, Supported: yes, Referenced From: Base_Variant}]` per variant.
3. The new state arrives on every service of every variant as `Executable: yes` without `To State`. So set three things, from the transitions the user named (the editor's best-practice set is on `15-procedures/state-dependency/how-to-create-a-new-session`):
   - Entry: on the new `Start` row, `Executable: no` in the states that shall refuse it, `To State` the new state where it is allowed; `sharedInstanceMode=writeThrough` for the shared instance.
   - Exit: the `Start` rows of the existing sessions get their `To State` for the new state. These instances belong to each variant: write once in the Base Variant and once per `variantName`.
   - Services: where the session it shall mirror says `Executable: no` (in the ABS example the four Software Update services in Extended), set the new state to `no` too.

Done when a read with `depths=["StateInfo"]` in every variant shows the entry, the exits and, service by service, the same column as the mirrored session. Say in the answer that the state was rolled out executable everywhere and which rows you restricted.

## Attributes

Attributes carry values that later tools read. Read the definitions with `depths=["Attributes"]`, then write `Attributes:` rows with `Name` and `Value`. Set the value the user names. What a value means for AUTOSAR code generation is the candela-autosar skill's question. To find an attribute's meaning, `search_help` with its name.

## Revision entry and finishing

1. Get the timestamp with `get_local_time` for the `Modified` key, and write the revision entry per `guidanceFor="Revision History"`.
   A document without authors refuses the entry: `NO_USABLE_AUTHOR` `this document carries no authors`. Create the author in the same patch, and read the result with `entityTypes=["RevisionHistory"] depths=["Data"]`:
   ```yaml
   Create:
     Authors:
       - Shortcut: ABE
         First Name: Anna
         Last Name: Berg
         Company: ACME Brakes GmbH
     Revision History:
       - Modified: 2026-12-14 16:41:31+01:00
         Label: "1.1"
         Author: ABE
         Modification: "Data type Direction of rotation (2 Bit): text 'standstill' added for value 3"
   ```
   `Created Authors: ABE; Revision History: 2026-12-14 16:41:31+01:00.` The shortcut is your choice; name it in the answer.
2. `compare_cdd` the original against the last `tempPath` and summarise the differences for the user.
3. Hand over: the user runs `mode=review` on the last prepare and accepts the change in CompareView. Then remind them to run the consistency check in the editor: its errors block exports, and these tools do not run it.

## Take over a new template or central data

Template Data Upgrade and Document Data Upgrade run in the editor or on the command line only. Explain what they do (`30-features/document-upgrade/introduction`) and edit the `.cdd`, never the `.cddt`.
