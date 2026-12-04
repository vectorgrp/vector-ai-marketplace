---
name: 'canoe-trace-marker'
description: 'Skill for setting markers in CANoe Trace windows. Markers mark a certain point in time globally across different analysis windows such as the Trace windows and Graphs.'
license: MIT
metadata:
  author: Vector Informatik GmbH
  version: "1.0"
---

# CANoe Trace Marker

Markers mark a point in time globally across analysis windows (Trace, Graphs). You can only set markers through the Trace window. Markers are valid during a measurement and clear when a new one starts.

## Setting a Marker in the Trace Window

1. Find the available Trace window names and identify the correct one: `CANoe_Configuration_GetMetadata("Analysis/Windows/Trace")`
2. In order to set a marker, a trace-record has to be selected. If the user did not specify any record, assume that one is selected and proceed to the next step. If the user specified a timestamp, use `CANoe_Configuration_Execute("Analysis/Windows", "SetWindowSynchronizationTime", {"timeInSeconds": <double>})` to jump to that time in the Trace window before setting the marker. Windows-Synchronization has to be enabled for this to work, so first check the details of the Windows-path for `Window Synchronization:"enabled"` via `CANoe_Configuration_GetDetails("Analysis/Windows")`. Synchronization only selects the event when the Trace display mode is `continuous` (`SetDisplayMode` on `Analysis/Windows/Trace/<WindowName>`).
3. Set the marker: Get the function `CreateAndShowMarker` and its schema via `CANoe_Configuration_GetFunctions` on the discovered Trace window and use it to create a marker.
