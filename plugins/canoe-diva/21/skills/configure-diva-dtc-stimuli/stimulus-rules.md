# DTC Stimulus Rules

Rules of the DiVa MCP server for configuring DTC stimuli.

## What a stimulus is

Each DTC describes **one** specific ECU fault; its description should point to the root cause,
because technicians use it to repair the fault. The stimulus must match exactly the physical
phenomenon the DTC describes, and the element must be exactly the one the ECU monitors.

| Part | | Meaning |
|------|-|---------|
| Set criteria | mandatory | How the fault becomes **active** (stop a message, set an implausible value, …) |
| Reset criteria | mandatory | How the fault is **cleared** (resume the message, restore a plausible value, …). Same root cause: same class, signal, monitor and time — only the value differs |
| Monitor | mandatory | How the ECU monitors the fault. Bus messages are cyclic → `Continuous`; other monitors are rare |
| System state | optional | ECU state in which the fault is monitored (e.g. lights on — LED control need not be checked while the lights are off) |

## Rest-bus context

The SUT is the ECU under test; all ECUs communicating with it are simulated. Only what the SUT
**receives** (Rx) can be stopped or manipulated, so only Rx elements are relevant.

Hierarchy: **Node** (ECU) → **Message** (CAN frame / PDU sent by a node) → **Signal** (one data
value within a message).

## Stimulus classes

Use the classes `GetStimulusTypes` reports for the project. Prefer direct classes (bus signal,
VT channel) over system-variable classes when a direct match exists.

| Class | Element | Value | Notes |
|-------|---------|-------|-------|
| `NodeMissing` | Node | none | An entire ECU stops sending. Not when the sender is a combined simulation node such as `VectorSimulationNode` (would stop all messages; sender = SenderNode in resource `GetBusSignals`) — use `SignalMissing` on a message the SUT receives instead |
| `SignalMissing` | **Message** | none | Stops the whole message despite its name; most common network fault. ElementType must be Message, not Signal |
| `SignalImplausible` | Signal | Set: concrete implausible (out-of-range) value; Reset: plausible value | Message keeps being sent. Not a boolean — derive from Min/Max, e.g. valid range 0–120 °C → set 200, reset 60 |
| `Interrupt` | VT channel | none | Open circuit to a sensor or actuator |
| `ShortCircuitGround`, `ShortCircuitVBatt` | VT channel | none | Short circuit to ground / battery |
| `Voltage` | VT channel | Set: concrete voltage (e.g. 18.0 over-, 6.0 undervoltage); Reset: normal (e.g. 13.5) | |
| `Resistance` | VT channel | Set: resistance in Ohm; Reset: normal value | |
| Frequency (no class name given) | VT channel | frequency value | Inappropriate frequency of PWM signals |
| `UserTemplate` | channel from `GetVTTemplateChannels`, `VTTemplateName` from `GetAvailableVTTemplates` | required for templates with Voltage/Resistance/Current focus | Custom hardware fault templates; can bypass the defensive behavior |
| `UserValue` | system variable | Set: value that triggers the fault; Reset: normal value | Fault switch in the CANoe environment; intent from the variable name/description |
| `UserTrigger` | system variable | none | Fault toggled on/off |
| `FunctionBusDataValue` | per `GetStimulusTypes` | Set/Reset like UserValue | |

Hardware faults are mostly wiring faults. DiVa is defensive: the original load is disconnected
before the fault is applied. Correlate DTC and VT channel via channel name/description and DTC
description/FTB. Generic faults (system variables) can provoke network, hardware or ECU-internal
faults; they usually have complex environment conditions and cannot be represented by simple
fault criteria.

## FTB — Failure Type Byte (3rd byte of the DTC)

Shown as `FTBHex` in `GetDTCConfigurationStatus` and as `FTB=0xNN` in
`GetDTCStimulusCandidates`, which already uses it to pick the class and ElementType.

| FTB | Fault category | Use |
|-----|----------------|-----|
| `0x11`–`0x15` | Hardware short circuit / interrupt | VT channel |
| `0x16`–`0x1E` | Voltage / current / resistance out of range | VT channel with concrete value |
| `0x29`, `0x81`–`0x86` | Signal implausible / invalid | `SignalImplausible` (Signal), out-of-range value |
| `0x31`, `0x87` | Signal / message missing | `SignalMissing` (Message), stop sending |

The FTB does **not** indicate whether a fault should use `UserValue` / `UserTrigger`.

## Values and times

- SetValue activates the fault, ResetValue clears it. Leave both empty for SignalMissing,
  NodeMissing, Interrupt, ShortCircuit*, UserTrigger.
- `TimeMs` (qualifying time): at least 2 × the cycle time of the bus message; default 1000;
  prefer values from configured examples of similar DTCs.
- `Monitor`: `Continuous` as default.
- `VTTemplateName`: only for `UserTemplate`.

## Do not configure a DTC when

- no element clearly matches the component described in the DTC, or the description does not
  identify the fault cause unambiguously;
- several elements could match and it is unclear which one the ECU monitors;
- the DTC describes an ECU-internal fault (e.g. EEPROM error, internal RAM fault) or a diagnostic
  communication fault (e.g. no response from gateway);
- two or more DTCs would get the same StimulusClass + Signal + SetValue — skip **all** of them
  (exception: same sensor, opposite fault directions, different SetValue).
