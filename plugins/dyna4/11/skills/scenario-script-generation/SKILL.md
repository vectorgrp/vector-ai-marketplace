---
name: scenario-script-generation
description: Writes and edits Python Scenario Scripts for DYNA4 - driver- and vehicle-level inputs of the Ego, test procedures, ADAS activation and fault injection. Use when the user wants to create, change or read a Scenario Script. For a new or changed scenario that is also wired, run and verified, use it via the `dyna4-scenario-generation` agent.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Scenario Script Generation

## References

`<DYNA4 Python>` is the Python of the DYNA4 installation: `<installation>/3rdParty/Python/env/python.exe`, where `<installation>` is the installation directory that `get_dyna4_installation` reports. Run the tools of this skill, which ship with DYNA4 as `dyna4_tools.ai`, with `<DYNA4 Python> -m`.

- Look the API up with `dyna4_tools.ai.scenario_script_api`, asking for every name you need in one call; it reads the installed `dyna4` package for you.

  ```
  <DYNA4 Python> -m dyna4_tools.ai.scenario_script_api show d4m.Driver d4m.SteeringWheel d4s.WaitFor d4s.Parallel
  <DYNA4 Python> -m dyna4_tools.ai.scenario_script_api list Condition
  <DYNA4 Python> -m dyna4_tools.ai.scenario_script_api list Steer --members
  ```

- Examples in `DYNAdatabase/ScenarioEngineDatabase/Basics`, below the DYNAdatabase directory that `get_workspace_location` reports; read those close to the task: `ACC_activation.py` (activating ACC through the driver), `AEB_activation.py` (switching AEB on in the cockpit), `AEB_with_stop.py` and `AEB_switch_signal_adherence.py` (waiting for a signal, braking to a stop, car following, traffic signal adherence).
- The DYNA4 help on 'Scenario Scripts' answers concrete questions the template and `scenario_script_api` do not.

## Writing a script

Create the file with the DYNA4 MCP tool `create_scenario_file` (`kind: scenario_script`, `folder: ScenarioEngineDatabase`); it never overwrites, so pick a free name. It writes DYNA4's template: a `Scenario(d4s.BaseScenario)` class with the overrides `define_parameters`, `preprocess_parameters`, `define_variables` and `define_storyboard`, replace the file's content with the finished script, then `refresh_workspace` so that DYNA4 Studio sees it:

- Keep only the overrides the scenario uses; add others such as `define_entities` where needed (`scenario_script_api show d4s.BaseScenario`).
- When the scenario also has an OpenSCENARIO file, its `Init` section sets the Ego's initial state; do not set it in `define_entities`.
- Drop the template's docstrings, commented examples and `pass` placeholders.
- Comment only where names and descriptions are insufficient: short, self-contained, about the scenario. A comment says what the code does, never what an earlier version got wrong or how it was fixed; explain changes in your summary to the user. In a copy of a script, keep the original's density of comments.

An example script looks like this:

```python
from typing import override

import dyna4.model.scenario_engine as d4m
import dyna4.scenario as d4s


class Scenario(d4s.BaseScenario):
    @override
    def define_parameters(self) -> None:
        self.parameters.add('targetSpeed', d4s.ParameterType.DOUBLE, 20.0)  # [m/s]

    @override
    def define_entities(self) -> None:
        self.entity_configs.ego.initial_speed = 0.0

    @override
    def define_storyboard(self) -> None:
        vehicle_control = d4m.VehicleControl(self)
        driver = d4m.Driver(self, vehicle_control)
        speed = vehicle_control.cockpit.instrument_cluster.speedometer.speed
        target_speed = self.parameters['targetSpeed'].value_float

        self.on_start(
            d4s.Sequence(
                driver.ReachSpeed(target_speed=target_speed),
                d4s.WaitFor(speed.greater_or_equal(target_speed).sustained(2.0))
                .name('Speed reached')
                .description('Hold the target speed for 2 s.'),
                driver.BrakeToStop(),
                d4s.StopSimulation(),
            )
        )
```

When writing the storyboard:

- Prefer driver-level actions (`d4m.Driver`). `d4m.VehicleControl` exposes pedals, steering wheel, ignition and drive selector for direct inputs, `d4m.Vehicle` the vehicle's signals.
- Node flow: `d4s.Sequence`, `Parallel`, `If`, `While`, `WaitFor`, `Delay`, `Detach`, `StopSimulation`.
- Angles are positive counter-clockwise; units are SI (m, m/s, rad).
- Declare values from the prompt as parameters.
- Give nodes a short `name` and a `description` of their purpose.
- Keep the node tree as small as the maneuver allows.
- A condition that must hold for a duration uses `.sustained`.
- End the script with `StopSimulation` once the maneuver is complete.
