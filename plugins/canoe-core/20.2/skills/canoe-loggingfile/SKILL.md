---
name: canoe-loggingfile
description: 'Inspect, discover, and analyze CANoe logging file contents (BLF/MF4/ASC/PCAP/PCAPNG/GLX/TTL/CLF/KME/VSB): metadata, databases, message-/signal-inventory, top messages/channels, values/patterns, and traffic/anomaly summaries. Use whenever the user asks anything about what a logging file contains. Delegates conversion/filtering/time-slicing to canoe-loggingfile-conversion.'
argument-hint: 'Describe what you want to know about a logging file (metadata/databases, messages/signals, or an interpreted summary), or that you want to convert/extract one.'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Logging File

Single entry point for logging file work. Discovery, inventory, and interpreted analysis/summarization are handled directly by this skill, at whatever depth the request calls for. Conversion/filtering/extraction is a separate, artifact-producing operation handled by the `canoe-loggingfile-conversion` skill — this skill never calls `ExecuteConverterOperation(CANwNet::OperationType::Convert)` itself, only `Scan`.

If the request is pure conversion/extraction with no analysis needed ("convert this BLF to MF4", "extract CAN channel 1 between these timestamps"), delegate directly to `canoe-loggingfile-conversion`, report what was produced, and skip the rest of this skill. Otherwise, work through the flow below. Run mostly autonomously; only ask a targeted question when scope is genuinely ambiguous or the log is very large/noisy with no reasonable default narrowing strategy. Keep processing bounded on the first pass: row-wise analysis is valid, but avoid repeated scans, conversions, or broad reprocessing unless the initial result leaves a concrete ambiguity.

## Discovery Sequence

1. **Quick glance**: for all non-ASC sources, call `GetStatisticsAndMetadata` for high-level file info — size, capture timestamp, databases used, duration, event count, message frequency, time range. This call has no prerequisites; for ASC sources it returns an error, so skip it and go straight to converter-based discovery below. Report what you found and use it to gauge whether the user wants deeper inspection.

2. **Database check**: If messages/signals or an interpreted summary are wanted, do the fuller preflight: confirm a `.cfg` is loaded (`CANoe_Configuration_Manage(action: GetStatus, path: "")`; if missing, ask for a path and load it after confirmation — never load a `.cfg` without explicit confirmation). From the metadata gathered above, identify the databases the file needs and check they're loaded. If any are missing, search the workspace for matching database files (`.dbc`, `.arxml`, `.xml`, `.ldf`, `.fibex`), suggest paths, and only add them via `CANoe_Configuration_Execute` → `AddDatabase` after explicit confirmation (search `CANoe_Configuration_GetFunctions` at `Simulation/Networks/<NetworkName>/dataBases` if you need to see what's available) — never load a database without explicit confirmation. Without matching databases, `GetInventoryFromConverter` won't show symbolic names. Do not save the modified configuration without explicit confirmation.

3. **Inventory check**: Add the input file(s) via `SetConverterProperty(CANwNet::ExporterProperty::InputFiles, <file_paths>)` (filenames must be ANSI-only) and call `ExecuteConverterOperation(CANwNet::OperationType::Scan)`, waiting for it to complete — it's a blocking call, and converter calls must never run concurrently. If a measurement is running, `ExecuteConverterOperation` cannot be called — ask whether to stop it, and only stop after confirmation. Then call `GetInventoryFromConverter(CANwNet::InventoryType::Messages)` for the message inventory (names, counts, bus types); skip the `Signals` variant unless a signal-based output format or signal inventory is explicitly wanted, since message inventory is sufficient for frame-based analysis. If the inventory comes back with raw hex CAN IDs instead of symbolic names: databases are missing, if `"CANoe::UnknownSysVar"` entries occur, the logging file contains system varaibles that are not deinfed in the configuration, if it is empty: check using the statistics if the file is empty, if not databases and/or systen variables are missing. If databases and/or systen variables are missing, stop, say so, and ask the user to load the correct databases and `.vsysvar`/`.xml` files (or ask the user to do so). Do not load databases or `.vsysvar`/`.xml` files without confirmation. After that repeate the scan and inventory call, iterate until no more raw hex IDs or unknown system variables are present in the inventory or the user explicitly confirms to continue without. Do not silently ignore the unknown system variables, and do not perform any further analysis until the user responds. Do not save the modified configuration without explicit confirmation.

