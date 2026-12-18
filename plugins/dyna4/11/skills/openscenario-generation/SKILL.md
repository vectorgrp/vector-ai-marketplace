---
name: openscenario-generation
description: Writes and edits OpenSCENARIO (.xosc) files for DYNA4 - the traffic participants, their maneuvers and the Ego's initial state and route - within DYNA4's supported subset of the schema. Use when the user wants to create, change or read an OpenSCENARIO file. For a new or changed scenario that is also wired, run and verified, use it via the `dyna4-scenario-generation` agent.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# OpenSCENARIO Generation

## References

`references/...` is relative to the folder of this `SKILL.md`. `<DYNA4 Python>` is the Python of the DYNA4 installation: `<installation>/3rdParty/Python/env/python.exe`, where `<installation>` is the installation directory that `get_dyna4_installation` reports. The tools of this skill ship with DYNA4 as `dyna4_tools.ai`; run them with `<DYNA4 Python> -m`, as in the commands below. `DYNAdatabase/...` is below the DYNAdatabase directory that `get_workspace_location` reports.

- The DYNA4 OpenSCENARIO schema is the authority. It is *reduced*: exactly the elements and attributes DYNA4 supports. Query it with `dyna4_tools.ai.osc_schema`; never read it directly or write scripts to search it.
- Examples in `DYNAdatabase/OpenSCENARIO`, only those close to the task: `Motorway_Merge_Synchronized` (merge, `SynchronizeAction`), `Tunnel_CuttingIn` (cut-in), `Roadworks` (static objects, worker trajectory), `SignalizedPedestrianCrossing` (pedestrian, traffic signals), `NCAP/<protocol>/` (synchronized collisions), `ASAM_Examples/`, `Variations/` (parameter variations). For other cases, search the scenario descriptions with `list_database_files` (`kind: scenario`, `description_contains`, with `include_example_projects: true` to also cover the Example Projects shipped with DYNA4); an example's `.xosc` usually carries the scenario's name.
- Catalogs: look entries up with `list_catalog_entries` (`name_contains`: an entry name or a catalog element such as `PedestrianCatalog`).

  Defaults: Ego and cars `VW_Golf_Sportsvan_2015` / `VW_Passat_Variant_2020` / `VinFast_VF_7_2025` / `VW_Golf_2020` / `Mercedes_C-class_2014` (`Vehicles`), pedestrians `Casual_Young_Female` / `Casual_Young_Male` / `Child_Male` (`Pedestrians`), environments `Sunny`, `Night`, `LowSun`, `Sunset`, `Rainy`, `Foggy` (`Environments`), controllers `CarFollowing`, `TightCarFollowing` (`Controllers`).
- The DYNA4 help on OpenSCENARIO ('Feature Support') and the ASAM OpenSCENARIO XML 1.4.0 specification, both on the Vector AI Knowledge Server, answer concrete questions this skill does not; search them also for a problem marker this skill does not explain.

Load these when the case arises:

- [references/trajectories.md]: any `Trajectory`.
- [references/large-scenarios.md]: more than roughly 50 events, or a pattern repeated across many entities.
- [references/parameter-variations.md]: the user asks for parameter variations of the scenario, or the source of the scenario, such as a test protocol, defines a matrix of test cases.

## DYNA4 support limits

- An element the schema lacks is not supported, nor is an attribute whose `appinfo` says `not supported`. Every traffic participant is an explicit `ScenarioObject`; use variables in place of monitors.
- No deprecated element. Check an element you have not used in this session with `--docs` for a deprecation note before using it.
- `Actors/@selectTriggeringEntities` has no effect, although the schema requires it.
- Ego, `Init` section only: `TeleportAction`, `AddEntityAction`, `LongitudinalDistanceAction`.
- Non-ego entities only: `SynchronizeAction`, `Performance`, `VisibilityAction`, `DeleteEntityAction`.
- `OverrideControllerValueAction` supports `SteeringWheel` only.
- `ObjectController` properties do not affect the Ego, whose behavior comes from the Vehicle Control component; its driver characteristics belong in a Scenario Script.
- `DistanceCondition` with `coordinateSystem="lane"` falls back to `road`.
- Positions of entities `Vehicle` and `Pedestrian` must lie within the road network, which schema validation does not check:
  - Road network: all OpenDRIVE lanes of any type plus the border lanes of the Scenario Engine's `additional_border_lane_width`; a point exactly on the outer edge is outside.
  - Every initial position resolves to a non-negative `s` on the entity's route. Place the Ego far enough along its route for entities placed behind it with a negative `ds`.
  - Only `MiscObject`: may be placed and move outside the road network, e.g. with a large `LanePosition` `offset`, a large `RoadPosition` `t` or a `WorldPosition`.

