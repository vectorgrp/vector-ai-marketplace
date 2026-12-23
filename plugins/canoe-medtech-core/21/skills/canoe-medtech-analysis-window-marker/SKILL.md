---
name: canoe-medtech-analysis-window-marker
description: 'Set or show markers in CANoe MedTech analysis windows, e.g. Trace, Graphics, Graphs, State Tracker, Network Tracker.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---
# CANoe MedTech Analysis Window Marker
## Basics
- All existing markers get lost, when a measurement is started.
- All markers exist globally. When you create a marker in one analysis window, it can be set to visible in other analysis windows afterwards. This is done by using the `ShowMarker` function while using the marker id of the previously created marker.
- On marker conflicts, *never* continue without asking the user how to proceed.
- You can adjust an existing marker by using the `onConflict` flags of the `CreateAndShowMarker` function. Do not try to find a marker in the configuration file or other files. When overriding an existing marker, ask the user for confirmation first.
## Trace specifics
- In the trace window, markers get bound to specific events. In other analysis windows, markers are bound to the current time of the measurement.
- A Trace marker is set at the selected event. If the user names no event or time, assume an event is already selected and set the marker directly — don't ask and don't change the selection. Only when the user gives a time, select the event at that time via window synchronization first. This only works **after** the measurement; starting a measurement afterwards loses the selection. Check `Window Synchronization` in `GetDetails("Analysis/Windows")`, enable it with `SetWindowSynchronization` on `Analysis/Windows` if needed, then set the time with `SetWindowSynchronizationTime`.
- Window synchronization will only select an event in the trace window, when the trace window's display mode is set to `continuous`. You can set the display mode using `SetDisplayMode` on the `Analysis/Windows/Trace/<WindowName>` path.
## Creating a new marker / showing an existing marker
1. Find the target analysis window using `Configuration_GetStructure` and `Configuration_GetMetadata`.
2. Get the window functions via `Configuration_GetFunctions("Analysis/Windows/<WindowType>/<WindowName>")`. Use `CreateAndShowMarker` to create and show a marker, or `ShowMarker` to show an existing marker.
