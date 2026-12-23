---
name: configure-diva-dtc-stimuli
description: Use when DTC stimuli (set and reset criteria) of the project open in CANoe.DiVa should be configured automatically through the DiVa MCP server — learns from already configured DTCs, evaluates candidates derived from the Failure Type Byte (FTB) against the DTC description, network databases (DBC/ARXML/LIN), system variables and VT-System templates, skips unclear or duplicate fault causes and writes all configurations in one batch. A DTC stimulus describes how to reproduce the fault that sets a DTC during testing. Trigger when the user asks to configure or set DTC stimuli or DTC set/reset criteria for all, some or one DTC ("configure the DTC stimuli", "set the set criteria for DTC 0x…", "configure DTC stimuli for all unconfigured DTCs").
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Configure DTC Stimuli via the DiVa MCP Server

A DTC stimulus describes **how** to reproduce the fault that sets a DTC during testing. It is not
a free choice: describe how the ECU most likely detects the fault — or leave the DTC
unconfigured. A wrong stimulus is worse than none.

## When to use

- All unconfigured DTCs (the scope of the DiVa MCP prompt), or a single DTC —
  `GetDTCStimulusCandidates` also accepts one hex ID.
- A subset named by the user (e.g. only network DTCs, only the DTCs of one sensor): get the
  candidates with `all` and keep only the DTCs of that subset in all further steps.

## Working with the user

- **Write only on explicit request.** Configure stimuli only when the user explicitly asks to
  configure or set them. If the user only asks which stimuli would fit, answer with the evaluation
  (steps 1–4) and do not write.
- **Plan only on request.** If the user asks to see a plan first, show the planned rows (and the
  skipped DTCs with reason) after step 4 and wait for approval; otherwise apply directly.
- **Tell the user to activate the DTCs.** Configuring a stimulus does not activate the DTC. In the
  summary, point out that the configured DTCs must be explicitly activated by the user in DiVa
  before they are used.

## Prerequisites

- DiVa MCP tools available (see `use-diva-mcp-server`), project with DTCs open.
- Before calling a DiVa MCP tool, read its description and parameter descriptions provided by
  the server — they define inputs, defaults and outputs.
- Read [stimulus-rules.md](stimulus-rules.md) first — stimulus classes, FTB mapping, values,
  when not to configure.
- The same workflow is available as the DiVa MCP prompt `Configure_DTC_Stimuli`.

## Steps

1. **Understand the project.** `GetDTCConfigurationStatus` lists configured DTCs (learning
   examples) and unconfigured DTCs; `GetStimulusTypes` lists the available stimulus classes.
   From the configured DTCs learn which class goes with which kind of DTC (`FTBHex`), which
   signals with which descriptions, and which values, monitors and times are used.
2. **Get candidates.** `GetDTCStimulusCandidates` with `all` (or one hex ID): max 5 per DTC,
   with StimulusClass, Signal, ElementType, Comment, Unit, Min/Max, Confidence, SiblingCount,
   MatchReason. The StimulusClass is already derived from the FTB — trust it.
3. **Evaluate each DTC** with the first approach that works. Only Rx elements qualify, and the
   candidate rows carry no direction. Check signal candidates with `SearchBusSignals` (returns the
   direction) or `GetBusSignalDetails` (full metadata). Check message and node candidates in
   resource `GetBusSignals` (Direction, SenderNode) — read it at most once and only to verify
   candidates, never to search for signals.
   1. **Accept** a `High` candidate whose Comment/Unit/Name semantically matches the DTC
      description. `MatchReason` starting with `DiVa heuristic` = proven built-in heuristic,
      highest priority. Verify ElementType vs. class (SignalImplausible → Signal,
      SignalMissing → Message, NodeMissing → Node) and cross-check with the learning examples.
   2. **Validate** `Medium` candidates: ElementType fits the class (mandatory); Comment relates
      to the description (possibly another language); Unit fits the fault type (V, Ohm, …); a
      configured DTC with similar description uses a similar signal; `SiblingCount=1` = only
      signal of its parent message/node, unambiguous — `>1` = choose by Comment/Unit/context or
      skip.
   3. **Reuse** signal and class of a configured DTC with similar description or attributes
      (no further tool calls).
   4. **Search** — last resort: `SearchBusSignals` / `SearchSystemVariables` with short generic
      terms (3–4 chars) from the DTC description.
   5. **Skip** and record the reason.
4. **Check uniqueness** of all planned rows: if two or more DTCs would get the same
   StimulusClass + Signal + SetValue, configure **none** of them and report all as "skipped due
   to duplicate fault cause". Exception: same signal, opposite fault directions (too high / too
   low) with different SetValue. When in doubt, skip.
5. **Apply in one batch.** All rows into one CSV
   `DtcIdHex,StimulusClass,Signal,SetValue,ResetValue,Monitor,TimeMs,VTTemplateName`
   (values per [stimulus-rules.md](stimulus-rules.md)), then one `ConfigureDTCStimuliBatch`
   call. Already configured DTCs are skipped by the tool.
6. **Summarize**: configured DTCs, skipped DTCs with reason, failures from the batch summary —
   and the reminder that the configured DTCs still have to be activated in DiVa.

## Notes

- Never load the full signal list (resource `GetBusSignals`) to search for signals — only to
  verify candidates (step 3). Never configure DTCs one by one.
- Additional stimulus on an already configured DTC: `AddDTCStimulus` (returns the stimulus ID)
  → `SetDTCStimulusCriteria`.
- Undo: `RemoveDTCStimulus` or `RemoveAllAIDTCStimuli` (ask the user first) — see
  `use-diva-mcp-server`.
