---
name: canoe-medtech-loggingfile-conversion
description: 'Run logging file conversions. Input formats: ASC, BLF, MF4, PCAP, PCAPNG, GLX, TTL, CLF, KME, VSB (frame-based or frame parts of mixed files). Output formats: ASC, BLF, CSV, MAT, MF4, MDF, PCAP, PCAPNG, SIG. Supports n->n or n->1 workflows with optional filters and time settings; all outputs in an n->n run must use the same file format.'
argument-hint: 'Describe input/output logging file(s), desired output or format, and optional narrowing by bus types/messages/channels/number of occurence/time intervals.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Logging File Conversion

Use this skill for all logging file conversion or filter operations: plain format conversion, filtered conversion, time-sliced conversion, and scoped extraction by bus type/message/channel/time interval. It's also used by the `canoe-medtech-loggingfile` skill to generate focused, human-/AI-readable ASC slices for deeper analysis.

Supported inputs: ASC, BLF, MF4, PCAP, PCAPNG, GLX, TTL, CLF, KME, VSB (frame-based, or the frame parts of mixed files). Supported outputs: frame-based (ASC, BLF, MF4, PCAP, PCAPNG) or signal-based (MDF, CSV, MAT, SIG). A run can be `n -> n` (multiple inputs to multiple outputs, all the same output format) or `n -> 1` (merged into one output); `n -> m` with `n != m` and `m > 1` is not supported. Input/output filenames must be ANSI-only.

## Format Notes

`.mdf`/`.mf4` are the same underlying format but the file ending controls output shape: use `.mf4` for frame-based output (the default) and `.mdf` for signal-based output. As an input, a `.mdf` file is treated as signal-based and won't be accepted.

For ASC outputs, the applied filter/time settings are written as a comment in the file header. For BLF outputs, the same settings are written as metadata in the identity section under "MCP Tool Settings" and can be read back via `GetStatisticsAndMetadata` on the output file.

If CANoe MedTech's global ASC export setting isn't `Symbolic`, the produced ASC will carry numeric message IDs instead of symbolic names — that's set under CANoe MedTech Options → Windows/Blocks → Logging → Export and Logging Settings → Settings... → ASCII Settings → Representation, and there's no MCP tool to read or change it; if you see numeric IDs, tell the user to fix the setting and re-run.

If no output file is given but a format is, derive the output name from the input name and target format, in the same folder as the input. If neither file nor format is given, `ExecuteConverterOperation(CANwNet::OperationType::Convert)` errors instead of producing anything. If the destination already exists, rename the output (`_2`, `_3`, ...) and retry.

`PCAPNG` output requires at least one Ethernet frame in the source; without one, no `.pcapng` file is produced. `SIG` output requires exactly one signal selected via `NameFilter` — zero or more than one causes the conversion to fail.

## Filters and Time Settings

Filter payloads must follow [converter_filter_schema.json](converter_filter_schema.json); time-settings payloads must follow [converter_time_settings_schema.json](converter_time_settings_schema.json). If a non-empty filter is set, `ExecuteConverterOperation(CANwNet::OperationType::Scan)` must run first (with the correct inputs) to load available messages/signals — otherwise the output will be empty or wrong.

- **NameFilter** — pass/block by message name (frame-based outputs) or signal name (signal-based outputs). Elements must match `GetInventoryFromConverter` names exactly. Message-based filtering only applies to frame-based outputs, signal-based filtering only to signal-based outputs. For `SIG` output, `FilterElements` must contain exactly one signal name.
- **CountFilter** — keep messages/signals occurring less (`kLess`), equal (`kEqual`), or more (`kLarger`) often than a `ComparisonValue`. E.g. `kLarger` + `1000` keeps only messages/signals occurring more than 1000 times.
- **BusFilter** — pass/block by bus type. Signals from `GetInventoryFromConverter("Signals")` never carry bus-type info, so for signal-based outputs this always falls to the filter's default (block-filters pass everything, pass-filters block everything). `FilterElements` must use the schema's enum values. `GetInventoryFromConverter` reports some bus types with a different name; map them before using them in a filter, otherwise `SetConverterProperty` rejects the filter with `Invalid Bus-Type`:

  | `GetInventoryFromConverter` | `BusFilter` |
  |---|---|
  | `Eth` | `Ethernet` |
  | `Ath` | `Wlan` |
  | `K-Line` | `KLine` |
  | `SENT` | `Sent` |
  | `Psi5` | `PSI5` |
  | `UART` | `kBtUART` |

  All other bus names are identical in both. The value `SetConverterProperty` returns after setting the filter, and the `MCP Tool Settings` in ASC/BLF outputs, show the `GetInventoryFromConverter` names (`["Ethernet"]` comes back as `["Eth"]`); that is expected. Bus names read back from applied settings must be mapped through this table again before they go into a new filter.
