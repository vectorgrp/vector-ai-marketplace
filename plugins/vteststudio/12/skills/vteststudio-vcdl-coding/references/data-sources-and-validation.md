# Validating vCDL in a vTESTstudio Project

vTESTstudio has no vCDL validation tool. How a vCDL change gets validated depends on the project mode:

- **Workspace mode:** the environment-make step checks the vCDL.
- **Project mode:** the project usually imports `.vcodm` files that CANoe generates from the vCDL. Validation happens in CANoe.

Write the vCDL, then tell the user to validate and import it in CANoe. Ask them to share any errors or warnings, fix them, and repeat until the vCDL is clean. A vCDL edit is not done until it validates. For the full validation rules, see the Validation section of `vteststudio-coding.agent.md`.

Inside the `.vcdl` file itself, `import` paths use forward slashes (`/`) and are relative to the current file. For the file layout, see `file-structure.md`. For the mistakes that surface as validation errors, see the `## Common Mistakes` section in the relevant reference file.
