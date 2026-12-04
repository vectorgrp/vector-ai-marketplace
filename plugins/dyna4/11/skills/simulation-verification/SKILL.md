---
name: simulation-verification
description: Runs DYNA4 scenarios and analyses their results - traced signals, runtime events, signal values and entity states. Use to verify a scenario against its requirements or to answer questions about a simulation run.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Simulation Verification

Run DYNA4 scenarios and analyze their results, to verify generated scenarios or to answer the user's questions about a run.

`<DYNA4 Python>` is the Python of the DYNA4 installation: `<installation>/3rdParty/Python/env/python.exe`, where `<installation>` is the installation directory that `get_dyna4_installation` reports.

## Running a scenario

- `activate_scenario` with the scenario to run, since tracing acts on the active scenario.
- Before the first `add_traced_signals` for a scenario, give it its own copy of its Result Data Selection with `create_result_data_selection_file` (`file_path`: the scenario's name, `initial_content: copy_of_assigned_file`): other scenarios may use the same file, and no tool shows which.
- Trace the signals the analysis needs, always including `ScenarioEngine.OSI.Dynamic.Objects` and `ScenarioEngine.RuntimeState`: `list_model_signals` (`only_traced` shows what is recorded) and `add_traced_signals`.
- `execute_scenario` with `scenario` set to the scenario, `open_dynaanimation: false` and `wait_seconds: 45`; while it is still running, poll `get_operation_status` with `wait_seconds: 45` until it has finished. `open_dynaanimation: false` switches DYNAanimation auto-start off for the project, also for the user's later runs: say so in the final summary, and that `execute_scenario` with `open_dynaanimation: true` switches it back on.
- A failed run: `read_log` (`contains`: the scenario name) reports why; check `list_problem_markers` too. If the message does not tell you what to change, search the help for it before you change the scenario or run it again.
- `list_result_files` with `name_contains` set to the scenario name; note this run's paths, including `animation=`.

## Analyzing a run

Stop at the first step that answers the question.

1. `list_result_files` for the result file of a run you did not just make.
2. `get_runtime_state_changes` for discrete events: when every storyboard and Scenario Script node started, ended or was skipped. An event that `never started (state: standby)` had a StartTrigger that never fired; trigger conditions themselves are not recorded. Narrow it with `class_names` (e.g. `Event`) or `name_contains`; `include_logs` adds the nodes' log messages.
3. `list_result_signals` with a narrow `name_contains`; a result file records thousands of signals. For non-ego entities prefer the fields of the OSI channel `ScenarioEngine.OSI.Dynamic.Objects`; they carry entity names.
4. `get_signal_statistics` for peaks, final values, limits and when they occurred.
5. `get_signal_samples` for the course over time: the value at an event (narrow `t_start`/`t_end` around its time from step 2), threshold crossings, overshoot, oscillation.
6. `get_entity_states` for where the OpenSCENARIO entities drove and whether they collided; it needs `ScenarioEngine.OSI.Dynamic.Objects` traced. Pass the entity pairs to compare as `gaps`, for example `[["Ego", "Deer"]]`; their minimum gap and contact cover every recorded frame; `interval` only thins out the printed lines, so lower it to the trace interval and narrow `t_start`/`t_end` to see the course around an event.
7. For questions the tools do not answer, write a Python script with the DYNA4 MDF wrapper and run it with `<DYNA4 Python>`.

   ```python
   from dyna4.mdf import Result

   result = Result.load(r'<result file>')
   speed = result['<signal name from list_result_signals>']
   print(speed.value_at_time(5.0), speed.values_at_times([1.0, 2.0]), speed.timestamps[-1])
   ```

   `Signal.value` and `Signal.timestamps` are numpy arrays. `result[name]` raises `KeyError` for a missing or ambiguous name; then pick a channel group with `result[<index>]`. For geometry between entities beyond steps 3 and 6 (impact points, signed distances, time to collision), read the OSI ground truth, which holds every entity, the Ego included:

   ```python
   from osi3.osi_groundtruth_pb2 import GroundTruth

   for time, ground_truth in result['ScenarioEngine.OSI.Dynamic.Objects'].deserialize_all_with_time(GroundTruth):
       for moving_object in ground_truth.moving_object:
           base = moving_object.base  # base.position, base.orientation.yaw, base.dimension
   ```

## Rules

- Read MDF files with `dyna4.mdf`, and leave result files unchanged unless the user asks.
- Check a metric once against a point the user measured or specified before reporting its numbers.
- Evaluate events where the defined points meet, for example the closest approach of two impact points, not at an assumed instant.
- Model signals of a vehicle refer to the center of its front axle unless their name says otherwise (e.g. `RearAxle`); pedestrians' to their bounding box center; OSI objects to their bounding box center. OpenSCENARIO positions, speeds and trajectories refer to a vehicle's rear axle center: verify them with a `RearAxle` signal, or with the OSI object shifted by `vehicle_attributes.bbcenter_to_rear`. `RoadS`/`RoadQ` are each entity's own route coordinates and generally not comparable between entities.
- The DYNA4 help 'Analyzing Simulation Results with Python' and the `dyna4.mdf` API reference answer concrete questions this skill does not.