- **ChannelNrFilter** — pass/block by channel number. Same caveat as BusFilter: signals never carry channel-number info, so signal-based outputs always get the default operation.

More generally: if a message/signal doesn't have a property one of the sub-filters checks, the filter's default applies (pass for block-filters, block for pass-filters) — this can only happen for BusFilter and ChannelNrFilter.

## Conversion Sequence

1. **Preflight.** Confirm a `.cfg` is loaded (`Configuration_Manage(action: GetStatus, path: "")`); if not, ask for a path and load it after confirmation — never load one without explicit confirmation. Do not proceed without loading a configuration unless you told the user that this can lead to symbolic misinterpretation and the user confirms. For non-ASC inputs, MUST read and follow `canoe-medtech-loggingfile`'s "Quick glance" + "Database check" (its `GetStatisticsAndMetadata` call and database search/confirm/`AddDatabase` flow) rather than reimplementing it — missing databases can break symbolic interpretation and message/signal names in `GetInventoryFromConverter`, and databases must never be added/loaded without explicit confirmation.

2. **Source and destination.** Add inputs via `SetConverterProperty(CANwNet::ExporterProperty::InputFiles, <file_paths>)`, clearing first if the source set is changing. Optionally set explicit outputs via `SetConverterProperty(CANwNet::ExporterProperty::OutputFiles, <file_paths>)`, following the Format Notes naming rules unless overridden; clear outputs whenever the destination set changes or reuse would be ambiguous.

3. **Inventory check** MUST read and follow `canoe-medtech-loggingfile`'s "Inventory check", do not proceed before completing this step with all the iterations required in `canoe-medtech-loggingfile`'s "Inventory check". Always execute the inventory discovery in `canoe-medtech-loggingfile`'s "Inventory check" with parameter `Messages` even if the output is signal-based. If there are databases or system variables missing, the signal inventory might be incomplete.

4. **Discovery.** For signal-based outputs: After successfully completing the Inventory check additionally call `GetInventoryFromConverter` with `Signals` after that to get the names to filter on. Do not call this before all missing databases and system variables were resolved, because the signal list might be incomplete otherwise. Remember `SIG` needs exactly one signal via `NameFilter`. For `PCAPNG` output, also check the inventory has at least one Ethernet-bus message; if not, stop and say no `PCAPNG` can be produced.

5. **Filter and time setup.** Use `SetConverterProperty(CANwNet::ExporterProperty::Filter, <filter_settings>)` and/or `SetConverterProperty(CANwNet::ExporterProperty::TimeSettings, <time_settings>)` to set filter / time settings. If no filter / times settings are required, clear the settings by calling SetConverterProperty with empty value. For `SIG` output: do not proceed without a signal specified by the user. If no signal was specified by the user before, stop here, display a list with all signals contained in the sources and ask which one should be extracted for conversion. Then proceed with setting the name filter accordingly.

6. **Process.** Run `ExecuteConverterOperation(CANwNet::OperationType::Convert)` and wait for it to finish — it's blocking, and converter calls must never run concurrently.

7. **Verify.** Check the return value. Optionally confirm the output exists and looks right without reading the whole file; if scoped extraction was intended, sample the start/end to check the scope matches the requested filters/time window. For internal files, use workspace read tools rather than command-line fallbacks — check path locality before ever falling back to command-line tools.

## Completion Checks

A run is complete when: an appropriate `.cfg` was confirmed loaded (or the user confirmed to proceed without); inputs were added successfully; for non-ASC inputs, database metadata was checked and required databases confirmed loaded (or the user confirmed to proceed without); the output destination was set or intentionally derived; and the process succeeded — optionally verifying the output file exists and, if scoped extraction was requested, its scope.

## GetStatisticsAndMetadata - Metadata Content Description
See [metadata_reference.md](../canoe-medtech-loggingfile/metadata_reference.md) in the `canoe-medtech-loggingfile` skill for the full XML tag reference (General, Identity, and Channel metadata types).