4. **Report structured summary**: input file path(s), metadata (size, timestamp, duration, required databases), traffic statistics (event count, duration, message frequency), and the message inventory sorted by count (bus types, channel numbers, occurrence counts) — signal inventory only if the target format is signal-based or was explicitly requested. Pure discovery requests ("what databases does this need", "list the messages") stop here; return this as the final report and optionally clear inputs (`SetConverterProperty(CANwNet::ExporterProperty::InputFiles, "")`, no conversion). Requests that want interpretation ("what can you tell me about this file", "find top messages", "summarize anomalies") continue below — but first apply the second confirmation gate: report the discovery findings and ask whether the user wants a scoped ASC extraction using your planned narrowing strategy.

## Confirmation Gates

Both points above where you must stop and ask (cfg/database loading after the quick glance; scoped extraction after discovery) follow the same pattern: ask in a brief, highly visible prompt kept separate from any longer summary — don't bury it — and resume only after explicit confirmation.

## Interpreted Analysis

Once confirmed, decide a first narrowing strategy from the discovery results: pick high-value messages from the inventory, use traffic stats to pick a bus/channel focus, optionally add a time window, and keep the first slice conservative and readable. Plan on ASC as the output format for analysis (frame-based, human-readable); only use a signal-based format (MDF, CSV, MAT, SIG) if signal-level output is specifically needed.

Execute the slice: if filters are used, make sure at least one `Scan` has already run for this input (filters rely on the converter's message inventory, which only `Scan` populates/updates — converting with filters against a stale or missing inventory can set them incorrectly), apply the filter/time settings (a non-empty filter is treated as active), and convert to an ASC slice through the `canoe-loggingfile-conversion` skill — wait for it to finish and tell the user what file was produced. Analyze only that output, not unrelated ASC files sitting in the workspace elsewhere: ASC files this workflow produces carry a `// MCP Tool Filter: ` header comment with the applied filters/time settings as JSON, which is ground truth for what was filtered, and only ASC files you can trace to this run (or ones the user explicitly names) should be trusted. Read the ASC header first for export-format context (e.g. `base dec`, `timestamps absolute`); if payload lines show numeric IDs instead of symbolic names, stop this slice's analysis and ask the user to set CANoe's ASC export representation back to `Symbolic` (there's no MCP tool for this — it's a CANoe UI setting under Options → Windows/Blocks → Logging → Export and Logging Settings) and rerun the conversion.

Summarize what the slice shows: top messages and channels, representative values/patterns, anomalies/spikes/time-correlated events, the parsed filter-header payload (for provenance), and any assumptions or gaps. If the result is too broad or noisy, tighten the filter/time window and rerun silently; if too narrow, relax and rerun — no need to check in for these internal iterations. Stop iterating once findings are stable across two consecutive slices, or a specific event has been localized to a concrete timestamp/byte boundary. Don't produce a structured report for each iteration — only the final one.

Never read a whole logging file into context; narrow with metadata/statistics/inventory/filtering first. Command-line tools (`head`, `tail`, `grep`) on ASC are a last resort when converter tooling can't answer the question — for large files (>200 lines) prefer targeted reads, then command-line tools, then whole-file reads (avoid); for small files, targeted reads, then whole-file, then command-line. Never use command-line tools on local/workspace files just to read them — use the file-reading tools directly.

## Final Report

Produce this once, at the end of a complete interpreted analysis — never repeat it per iteration, and it's not used for pure discovery requests (which stop at the discovery report above):

1. **Analysis Scope** — input files, applied constraints (bus/channel/message/time).
2. **Key Findings** — top messages, top channels, notable values/patterns, potential anomalies.
3. **Method Summary** — filters/time settings applied across all iterations, the parsed `// MCP Tool Filter` header from the final ASC (if present), whether cfg/database checks passed, and what new logging files conversion produced.
4. **Confidence** — confidence level with a brief reason, and any remaining uncertainty or gaps.

## Schema and Tooling Notes

Filter and time-settings payloads sent through `canoe-loggingfile-conversion` must follow `converter_filter_schema.json` and `converter_time_settings_schema.json` (both live in that skill). If bus names from `GetInventoryFromConverter` conflict with the schema's enum values, prefer the `GetInventoryFromConverter` names. If schema and runtime behavior disagree elsewhere, report the mismatch and stick to schema-compliant payloads. Always use the exact names `GetInventoryFromConverter` returns in `NameFilter`. When behavior depends on CANoe UI settings or product-specific semantics (e.g. ASC export representation), check the CANoe documentation search MCP tool and align guidance with what's documented there.

## GetStatisticsAndMetadata - Metadata Content Description
See [metadata_reference.md](metadata_reference.md) for the full XML tag reference (General, Identity, and Channel metadata types).
