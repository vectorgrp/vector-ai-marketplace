---
name: scenario-creation
description: |
  Describes how to create ADAS scenarios (.scn) readable and executable by the CANoe Scenario Editor. 
  Creation can be based on Bus Logfiles (CAN, SOME-IP), Video Files, Prompts, or existing .scn Files (scenario variation)
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# scenario-creation

## instructions

1. Identify wether the scenario creation is based on bus logfiles (.blf, .ascii, .mf4, ...), Video Files (.mp4, .avi, ...), a text prompt or if the user wants to create scenario variatons based on an existing .scn file. 
2. Load [references/scenario-guide.md] to understand how to build .scn files. Use shell execute. 
3. Load [references/scenario.xsd] to understand how the xml structure of an .scn file looks like. Use shell execute. 

## Routing table

Load the matching source reference (or skill) depending on the identified input type:

| If the task touches 		| Load this file |
|---|---|
| **Bus logfiles** 	  		| [references/sources/from-buslog.md] |
| **Video files** 	  		| [references/sources/from-video.md] |
| **Text prompt** 	  		| [references/sources/from-prompt.md] |
| **Scenario Variation** 	| skill `scenario-variation` (`../scenario-variation/SKILL.md`) |

If a task spans multiple areas — e.g. generate a scenario from a prompt and create variations — open each matching file before you start writing.

## Output

Generate the scn file based on the loaded information. Ask the user where to save it. He **must** provide a path. **Do not** just save it somewhere. Generate the folder if not present. Inform the user that you are ready. 