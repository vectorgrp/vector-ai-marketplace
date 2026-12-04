---
name: scenario-setup
description: Wires OpenSCENARIO files and Scenario Scripts into a DYNA4 scenario - creates or activates the scenario, assigns its parameter files and sets its scenario parameters. Use once the scenario's files exist, before checking and running it, usually via the `dyna4-scenario-generation` agent.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Scenario Setup

Most DYNA4 MCP tools below act on the active scenario, so the scenario being wired must be the active one; pass `scenario` to the tools that take it.

## New scenario

1. `create_scenario_file` with `kind: scenario`, `name: <Name>`, `folder: Scenarios/ScenarioEngine`, `activate: true`; it adds the scenario to the project and activates it, with no parameter files assigned.
2. Assign the default parameter files with `set_module_parameter_file`. Take each from `list_block_data_files` (`name_contains` with the file name), the project's copy where there is one; pass its absolute path, since the relative one is ambiguous when the DYNAdatabase holds the file too. Leave the modules not listed without a file.

   | Module | Parameter file |
   |---|---|
   | `AnimationModules/AnimationContentEnvironment` | `EnvironmentDatabase/Basics/AnimationModules/AnimationContentEnvironment/FromScenario.m` |
   | `SpeedPlanning` | `VehicleControlDatabase/PassengerCar/SpeedPlanning/AverageDriver.m` |
   | `ShiftControl` | `VehicleControlDatabase/PassengerCar/ShiftControl/AverageDriver.m` |
   | `SpeedControl` | `VehicleControlDatabase/PassengerCar/SpeedControl/AverageDriver.m` |
   | `PedalConstraints` | `VehicleControlDatabase/PassengerCar/PedalConstraints/AverageDriver.m` |
   | `SpeedSensor` | `VehicleControlDatabase/PassengerCar/SpeedSensor/CenterOfGravity.m` |
   | `SteeringWheelConstraints` | `VehicleControlDatabase/PassengerCar/SteeringWheelConstraints/AverageDriver.m` |
   | `PathControl` | `VehicleControlDatabase/PassengerCar/PathControl/CenterOfFrontAxle.m` |
   | `PathPlanning` | `VehicleControlDatabase/PassengerCar/PathPlanning/FollowRouteLaneChanges.m` |

3. Modules of the scenario that still need a file (`list_model_blocks` with `only_unparametrized` on `EnvironmentForScenarioEngine`, `LateralControl`, `LongitudinalControl`), or a default the model has no candidate for: assign the candidate `list_block_data_files` offers; if several fit, ask the user.
4. Assign a Scenario Engine parameter file to `ScenarioModules/ScenarioEngine` (`list_block_data_files`, which offers the project's and the DYNAdatabase's; `set_module_parameter_file`) and copy it under the scenario's name with `create_module_parameter_file` (`initial_content: copy_of_assigned_file`).

## Reusing an existing scenario

New files in a scenario that already exists, only when the user asked for it or confirmed it: `activate_scenario`, assign a parameter file of the project to `ScenarioModules/ScenarioEngine` (`list_block_data_files`, `set_module_parameter_file`) and copy it under the scenario's name with `create_module_parameter_file` (`initial_content: copy_of_assigned_file`).

## Every scenario

- In the Scenario Engine parameter file, with `set_module_parameter` (identifiers from `get_module` with `include_parameters`): `open_scenario_file` and `scenario_file` point to the scenario's files with their path relative to the database, as `get_module` prints it, such as `OpenSCENARIO/<Name>.xosc` or `ScenarioEngineDatabase/<Name>.py` (a file name alone fails the data assignment), the unused one is cleared, and with an `.xosc` `osc_ego_entity_name` is its Ego's name. Then `save_project`.
- With `set_scenario_parameter`: `description`; `Scenario.traceInterval` at 0.1 s unless the analysis needs finer data; `Scenario.stopTime` at `360.0` by default, a safeguard against runs that never end. Raise `Scenario.stopTime` when the scenario needs more: the user asks for it, or the storyboard's StopTrigger or `StopSimulation` can only come later. Set `Inf` only when the run ends on its own for certain, by a StopTrigger or `StopSimulation` that always fires. Report the value and the reason to the user.
- Result Data Selection: one of the project's (`list_database_files` with `kind: result_data_selection`, `set_result_data_selection_file`).
- `describe_scenario` confirms the result: the scenario's files, existing, and the `.xosc`'s Ego as `Ego entity`.
- A failed data assignment or a module parameter that is not accepted: `read_log` (`contains`: the module or file name) reports why; if that does not tell you what to change, search the help page 'Scenario Engine Module' or 'Scenario' for the parameter before you set it again.
