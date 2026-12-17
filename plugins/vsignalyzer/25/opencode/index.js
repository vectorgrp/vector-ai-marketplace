// @ts-check
// Plain JavaScript without dependencies, so the plugin folder runs as-is (no install, no build step).
// Types come from @opencode/plugin through JSDoc only, so it does not need to be installed.
import { readdirSync, readFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

// skills/ and .mcp.json are shared with the other AI tools and sit in the plugin folder above this file.
const root = dirname(fileURLToPath(import.meta.url))
const pluginDir = dirname(root)

/** @param {string} path */
const readJson = (path) => JSON.parse(readFileSync(path, "utf8"))

// skills.json repeats name and description of each SKILL.md, so no YAML parser is needed here.
function loadSkills() {
  const index = readJson(join(root, "skills.json"))
  return readdirSync(join(pluginDir, "skills")).map((folder) => {
    const path = join(pluginDir, "skills", folder, "SKILL.md")
    const content = readFileSync(path, "utf8").replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, "")
    const { name, description } = index[folder]
    return { id: name, name, description, path, content }
  })
}

// OpenCode has its own schema for MCP servers: "http" is called "remote" there.
function loadMcpServers() {
  /** @type {Record<string, { type: string, url: string }>} */
  const servers = readJson(join(pluginDir, ".mcp.json")).mcpServers
  return Object.entries(servers).map(([name, server]) => {
    if (server.type !== "http") throw new Error(`unsupported MCP server type: ${server.type}`)
    return { name, config: { type: "remote", url: server.url } }
  })
}

// Plugin.define() only returns its argument, so a plain object is equivalent.
/** @type {import("@opencode/plugin").Plugin.Plugin} */
const plugin = {
  id: "vsignalyzer-25",
  async setup(ctx) {
    const skills = loadSkills()
    await ctx.skill.transform((editor) => {
      for (const skill of skills) editor.add(skill)
    })

    const servers = loadMcpServers()
    await ctx.mcp.transform((editor) => {
      for (const { name, config } of servers) editor.set(name, config)
    })
  },
}

export default plugin
