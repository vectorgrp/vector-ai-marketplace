# Scenario Creation from Text Prompts

## instructions

1. Neccessary information for creating scenarios based on prompts:
- Dimension of the Host Vehicle
- Sensor(s) of the Host Vehicle
- Attribute(s) of the Sensor(s): Name, Mounting Position, Range, Aperture Angle
- Number of routes (1-n)
- Length, width and alignment of route(s)
- Position of Host on which route
- Number of additional stations (0-n)
- Type of additional stations (moving or stationary)
- Position of moving stations on which route(s)
- Position of stationary stations
- Offset of Host and stations on route(s)
- Initial speed of Host and station(s)
- Lenght of the scenario (in seconds): try to determine on your own based on route length and host speed, if not possible ask. 
- Behaviour over time of Host and station(s): Additional keypoints for speed

2. If some of that information is missing and neccessary in the users prompt, ask for it
3. If all information is available, create the .scn file. 