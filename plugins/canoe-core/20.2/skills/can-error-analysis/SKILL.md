---
name: can-error-analysis
description: Root-cause analysis of CAN error frames (TxErr/RxErr) from the CANoe Protocol Monitor. Use for missampling, sample-point/bit-timing issues, or cross-network error correlation. Explains how to correctly interpret error position and BRS/ESI/DLC flag validity.
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CAN Error Analysis

## Available Tools

You **MUST** use the following tool for CAN error frame analysis:

- **`CANoe_ProtocolMonitor_GetCanErrorFrameInformation`** — Retrieves CAN error frame data from the Protocol Monitor. Use this to obtain all captured CAN error frames including error types, timestamps, and channel information.


## CAN Fundamentals

**Always** apply these facts before interpreting any flag or phase.

- **Bus levels**: Dominant = logic 0 (driven); Recessive = logic 1 (released). A dominant bit overwrites a recessive one.


## Rule 1: Error Position = Valid Evidence Boundary

The `Position` is the **last bit received correctly** before the error.

- Fields **before** the position are **valid evidence**, use them.
- Fields **at or after** the position are **potentially corrupted**, never use as root-cause evidence.

A flag (e.g. `BRS`, `ESI`, `DLC`) or data is valid only if it sits before the position; no flag is always valid. The position label just names the bit's slot in this layout; it does not prove the node decoded that field.


## Rule 2: Flag Differences Are Symptoms, Not Causes

When the same frame ID appears as TxErr on one network and RxErr on another, analyze **each side independently**, anchored to its own error position.

- Do **NOT** compare TX and RX flag values directly. A flag difference between transmitter and receiver is a *symptom* of missampling, not a root cause.
- Find the root cause in each side's Phase/Position data, then correlate the two sides for a consistent explanation.
- **BRS agreement check**: If both sides report `BRS: 1` and BRS precedes both error positions, the receiver did switch to data rate → the fault lies in the data phase, not in BRS sampling.


## Rule 3: Reason from a Mechanism

Derive every conclusion by reasoning from the raw evidence to the physical mechanism that must have produced it. Never force an observation to fit a pre-conceived pattern; if the evidence does not support a single cause, say so.

### Evidence Dimensions

Extract these dimensions for every error (or group of errors), and let their combination point to the mechanism:

| Dimension | What it physically tells you |
|---|---|
| **Error type** | Which CAN protocol rule was violated, and therefore *who* detected it (see table below) |
| **Direction** (TxErr / RxErr) | Whether this node was transmitting (TxErr) or listening (RxErr) when it flagged the error |
| **Phase + Position** | The last bit where the node was still in sync; everything at/after the position is unreliable (core rule). Phase is **Arbitration** (up to the sample point of `BRS` bit), **Data** (everything after until sample point of `CRC Delimiter`)  and **Arbitration** (everything after again) |
| **Valid flags** (bits before the position) | Confirmed facts about the frame, e.g. a valid `BRS` tells you whether a switch to data rate should have happened |
| **Recurrence** | Periodic / per-ID ⇒ systematic (configuration/timing). Random / multi-ID / varying position ⇒ transient (physical layer / EMI) |
| **Chip-status trajectory** | Severity and whether the node self-recovers (Error Active → Warning → Passive → Bus Off → recovery) |

### Error Type = Violated CAN Protocol Rule

| Error Type | Detected By | Violated CAN protocol rule / physical meaning |
|---|---|---|
| **Bit Error** | Transmitter | Monitored bus bit ≠ transmitted bit (error-flag or collision) |
| **Stuff Error** | Receiver | Six consecutive identical bits = bit stuffing violation; frequently a timing/sampling mismatch |
| **Form Error** | Receiver | A fixed-format field holds an illegal value |
| **CRC Error** | Receiver | Recomputed CRC ≠ received CRC (data corruption or missampling) |
| **ACK Error** | Transmitter | No dominant ACK slot received (no active receiver, or receivers rejected the frame) |


## Analysis Procedure

1. **Retrieve** all error frames, if there are over 500 errors, save the output to a file and grep through it.
2. **Group** per network by Frame ID and Direction (TxErr/RxErr), note recurrence and chip-status transitions.
3. **Read (or grep through) the evidence** for each side independently, anchored to its own error position, using the core rule to separate valid fields from corrupted ones.
4. **Generate candidate mechanisms** from the error type, phase, and direction: bit timing / sample point, BRS switching, physical layer (termination, cable, EMI), or bus access / node presence.
5. **Predict and falsify**: state what each candidate *would* produce, then discard any that contradicts a valid observation. Keep only hypotheses consistent with **all** valid evidence.
6. **Correlate across networks** for the single explanation that fits every side. (An error passive node may go silent while the other continues → expected.)
7. **Deliver**: (1) overview table, (2) surviving root-cause hypothesis with evidence chain and confidence note, (3) error cascade diagram, (4) conclusion + next steps to check.