## Conventions

- `RelativeTargetLane/@value` and `LanePosition/@offset` are positive to the left. `Orientation type="relative" h="0"` heads along increasing `s`, whatever the lane's sign.
- `LongitudinalAction` acts along road `s`, `LateralAction` along road `t`. Lane-independent motion (a pedestrian or animal crossing) usually needs a trajectory.
- `RelativeDistanceCondition` takes positive values and measures from the triggering to the referenced entity; `freespace="true"` measures between bounding boxes, `"false"` between reference points. A `longitudinal` distance in `road` coordinates counts only forward along the triggering entity's route, so the condition stays false while the referenced entity is behind it: "A is more than d ahead of B" needs B as triggering and A as referenced entity. For "level with" or "beside", use `coordinateSystem="entity"`.
- One `ManeuverGroup` per acting entity: a `Maneuver`'s `PrivateAction`s apply to its group's `Actors`.
- `priority="override"` cancels running events of the same `Maneuver` only: concurrent behaviors go into separate `Maneuver`s of one `ManeuverGroup`, mutually exclusive ones into the same `Maneuver`.
- `conditionEdge="none"` unless required otherwise. E.g. use `rising` for conditions that should only evaluate to true once at occurrence and must act once per occurrence, e.g. `CollisionCondition` that shall only be at first contact rather than staying true for every step of the overlap.
- Use `maximumExecutionCount` other than `1` only when required. It counts every start of an event or group. A condition that stays true uses it up within a few steps, and the group then ends without warning.
- Parameters are fixed at start; state that changes during the run lives in `VariableDeclarations`, written with `VariableAction` and read with `VariableCondition`.
- Vehicles travel in the road's direction of travel unless asked otherwise.
- Positions, speeds, trajectories and synchronization refer to the center of the rear axle for vehicles and to the bounding box center for pedestrians. The Ego's Path Control Module may follow a trajectory with another point; the scenario still refers to the rear axle.

## Best practices

- Declare values from the prompt in `ParameterDeclarations`.
- Give every element and entity a meaningful, unique `name`.
- Take entities from the catalogs; reference only the catalogs you use.
- Use relative positions where the prompt suggests them, and distances where the prompt gives distances.
- End the scenario with a `StopTrigger` once the maneuver is complete.
- Synchronize entities, for example to provoke a collision, with `SynchronizeAction`.
- Use `Controller` instances for car following and traffic signal adherence.
- Comment only where names are insufficient: short, self-contained, about the scenario. A comment says what an element does, never what an earlier version got wrong or how it was fixed; explain changes in your summary to the user. In a copy of a scenario, keep the original's density of comments.
- `CustomCommandAction` only when asked.

## Writing a scenario

- **New scenario:**
  - **From a close example:** when an example or another scenario's `.xosc` is close to the task, copy the file by hand under a free name into the project's `OpenSCENARIO` folder (`describe_scenario` with `project` reports the path of another project's file). Update its `FileHeader` and make targeted edits.
  - **From scratch:** create the file with the DYNA4 MCP tool `create_scenario_file` (`kind: openscenario`); it never overwrites, so pick a free name. Write the scenario out as OpenSCENARIO XML in that file.
- **Changing a scenario:** targeted edits on the `.xosc`. Keep parameter names and aim for a clean diff.
- After writing or copying a file outside DYNA4 Studio, `refresh_workspace` so that Studio sees it.

Plan the scenario first, then ask for every schema definition you expect to need in one call; one follow-up call closes the gaps. `--help` explains the output and `--docs`.

```
<DYNA4 Python> -m dyna4_tools.ai.osc_schema types Event Maneuver ManeuverGroup Condition LaneChangeAction SpeedProfileAction
<DYNA4 Python> -m dyna4_tools.ai.osc_schema types Storyboard --depth 2
<DYNA4 Python> -m dyna4_tools.ai.osc_schema list Lane
```

Write the scenario as OpenSCENARIO XML, indented by two spaces, and validate it against the schema:

```
<DYNA4 Python> -m dyna4_tools.ai.osc_schema validate <path to the .xosc>
```

`validate` names every misplaced element by its line; fix the file and validate again. Validate after every edit. `validate` is a pre-check; the DYNA4 problem markers decide whether a file is acceptable.
