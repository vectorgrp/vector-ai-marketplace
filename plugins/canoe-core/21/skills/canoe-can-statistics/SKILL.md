---
name: 'canoe-can-statistics'
description: >-
  Use when: assessing whether a CAN bus is working correctly, or analyzing CAN bus
  statistics from CANoe — bus load, error frames, bursts, controller state, or the
  per-node breakdown of a CAN channel.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CAN Statistics

Statistics are always a snapshot of the moment you ask.

**Workflow:** check the measurement state → assess all four health criteria per channel → drill into the channels that look suspicious → hand off to the Protocol Monitor for individual error frames.


## 1. Measurement state

Call `Measurement_Manage(GetStatus)` before reporting any number, and say which state applies.

- **running** — values are being tracked and change between calls.
- **stopped** — values are frozen at the end of the run. They describe the past run, not the current bus.

`Start` resets all statistics to zero, including the measurement time. Nothing carries over between runs. No statistics at all means no measurement has run yet — not an error.

To see how values develop, keep the measurement running and call the statistics tools repeatedly (e.g. with `Helper_WaitHelper` in between). Derive rates from the change in `statisticMeasurementTimeSeconds`, not from how long you waited, and report the measured span.


## 2. Health assessment

Work through all four criteria below for each channel and state a verdict. Always name the measurement time you judged against.

### Measurement time

`statisticMeasurementTimeSeconds` is not a side note — it is the reference for every count in this report. Report it explicitly, and never rate `errorFramesTotal` or `bursts` without it. A run of a few seconds carries little evidence either way; say so rather than declaring the bus healthy.

### Busload

| Busload | Verdict |
|---|---|
| 0 – 60 % | Good — normal operating range |
| > 60 – 70 % | Elevated, still acceptable |
| > 70 – 80 % | Medium — observation recommended |
| > 80 % | Critical — action recommended |

A busload of 0 for the whole run means nothing transmitted, or nothing is bound to the channel. A channel much higher than comparable channels is worth a per-node breakdown (section 3) even when it is inside the good range.

### Chip state and error frames

A small number of error frames is not automatically a problem — **it only means something relative to the measurement time**.

- **Roughly one or more error frames per second on a short run** (e.g. ~10 error frames in 10 s) — systematic, not sporadic disturbance: the periodic pattern points at a transmitter/receiver or a misconfiguration. Advise the Protocol Monitor to investigate further (section 4).
- **Few error frames over hours** — unproblematic, typically start-up or a one-off disturbance.

`chipState` other than `Active` means the controller is degrading. At **`Error Passive`** (and already at `Warning`) you must read the `TxErr` / `RxErr` counters out of the state text and report them. `Bus Off` means the controller has removed itself from the bus: **always critical.**

How to read those counters:

- `TxErr` counts errors detected while sending, `RxErr` while receiving. Both counters also decrement again: `TxErr` on every successful transmission, `RxErr` on every successful reception. A low value therefore does not mean nothing went wrong — it can be a counter that has already recovered.
- `Simulated` means no hardware: no TxErr/RxErr, and no conclusion about physical problems from the absence of error frames.

### Bursts and frames per burst

A burst is a sequence of frames sent back-to-back, i.e. a stretch where the bus is momentarily saturated. Statistics give the accumulated burst count and the frames per burst; use `framesPerBurst.max` and `framesPerBurst.average` as the proxy for how long bursts get.

Many bursts combined with a high frame count per burst means the bus repeatedly runs at its limit even when the average busload looks comfortable. Consequences to call out:

- Queued frames are delayed — transmit behaviour is no longer what the schedule intends.
- Signals arrive late; cycle times are missed.
- The behaviour of the whole system is affected.


## 3. Per-channel detail

`CANStatistics_GetChannelStatistics(channel=N)` breaks a channel down by node. Call it for every channel the assessment flagged — it answers "who is causing this load" and "who is bursting".

- A node at 0 % either was not started or only receives.
- Per-node `bursts` is sparse and does not add up to the channel total; use the channel-level values for burst questions.
- `Unknown sender` counts frames that could not be attributed to a database node. **Usually normal**: the node has no database, or the database has no definition for those IDs.


## 4. Handing off to the Protocol Monitor

Statistics only give counts. For individual error frames — position, direction, which controller flagged them — recommend `ProtocolMonitor_GetCanErrorFrameInformation` as next step; the Protocol Monitor must be enabled for this data to exist. Use the `canoe-can-error-analysis` skill to interpret it.
