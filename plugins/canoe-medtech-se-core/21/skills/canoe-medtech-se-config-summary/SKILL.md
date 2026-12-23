---
name: canoe-medtech-se-config-summary
description: 'Generates a structured overview of a CANoe MedTech Server Edition project: the networks, application models, simulation nodes, datasources and scenarios of its venvironment.yaml files, and its test units. Use whenever the user asks for an overview, summary or description of a project, configuration or environment (e.g. "give me an overview of this project"), even if it is not opened yet. Not for summarizing test results or .vtestreport files.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Server Edition Configuration Summary Skill

## Data Source

There is no summary tool in SE. Build the overview by reading files directly:

- `Project_Open` for the project root — one `env:` handle per `venvironment.yaml`, one `tu:` handle per `.vtestunit.yaml`. If the project was already opened earlier in this session, reuse that answer instead of calling it again: every call discards the session's configuration, build tokens and last job result.
- Each `venvironment.yaml`, for networks (`can-networks`/`ethernet-networks`/etc.), `application-models`, `simulation-nodes`, `datasources`, and `scenarios`.
- Each `.vtestunit.yaml` (and its `.vtesttree.yaml`) for the test structure.

There is no live measurement/diagnostics/panels state to report — SE has no GUI.

---

## Presentation rules

**Hard constraint: The entire overview must be ≤ 40 lines of Markdown output (excluding blank lines and heading lines).** If you find yourself exceeding this, you are including too much detail. Cut sub-properties, not sections.

The overview has two parts:

### A. Lead Summary (2-3 sentences)
Open with a brief architectural summary: how many environments/scenarios, how many networks, what bus types, how many test units, what the project appears to be for (derive this ONLY from actual names — add domain purposes if evident in the data).

### B. Section Summaries
- Use the top-level `venvironment.yaml` keys as sections — commonly Networks, Application Models, Simulation Nodes, Datasources and Scenarios; any other non-empty top-level key also gets a section — plus a Test Units section built from the `.vtestunit.yaml` files. Order them logically based on their importance and relevance. **Omit empty or trivial sections.**
- **Each section: 1–3 lines max.** Use tight bullet lists or a single table. If a section can be expressed in one line, use one line.
- **Depth rule:** Show counts and names at the first level only (per network, per node, per datasource, per scenario). Do NOT expand per-item sub-properties (no individual defines, `when` conditions, or network-assignment detail). Provide deeper detail only when the user explicitly asks.
- **Paths:** Show full resolved paths only for datasources (`.vcdl`/`.vcodm`) and network databases (`.dbc`/`.arxml`). For everything else (application models, simulation nodes, test units), show names only.

## Stylistic Requirements
- Use **bold** for emphasis on key components and network names
- Keep the tone professional and engineering-focused
- Use clear sections with Markdown headers (e.g., `## Networks`)

---
