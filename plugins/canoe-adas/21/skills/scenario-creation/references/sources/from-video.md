# Scenario Creation from Video Files

## instructions

- If the choosen LLM Model **cant** process videos and **cant** process screenshots, tell the user that he has to choose a different model
- If the choosen LLM Model **cant** process videos but **can** process screenshots, tell the user that and ask for the installation of ffmpeg to create screenshots in the cycletime he wants.
  Create a screenshots folder parallel to the video source where you store the screenshots.  
- If the choosen LLM Model **can** process videos, directly do it. 
- If there is no information available about the host vehicle:
  - Ask the user for the Host Vehicle speed
  - Ask the user for the Host Vehicle dimensions
  - Ask the user for the Sensor(s) and their range, aperture angle and mounting position
- Ask the user for a camera calibration file. 
- Create one route for each lane you recognize in the video or screenshot. Determine the lane width based on image processing algorithms. 
- Create a station for each vehicle you recognize clearly. Determine position and dimension based on image processing algorithms. Try to determine a StationType
- Operate in planning mode. Let the user know how much vehicles you have detected and how manys stations and routes you want to create. 