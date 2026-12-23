---
name: scenario-variation
description: |
  Describes how to variate ADAS scenarios (.scn) readable and executable by the CANoe Scenario Editor. 
  Creation/Variation is based on existing .scn files (must be provided) and user input
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# scenario-variation

## instructions

1. A valid .scn file is needed. If the user does not give a path reference, ask for it. Use ShellExecute to read it. 
2. Typical things a user can ask for:
   - Variation of the speed: Host Vehicle or one of the stations shall have different speeds in every variation. For example: Make "station x" in every variation 1km/h slower or faster.
   - Variation of the distances: Host Vehicle or one of the stations shall have a different offset in every variation. For example: Make the offset of "station x" in every variation 1m more or less. 
   - Variation of the routes: Route(s) can have a different length or width or alignment. For example: Make "Route 1" in every variation 1m shorter. 
   - Variation of the sensors: Host Vehicles sensor range / aperture angle shall be different in each variation. For example: Make the range of "Sensor X" 1m less in every variation. 
   - Combination of all the above. 
   - Other things are also possible. Try your best. 
3. User must give clear instructions what he wants to change. He must provide Station Names, Sensor Names, Route Names correct (same naming as in given .scn). Tell him you need that input. If he does not provide it, tell him you wont work. 
4. - Create for every variation the user asks for a .scn file. Ask the user where to save it. He **must** provide a path. **Do not** just save it somewhere. Generate a folder if not present. 
   - As naming, extend the given .scn name by _varxx where xx is a increasing number. Example: roadCrossing.scn as input results in roadCrossing_var01.scn, roadCrossing_var02.scn and so on. 
   - Inform the user once you are ready.