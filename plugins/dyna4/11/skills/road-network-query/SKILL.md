---
name: road-network-query
description: Chooses and queries the OpenDRIVE road network of a DYNA4 scenario through the DYNA4 and vSceneCreator MCP servers, for OpenSCENARIO files and Scenario Scripts alike.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Road Network Query

## Choosing a road

1. `list_database_files` with `kind: road` lists the road files of the project and the DYNAdatabase, each with a summary: its header name, number of roads, total length, and junctions with their connecting roads. Add `include_other_projects: true` if neither has a suitable road.
2. Shortlist by file name, header name and network size.
3. If the shortlist leaves more than one candidate, load each into vSceneCreator in turn as described below and compare their `scene_overview`.

The summary is only good for pre-selection; confirm road ids, lane ids, `s` ranges and widths with the queries below.

## Querying in widening steps

Query the road through the vSceneCreator MCP server (`vector-vscenecreator`), which reaches vSceneCreator while it runs. Start vSceneCreator first with the DYNA4 tool `start_vscenecreator`, with `road_file` set to the chosen road as `list_database_files` prints it and without `http`; the tool reuses a running instance it started. If the vSceneCreator tools are missing, the server did not start: tell the user to check that the environment variable `vSceneCreator_InstallDir` points to the vSceneCreator installation folder (the one that contains `McpServer\vSceneCreatorMcp.exe`) and to restart the AI tool, and continue with what `list_database_files` reports. If `scene_overview` shows another road than the chosen one, load it with `project_load`, with the absolute path of the road file (the database directory that `get_workspace_location` reports, joined with the path as `list_database_files` prints it), and poll `status_get` until `loading.active` is false.

Call an operation's dedicated tool, e.g. `scene_overview`; if it is not in your tool list, call `invoke_operation` with the operation's name, after fetching its input schema with `list_operations` and `operation: <name>`. Reading the `.xodr` itself needs the user's consent. Never create or modify a road network; if the scenario needs a new one, the user creates it in vSceneCreator.

Stop as soon as the scenario's needs are met:

1. `scene_overview`: every road with its length and junction, usually enough to pick the corridor.
2. `network_explore` with `detail: "Nodes"` for the route.
3. `lanes_get` on representative roads of the corridor; `Widths` only when absolute `t` values are needed.
4. `roads_sample` with a coarse `step` for heading, curvature and elevation.
5. `positions_get` to confirm a handful of concrete placements.

Work the lateral layout out once (lane id, type, width, resulting `t` band) and note it in one short comment in the generated file or its generator.

## Conventions

- Lane ids increase to the left. On right-hand-traffic OpenDRIVE, entities travelling towards increasing `s` use negative lane ids: `-1` is next to the center line, the most negative id is rightmost.
- OpenDRIVE headings run counter-clockwise from East.
