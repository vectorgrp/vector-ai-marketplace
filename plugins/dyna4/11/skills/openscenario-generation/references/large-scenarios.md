# Generating large scenarios

A scenario with more than roughly 50 events, or one that repeats a pattern across many entities, must not be written out by hand.

- Write a Python generator that emits the XML, then run `dyna4_tools.ai.osc_schema validate` on the result.
- Keep the generator next to the generated `.xosc`, name it after the scenario, and point the user at it. It is the only practical way to change such a scenario later.
- Derive the schedule from named constants in the generator and emit those constants as `ParameterDeclarations`, so that the generated file stays adjustable without re-running the generator.
