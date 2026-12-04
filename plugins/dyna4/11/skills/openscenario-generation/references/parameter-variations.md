# Parameter variations

When the user asks for parameter variations of an OpenSCENARIO scenario, do not write one concrete `.xosc` per variant. Write one concrete scenario and one OpenSCENARIO Variation file whose values override that scenario's parameter defaults.

Vary only the values the user or the source of the scenario asks to vary, such as the test matrix of a test protocol. A tolerance (`50 ± 2 km/h`, "lateral offset at most 0.5 m") or a named alternative is not a variation: put its nominal value in the parameter default and write no variation file for it.

## Concrete scenario

- Declare every varied value in `ParameterDeclarations` and use it through `$<name>`. Its default is the nominal case, so the concrete scenario runs on its own.
- Build, check, run and verify it as any other scenario, before writing the variation file.

## Variation file

Create it with the DYNA4 MCP tool `create_scenario_file` (`kind: openscenario_variation`, `name: <Scenario>_Variation`, `folder: OpenSCENARIO/Variations`), then write its content. Examples: `DYNAdatabase/OpenSCENARIO/Variations/` (`Deterministic`: `MotorwayMergeSynchronized_DeterministicParameterSet.xosc`; `Stochastic`: `Tunnel_CuttingIn_StochasticParameterSet.xosc`) and `DYNAdatabase/OpenSCENARIO/NCAP/<protocol>/Variations/`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<OpenSCENARIO xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="OpenSCENARIO.xsd">
  <FileHeader revMajor="1" revMinor="3" date="<now>" description="<what is varied>" author="<author>"/>
  <ParameterValueDistribution>
    <ScenarioFile filepath="cms:/$(database)/OpenSCENARIO/<Scenario>.xosc"/>
    <Deterministic>
      <DeterministicSingleParameterDistribution parameterName="Ego_Speed">
        <DistributionSet>
          <Element value="27.78"/>
          <Element value="33.33"/>
        </DistributionSet>
      </DeterministicSingleParameterDistribution>
    </Deterministic>
  </ParameterValueDistribution>
</OpenSCENARIO>
```

- `ScenarioFile/@filepath` points to the concrete scenario with a `cms:/$(database)/...` path.
- `parameterName` must match a `ParameterDeclaration` of the concrete scenario. Varied parameters not listed keep their defaults.
- `Deterministic` combines its single-parameter distributions as a full factorial. Use `DeterministicMultiParameterDistribution` for values that vary together. `Stochastic` needs `numberOfTestRuns` and a `randomSeed` for reproducible runs.
- Look the distribution types up with `dyna4_tools.ai.osc_schema types ParameterValueDistribution Deterministic Stochastic --depth 2`. Validate as for any scenario.

## Generate and run the variants

Generate the variants; it prints their number and, per variant, its file and values:

```
<DYNA4 Python> -m dyna4_tools.ai.osc_variation <variation file> --database <project database> -o <output folder>
```

- `<project database>` is the database folder of `get_workspace_location`. Use `OpenSCENARIO/Variations/<Scenario>` below it as `<output folder>`.
- Do not run all variants per default. Ask the user if you should execute multiple variants and tell how many variants are created altogether. Only if the user agrees, run the desired variants of the concrete scenario: set `open_scenario_file` of its ScenarioEngine parameter file to the variant, `execute_scenario`, wait, and note the run's paths from `list_result_files` against the variant's number and values. Afterwards point `open_scenario_file` back to the concrete scenario and `save_project`.
- Verify each run against the prompt and report the results as a table: variant, values, result.

## Hint for the user: a task that varies the scenario

Do not add or change tasks for the variation yourself. In the final summary, tell the user that a DYNA4 task can run all variants in one execution and be repeated in DYNA4 Studio. Point them to the tip 'Re-use example Tasks for your own OpenSCENARIO variation' in the DYNA4 help, section 'Simulation of varied Scenarios within Tasks' on the OpenSCENARIO 'Parameters' page, with its link from `vector-ai-knowledge` for the installed version. Name a suitable example task from the DYNAdatabase (`list_tasks` with `source: database`), for example `ScenarioEngine/MotorwayMergeSynchronized.task`, and the path of the variation file to select.
