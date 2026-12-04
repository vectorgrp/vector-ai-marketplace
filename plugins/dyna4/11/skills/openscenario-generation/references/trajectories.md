# Planning trajectories

- Use `ClothoidSpline` or `Nurbs`; `Polyline` and `Clothoid` only when asked.
- Positive `ClothoidSpline` curvature is to the left. Without `PositionStart`, the spline starts at the current pose.
- Store the scenario's trajectories and routes in a Catalog and reference them.
- The entity's whole body stays inside the road definition.

## `dyna4_tools.ai.clothoid_planner`

Plan and check every spline with `dyna4_tools.ai.clothoid_planner`; never derive spline geometry by hand or write throw-away geometry scripts. It reports the end pose, the peak curvature, the required steering and the swept body extents; `--help` explains its coordinates and options. Pass every option as `--option=value`, so that negative numbers are not read as options.

Check a spline, or solve for the unknowns that end the maneuver at a required pose:

```
<DYNA4 Python> -m dyna4_tools.ai.clothoid_planner evaluate --start=<s,t,heading_deg> --segment=<k_start,k_end,length> ...
<DYNA4 Python> -m dyna4_tools.ai.clothoid_planner solve --start=28,18,0 --segment=0,0,Approach --segment=0,0.045355,4 --segment=0.045355,0,4 --segment=0,Turn,2 --segment=Turn,Turn,Arc --segment=Turn,0,2.5 --unknown=Approach=10 --unknown=Turn=-0.17 --unknown=Arc=8 --target-s=54.968437 --target-t=11.769666 --target-heading=-90
```

- The vehicle defaults to `VW_Golf_Sportsvan_2015`, which is good enough until the first simulation run. After it, read the entity's OSI object `ScenarioEngine.OSI.Dynamic.Objects.moving_object <n> (ref: Vehicle <entity>)` with `get_signal_statistics`: `vehicle_attributes.bbcenter_to_rear.x`, `vehicle_attributes.bbcenter_to_front.x`, `base.dimension.length`, `base.dimension.width`. Pass them unchanged as `--osi=<rear>,<front>,<length>,<width>` and replan if the result changes.
- Keep the reported steering below about 90 % of the trajectory limit, or the entity under-rotates and misses the target pose. The limit applies to every entity on a trajectory except the Ego, whose steering comes from its vehicle model.
- Judge clearances by the reported `Body s` and `Body t` ranges.
- Put the resulting numbers into `ParameterDeclarations`.
