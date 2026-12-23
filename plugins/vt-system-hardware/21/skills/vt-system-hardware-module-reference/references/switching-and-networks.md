# Switching and network modules: VT2820, VT2828, VT2832, VT6104, VT6204, VT6306, backplanes

All relay variables are write-only (W). A value of 0 means open and 1 means closed, unless stated otherwise.

## VT2820: General-Purpose Relay Module

- **Channels 1–12** are normally-open relays. `Relay` connects a to b. `RelayBusBarA` and `RelayBusBarB` connect the line to a bus bar; **A and B cannot both be closed.**
- **Channels 13–20** are changeover relays. `Relay` = 0 connects a to c, `Relay` = 1 connects a to b.
- Relays are rated 8 A and are suitable for CAN signals.

## VT2828: Signal Matrix (16×8)

- CANoe creates 16 channels (columns), each with `RowSwitch1` … `RowSwitch8` (all W). The module namespace has no switching variables.
- Use it to interconnect or reroute differential bus lines: CAN, CAN FD, CAN XL, FlexRay, LIN and 10BASE-T1S.

## VT2832: Solid-State Relay Matrix (8×4 + 4 direct)

- Rated 16 A, ≤60 V, switching up to 100 kHz.
- CANoe creates 8 channels, and all variables are channel variables (the module namespace has none besides `IsOffline`). Variables:
  - `RowSwitch1` … `RowSwitch4` on all 8 channels
  - `DirectSwitch` on channels 5–8 only (C5–S1, C6–S2, C7–S3, C8–S4). These channels have the row switches as well.
  - `PWMOutputFreq` (0.02–10000 Hz) and `PWMOutputDC`
  - `WFPause`, `WFTimeIncrement`, `StimulationRunning`
  - `CurCurrent` and `CurVoltage` (R)
- Functions:
  - `vtsSetOutputMask(ns, rowMask)`: bits 0–3 select rows 1–4, bit 4 selects the direct switch.
  - `SetCurveType` (PWM or BitStream), `LoadWFBitStream`, `SetWFParams`, `SetPWMRepeats`, `SetPWMStartDelay`.
- Typical uses: contact bounce, intermittent contacts, PWM switching of loads.
- **More than 16 A continuous stops the measurement and disconnects all channels.**
- It is not clear from the help whether some variables are module-level or channel-level. Check the Symbol Explorer.

## VT6104 (A/B) / VT6204 (A/B): Network Interface with Fault Injection

- 4 channels: CAN and LIN, plus FlexRay on the VT6204. The VT6104A adds CAN FD and K-Line.
- The **bus interface** is a normal Vector driver channel (Vector Hardware Config / network assignment). Only the **relays** are VT System channels.
- The dedicated V_batt and GND pins must always be connected.

| Variable | Meaning |
|---|---|
| `RelayOpenHigh`, `RelayOpenLow` | Interrupt CAN-High or CAN-Low. **Closed by default, and 1 means open (inverted logic).** |
| `RelayTermination` | 120 Ω termination |
| `RelayShortCircuit` | Short circuit between High and Low |
| `RelayCANHigh`, `RelayCANLow` | 0 = none, 1 = short to V_batt, 2 = short to GND |
| `RelayBusBarA`, `RelayBusBarB` | Connect to the bus bars |
| `RelayPin3`, `RelayPin4`, `RelayPin8`, `RelayPin9` | D-Sub pins |
| `RelayRLC0` … `RelayRLC8` | RLC network (disturbance) |
| FlexRay (VT6204): `RelayOpenBmB`, `RelayOpenBpB`, `RelayTermination100Ohm`, `RelayTerminationFlexRayB`, `RelayShortCircuitFlexRayB` | FlexRay channel B faults |

- **Module:** `RelaySwapBusBarA` and `RelaySwapBusBarB` are one physical relay; always write both.
- The B variants (VT6104B, VT6204B) support driver-based time synchronization.

## VT6306 (B): Automotive Ethernet

- 6 automotive Ethernet channels, whose PHY is set by the piggy type (`piggy-type` in the `.vtcfg`: `eth-100-base-t1` or `eth-1000-base-t1`), plus 2 standard Ethernet channels.
- Per-channel variables:
  - `RelayOpenPlus`, `RelayOpenMinus` (1 = open)
  - `RelayShortCircuit`
  - `RelayPlusToBusBar`, `RelayMinusToBusBar`
  - `RelayPlusToVBattOrGnd`, `RelayMinusToVBattOrGnd`
  - `RelaySwapSignalLines` (exists on every channel; its function is not described in the sources checked, see the CANoe help for the VT6306)
  - Channels 1–3 only: `RelayResistor` and `Resistance` (0–2555 Ω)
- Module variables: `RelaySwapBusBarA/B` and `RelaySwapVBatt/Gnd`.

## Backplanes VT8006 / VT8012 (A)

- The VT8006 has 6 slots and the VT8012 has 12. Several backplanes can be chained. They are numbered starting with the one connected to the PC or VT6000.
- The **A variants** have an auxiliary relay, switched with `vtsSetBackplaneRelay(bpIndex /*0-based*/, closed)`. The function returns −6 on first-generation backplanes. It is available since CANoe 14.
- **Grounding:** bridge AGND and DGND at the backplane power plug, unless a VT7001 does it (see the `vt-system-hardware-troubleshooting` skill). When several backplanes are used, connect the AGND of all of them.
- **Cable in the wrong port** causes notification 52-0067. The PC must be connected to the backplane's input port.
