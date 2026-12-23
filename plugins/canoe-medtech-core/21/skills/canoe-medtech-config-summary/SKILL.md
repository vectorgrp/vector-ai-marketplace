---
name: canoe-medtech-config-summary
description: >
  Generates a structured overview of the currently open CANoe MedTech configuration. Use this skill whenever the user
  asks for an overview/summary.
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# CANoe MedTech Configuration Summary Skill

## Data Source

Call `Configuration_GetSummary()` to get all data needed for the overview.

---

## Presentation rules

**Hard constraint: The entire overview must be ≤ 40 lines of Markdown output (excluding blank lines and heading lines).** If you find yourself exceeding this, you are including too much detail. Cut sub-properties, not sections.

The overview has two parts:

### A. Lead Summary (2-3 sentences)
Open with a brief architectural summary: how many networks, what bus types, what the configuration appears to be for (derive this ONLY from actual names — add domain purposes if evident in the data).

### B. Section Summaries
- Use the top-level keys from the tool output as sections. Order them logically based on their importance and relevance. **Omit empty or trivial sections.** If too many sections are present, omit less important ones (e.g. User files) and focus on the most critical ones (e.g. Network Architecture, Diagnostics, Measurement Setup, Testing).
- **Each section: 1–3 lines max.** Use tight bullet lists or a single table. If a section can be expressed in one line, use one line.
- **Depth rule:** Show counts, names, and active/inactive status at the first level only. Do NOT expand per-item sub-properties (no individual node layers, program files, gateway flags, security DLLs, TP types, variants, or assignment data). Provide deeper detail only when the user explicitly asks.
- **Paths:** Show full resolved paths only for databases and diagnostic description files. For everything else (nodes, panels, test units, layers, logging files), show names only.
- **Panels:** If panels are present, include a count and note any significant naming patterns. Do not detail individual controls or bindings.

## Stylistic Requirements
- Use **bold** for emphasis on key components and network names
- Keep the tone professional and engineering-focused
- Use clear sections with Markdown headers (e.g., `## Network Architecture`)

---
