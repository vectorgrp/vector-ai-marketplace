# Generation failure triage (Level 3)

Load this only when the console summary shows the BSW/RTE generation step
("Build step 1") as `Failed`. Level 1 has no `GenerateRte` / `GenerateBsw`;
its DaVinci log (see `make.md`) only goes into the report. This file gives
the order of checks. It never edits generated files or DaVinci project
data (SKILL.md rule 2). Report and stop.

## Order

1. **Rule out the `CpuType` mismatch first** (`make.md`, "Reading the outcome").
   It aborts around step 1 and leaves the generation logs clean.
   `MCP search (vVIRTUALtarget): "is currently set to"`
2. **Read the log the summary names.** `Log\GenerateAll.log` first (short),
   `Log\DVCfgCmd.log` for the full trace. The console `Error|` lines are only a
   summary.
   `MCP search (vVIRTUALtarget): "GenerateAll.log", "DVCfgCmd.log"`
3. **Derived project:** a missing upper-layer header is not a generation
   failure. Never add `GenerateRte` / `GenerateBsw` (`derived-integration.md`).

## Stop

Report the failing generator names, the first `[Error]` text, and the absolute
paths of `GenerateAll.log` and the captured console file. An error inside a
DaVinci generator or generated code is not fixable here: point to Vector support
(SKILL.md rule 7). Do not guess a cause that the log does not show.
